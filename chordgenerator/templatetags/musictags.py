# File:musictags.py
# Goal - to provide a nice template tag to represent tables of chords.

from django import template
from django.utils.safestring import mark_safe
from musictheory.chordgenerator import chordgentable
from musictheory.musutility import seqtostr
from musictheory.temperament import WestTemp, un_unicode_accdtls

register = template.Library()

# PKM2014 - for each chord listed in the table, we want to get a starting note, and a
# list of positions relative to it. For 9th, 11th and 13th chords, we need the position
# to be adjusted by 12. The reason is that the harmonies for 9th, 11th and 13th
# sound better with an extra octave.
#
# Django owns HTML/playback ids and Bootstrap classes. musictheory owns scale data,
# sonority sets, and the shared chordgentable HTML core.


def get_keyseq_notes_adjusted(temp, note_seq):
    ourseqnotes = temp.get_keyseq_notes(note_seq)
    ourseqnotenorm = temp.get_key_of_pos(temp.get_pos_of_key(ourseqnotes[0]))
    ourseqnotes[0] = ourseqnotenorm
    ourseqbase = ourseqnotes[1]
    ourseqlen = len(ourseqbase)
    snap = None
    for i in range(ourseqlen):
        if (i < (ourseqlen - 1)) and (ourseqbase[i + 1] < ourseqbase[i]):
            snap = i + 1
            break
    if not snap:
        return ourseqnotes
    else:
        ournewseq = ourseqbase
        for i in range(ourseqlen):
            if i >= snap:
                ournewseq[i] = ournewseq[i] + temp.no_keys
        return [ourseqnotes[0], ournewseq]


def getkeyseqid(keyseqnotes):
    """Expressed as a id"""
    ourreturn = keyseqnotes[0] + "-"
    ourlen = len(keyseqnotes[1])
    for i, v in enumerate(keyseqnotes[1]):
        ourreturn += str(v)
        if i != ourlen - 1:
            ourreturn += "-"
    return ourreturn


def django_table_attrs(scale):
    return f'id="{scale.key}" class="chordtable table-bordered table-striped"'


def django_caption(scale):
    text = f"{scale.key} {scale.full_name}: {seqtostr(scale.full_notes)}"
    return (
        f'<caption class="glyphcaption text-center"><strong>{text}</strong></caption>\n'
    )


def django_th_factory(text, col_index, scale):
    ourseqnoteadj = get_keyseq_notes_adjusted(WestTemp, [text])
    ourseqid = getkeyseqid(ourseqnoteadj)
    basedone = " basedone" if col_index == 0 else ""
    return (
        f'<th class="text-center{basedone} chordy" id="{ourseqid}-0">'
        f"<p>{text}</p></th>\n"
    )


def django_td_factory(cell, col_index, scale):
    ourseqnoteadj = get_keyseq_notes_adjusted(WestTemp, cell.notes)
    ourseqid = getkeyseqid(ourseqnoteadj)
    if not cell.chordname_1:
        inner = (
            f"<p>{cell.chordname_1!s}<br />"
            f"<i>{cell.chordname_2!s}</i><br />"
            f"<b>{seqtostr(cell.notes)}</b></p>"
        )
    else:
        root = cell.notes[0]
        inner = (
            f"<p>{root} {cell.chordname_1!s}<br />"
            f"<i>{root}{cell.chordname_2!s}</i><br />"
            f"<b>{seqtostr(cell.notes)}</b></p>"
        )
    return f'<td class="chordy" id="{ourseqid}">{inner}</td>'


def chordgentableneu(scales):
    """Django/Web Audio table: thin wrapper around musictheory.chordgentable."""
    return chordgentable(
        scales,
        column_headers="notes",
        include_h2=False,
        row_label="Sonorities",
        table_attrs_factory=django_table_attrs,
        caption_factory=django_caption,
        label_th_html='<th class="text-center">Sonorities</th>\n',
        th_factory=django_th_factory,
        td_factory=django_td_factory,
        mode_nav=True,
    )


@register.filter(name="chordtabletag")
def chordtabletag(value, arg=False):
    """Takes an argument (value) that is assumed to be of type scale_chords.

    The function is really a wrapper around chordgentableneu. The arg argument
    indicates whether it is ASCII-only (True) or Unicode (False).
    """
    try:
        # Any exception - any at all - returns an empty string.
        output = chordgentableneu([value])
        if arg:
            output = un_unicode_accdtls(output)
        # Scroll wrapper keeps wide tables inside the column instead of
        # forcing a site-wide minimum page width.
        return mark_safe(f'<div class="chordtable-scroll">{output}</div>')
    except Exception:  # noqa: BLE001
        # And if it all turns to shit...
        return ""


chordtabletag.is_safe = False

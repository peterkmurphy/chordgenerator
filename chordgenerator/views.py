import json
from collections import defaultdict

from django.shortcuts import render
from django.utils.html import strip_tags
from musictheory.chordgenerator import SONORITY_PRIORITY_LEVELS, populate_scale_chords
from musictheory.scales import MODE_FAMILIES, MODE_NAME_ALIASES
from musictheory.temperament import NSEQ_SCALE, WestTemp, un_unicode_accdtls

from chordgenerator.octave_param import parse_octave_param

# Master key list uses Unicode accidentals; ASCII forms and the swap map
# are derived via un_unicode_accdtls so the three cannot drift apart.

UNIKEYS = [
    "C♭",
    "C",
    "C♯",
    "D♭",
    "D",
    "E♭",
    "E",
    "F",
    "F♯",
    "G♭",
    "G",
    "A♭",
    "A",
    "B♭",
    "B",
]
ASCIIKEYS = [un_unicode_accdtls(k) for k in UNIKEYS]

# Bidirectional ASCII ↔ Unicode for keys that actually differ (accidentals).
# Used when a GET key is in the other spelling than the current select list.
MAPKEYS: dict[str, str] = {}
for uni_key in UNIKEYS:
    ascii_key = un_unicode_accdtls(uni_key)
    if ascii_key != uni_key:
        MAPKEYS[ascii_key] = uni_key
        MAPKEYS[uni_key] = ascii_key

# Unicode scale names that need an ASCII→Unicode bridge for GET params.
# Values are the registered (Unicode) forms; keys are derived.
UNICODE_SCALE_ALIASES = [
    "Dorian ♭9",
    "Locrian ♯6",
    "Dorian ♭6",
    "Lydian ♯2 ♯5",
    "Mixolydian ♭9",
    "Phrygian ♭4",
    "Lydian ♯2",
    "Mixolydian ♭13",
    "Locrian ♭♭7",
    "Lydian ♭3",
]
MAPSCALES = {un_unicode_accdtls(name): name for name in UNICODE_SCALE_ALIASES}

# Combined labels for scales that share the same interval pattern. Left-hand
# name is the option value submitted to populate_scale_chords.
SCALE_ALIAS_GROUPS = [
    ("Major / Ionian", ["Major", "Ionian"]),
    ("Melodic Minor / Jazz Minor", ["Melodic Minor", "Jazz Minor"]),
    ("Melodic Minor ♭5 / Discordant Minor", ["Melodic Minor ♭5", "Discordant Minor"]),
    ("Natural Minor / Aeolian", ["Natural Minor", "Aeolian"]),
]

SCALE_ARRAY = list(WestTemp.seq_maps.nseqtype_maps[NSEQ_SCALE].name_dict.keys())

SCALE_LABEL_TO_VALUE = {label: names[0] for label, names in SCALE_ALIAS_GROUPS}
SCALE_NAME_TO_VALUE = {}
for label, names in SCALE_ALIAS_GROUPS:
    for name in names:
        SCALE_NAME_TO_VALUE[name] = names[0]


def build_scale_choices():
    """One select option per unique scale pattern, with slash labels for aliases."""
    name_dict = WestTemp.seq_maps.nseqtype_maps[NSEQ_SCALE].name_dict
    by_id = defaultdict(list)
    for name, obj in name_dict.items():
        by_id[id(obj)].append(name)

    choices = []
    for names in by_id.values():
        name_set = set(names)
        value = None
        label = None
        for alias_label, group in SCALE_ALIAS_GROUPS:
            if name_set & set(group):
                value = group[0]
                label = alias_label
                break
        if value is None:
            value = min(names)
            label = value
        choices.append({"value": value, "label": label})
    choices.sort(key=lambda item: item["label"])
    return choices


def resolve_scale_name(chosenscale):
    """Map a select value, slash label, or synonym to a registered scale name."""
    if chosenscale in SCALE_LABEL_TO_VALUE:
        return SCALE_LABEL_TO_VALUE[chosenscale]
    if chosenscale in SCALE_NAME_TO_VALUE:
        return SCALE_NAME_TO_VALUE[chosenscale]
    if chosenscale in SCALE_ARRAY:
        return chosenscale
    if chosenscale in MAPSCALES:
        return resolve_scale_name(MAPSCALES[chosenscale])
    # ASCII-friendly selects submit un_unicode_accdtls() forms of names.
    for name in SCALE_ARRAY:
        if un_unicode_accdtls(name) == chosenscale:
            return resolve_scale_name(name)
    for label, value in SCALE_LABEL_TO_VALUE.items():
        if un_unicode_accdtls(label) == chosenscale:
            return value
    return "Major"


def build_mode_wheel_json(asciiselect):
    """JSON for the template's MODE_WHEEL: mode families and name aliases.

    With asciiselect, every name is folded via un_unicode_accdtls so JS can
    compare against the ASCII option values of the #scales select.
    """
    fold = un_unicode_accdtls if asciiselect else (lambda name: name)
    families = [[fold(name) for name in family] for family in MODE_FAMILIES]
    aliases = {fold(k): fold(v) for k, v in MODE_NAME_ALIASES.items()}
    return json.dumps(
        {"families": families, "aliases": aliases}, ensure_ascii=False
    ).replace("</", "<\\/")


def index(request):
    """Contains explanatory text. Nothing needs to be loaded."""
    if "asciif" in request.GET and request.GET["asciif"] == "asciif":
        keys = ASCIIKEYS
        asciiselect = True
    else:
        keys = UNIKEYS
        asciiselect = False
    if "key" in request.GET:
        key = request.GET["key"]
        if key not in keys:
            if key in list(MAPKEYS.keys()):
                key = MAPKEYS[key]
            else:  # Someone's been playing silly buggers with the GET request.
                key = "C"  # So we return C as simple.
    else:
        key = "C"
    if "scales" in request.GET:
        chosenscale = resolve_scale_name(strip_tags(request.GET["scales"]))
    else:
        chosenscale = "Major"
    priority = request.GET.get("priority", "essential")
    if priority not in SONORITY_PRIORITY_LEVELS:
        priority = "essential"
    chosenoctave = parse_octave_param(request.GET.get("octave"))
    # Sonorities chosen inside populate_scale_chords via sonorities_for_scale
    # (HEPTATONIC_SONORITIES for 7-note scales, DIMINISHED_SONORITIES for 8-note),
    # filtered by Essential / Important / All priority bands.
    scaletable = populate_scale_chords(chosenscale, key, priority=priority)
    scales = build_scale_choices()
    if asciiselect:
        scales = [
            {
                "value": un_unicode_accdtls(item["value"]),
                "label": un_unicode_accdtls(item["label"]),
            }
            for item in scales
        ]
        chosenscale = un_unicode_accdtls(chosenscale)
    mode_wheel_json = build_mode_wheel_json(asciiselect)
    c = {
        "keys": keys,
        "chosenkey": key,
        "asciiselect": asciiselect,
        "scaletable": scaletable,
        "scales": scales,
        "chosenscale": chosenscale,
        "chosenpriority": priority,
        "chosenoctave": chosenoctave,
        "mode_wheel_json": mode_wheel_json,
    }
    return render(request, "chordgenerator/chordgenerator.html", c)

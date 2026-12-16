# Chord Generator

## About

**Chord Generator** is a Django application for enumerating all possible chords
in a selected scale. In particular, **Chord Generator** will show what the chord
is for a given *chord type* and *position*, if such a chord exists. A demonstration
is available [here](http://www.pkmurphy.com.au/chordgenerator/).

## Installation and Dependencies

```bash
pip install chordgenerator
```

Once installed, add `"chordgenerator"` to your `INSTALLED_APPS` list in `settings.py`,
and add the desired URL in one of the `urls.py` files.

Apart from [Django](https://www.djangoproject.com/) (≥ 5.2), the app depends on
[musictheory](https://pypi.org/project/musictheory/) (≥ 0.7.0). This package —
also made by myself — is the guts of the application, and can be used outside of
Django. It contains classes for musical temperaments, scales and chords.

Chord playback uses plain browser APIs only (standard DOM events and the
[Web Audio API](https://webaudio.github.io/web-audio-api/)). There is no jQuery
or other JavaScript library dependency.

Feel free to customise the templates and styles: the app is released under a
3-clause BSD license. If you wish to do any changes to the app, pop over to the
[GitHub repository](https://github.com/peterkmurphy/chordgenerator).
(There is also a
[GitHub repository for musictheory](https://github.com/peterkmurphy/musictheory).)

## Testing

From the repository root (after `pip install -e . pytest`):

```bash
pytest tests -q
```

## Versions

* 0.1 (May 1st 2011) - Initial release. Took code and made setup script.
* 0.2 (May 11th 2011) - Remove bugs.
* 0.3 (June 6th 2011) - Add license information. Add more scales.
* 0.4 (June 2nd 2013) - Try to make a half-decent PyPI package.
* 0.5 (January 30th 2014) - Updated to be compatible with Django 1.6 and Mezzanine 3.0.
* 0.6 (February 15th 2014) - Added more styling to be compatible with Bootstrap. More history described.
* 0.7 (August 27th 2014) - Added the ability for users to hear the chords.
* 0.8 (March 1st 2017) - Updated to be compatible with Django 1.10.
* 0.9 (December 5th 2020) - Updated for Python 3 compatibility.
* 0.10.0 (October 30th 2026) - ADSR envelope for Web Audio playback (soft drive, Noise waveform); Django path() URL routing; ship chord table / envelope styles as package static CSS; replace jQuery with standard DOM APIs (no jQuery dependency); packaging and docs reconciliation; scale-dependent sonorities (heptatonic vs octatonic diminished); table renderer extends musictheory.chordgentable.
* 0.11.0 (December 16th 2026) - Horizontal scroll wrapper for wide chord tables; persist Audio Controls in localStorage across scale-form submits and visits; packaging on pyproject.toml; shared CI; depend on musictheory ≥ 0.7.0.

## Copyright

The **Chord Generator** app is copyright (c) 2008-2026
[Peter Murphy](http://www.pkmurphy.com.au/)
<peterkmurphy@gmail.com>.

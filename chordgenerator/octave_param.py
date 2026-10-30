"""Parse the Chord Generator octave GET parameter."""

OCTAVE_MIN = -1
OCTAVE_MAX = 10
OCTAVE_DEFAULT = 4


def parse_octave_param(raw: object) -> int:
    """Return a valid octave select value, or OCTAVE_DEFAULT.

    Missing, blank, non-integer, and out-of-range values all become 4.
    """
    if raw is None or raw == "":
        return OCTAVE_DEFAULT
    try:
        value = int(raw)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return OCTAVE_DEFAULT
    if value < OCTAVE_MIN or value > OCTAVE_MAX:
        return OCTAVE_DEFAULT
    return value

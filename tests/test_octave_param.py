import unittest

from chordgenerator.octave_param import parse_octave_param


class ParseOctaveParamTests(unittest.TestCase):
    def test_default_when_missing(self):
        self.assertEqual(parse_octave_param(None), 4)
        self.assertEqual(parse_octave_param(""), 4)

    def test_valid_values(self):
        self.assertEqual(parse_octave_param("4"), 4)
        self.assertEqual(parse_octave_param("5"), 5)
        self.assertEqual(parse_octave_param("-1"), -1)
        self.assertEqual(parse_octave_param("10"), 10)
        self.assertEqual(parse_octave_param(3), 3)

    def test_invalid_and_out_of_range_default_to_four(self):
        self.assertEqual(parse_octave_param("foo"), 4)
        self.assertEqual(parse_octave_param("99"), 4)
        self.assertEqual(parse_octave_param("-2"), 4)
        self.assertEqual(parse_octave_param("4.5"), 4)
        self.assertEqual(parse_octave_param([4]), 4)


if __name__ == "__main__":
    unittest.main()

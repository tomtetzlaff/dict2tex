import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import dict2tex


class ParameterFieldsTest(unittest.TestCase):
    def test_range_is_a_closed_interval(self):
        for bounds in ([-2, 0.25], (-2, 0.25)):
            with self.subTest(bounds=bounds):
                self.assertEqual(
                    dict2tex.convert_field_to_tex_string(bounds, "range"),
                    r"$[-2,\,0.25]$",
                )

    def test_range_preserves_close_endpoints(self):
        self.assertEqual(
            dict2tex.convert_field_to_tex_string([1.000001, 1.000002], "range"),
            r"$[1.000001,\,1.000002]$",
        )

    def test_range_uses_tex_scientific_notation(self):
        self.assertEqual(
            dict2tex.convert_field_to_tex_string([1e-7, 1e20], "range"),
            r"$[1 \times 10^{-7},\,1 \times 10^{20}]$",
        )

    def test_invalid_ranges(self):
        invalid = (
            1, "12", [], [0], [1, 2, 3], [0, "hi"], [False, 1],
            [2, 1], [0, float("nan")], [0, float("inf")],
        )
        for bounds in invalid:
            with self.subTest(bounds=bounds), self.assertRaisesRegex(ValueError, "range"):
                dict2tex.convert_field_to_tex_string(bounds, "range")

    def test_defaults_use_value_formatting(self):
        for value in (0, 0.125, False, "mode_a", [1, 2]):
            with self.subTest(value=value):
                self.assertEqual(
                    dict2tex.convert_field_to_tex_string(value, "default"),
                    dict2tex.convert_field_to_tex_string(value, "value"),
                )

    def test_list_values_are_not_intervals(self):
        self.assertEqual(dict2tex.convert_field_to_tex_string([1, 2], "value"), "[1, 2]")

    def test_optional_columns_in_a_table_loaded_from_json(self):
        pars = {
            "a": {"section": "s", "value": 2, "default": 0, "range": [0, 4], "unit": "ms"},
            "b": {"section": "s", "value": 3, "range": None, "unit": "s"},
        }
        columns = [
            {"field": "value", "title": "Value"},
            {"field": ["default", "unit"], "title": "Default"},
            {"field": ["range", "unit"], "title": "Range"},
        ]
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "params.json"
            target = Path(tmp) / "table.tex"
            source.write_text(json.dumps(pars))
            loaded = dict2tex.load_parameters_from_json(source)
            dict2tex.tex_table(loaded, target, columns, [{"section": "s"}])
            rows = [line for line in target.read_text().splitlines() if r"\noindent" in line]

        self.assertEqual(len(rows), 2)
        self.assertIn("$2$", rows[0])
        self.assertIn("$0$", rows[0])
        self.assertIn(r"$[0,\,4]$", rows[0])
        self.assertEqual(rows[0].count("ms"), 2)
        self.assertIn("$3$", rows[1])
        self.assertEqual(rows[1].split("&")[1].strip(), "")
        self.assertEqual(rows[1].split("&")[2].strip(), r"\\")
        self.assertEqual(loaded, pars)

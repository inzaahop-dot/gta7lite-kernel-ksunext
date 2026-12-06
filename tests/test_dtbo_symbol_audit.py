import importlib.util
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "dtbo-symbol-audit.py"
SPEC = importlib.util.spec_from_file_location("dtbo_symbol_audit", MODULE)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class DtboSymbolAuditTests(unittest.TestCase):
    def test_external_fixups_are_compared_to_base_symbols(self):
        base = '''
/dts-v1/;
/ {
    __symbols__ {
        chosen = "/chosen";
        pio = "/gpio-controller";
        main_pmic = "/pmic";
    };
};
'''
        overlay = '''
/dts-v1/;
/ {
    fragment@0 { target = <&chosen>; };
    fragment@1 { target = <&pio>; };
    fragment@2 { target = <&missing_bus>; };
    fragment@model { target-path = "/"; };
    __fixups__ {
        chosen = "/fragment@0:target:0";
        pio = "/fragment@1:target:0";
        missing_bus = "/fragment@2:target:0";
    };
};
'''
        result = AUDIT.analyze(base, overlay)
        self.assertEqual(result["resolved_fixups"], ["chosen", "pio"])
        self.assertEqual(result["missing_fixups"], ["missing_bus"])
        self.assertEqual(result["fragment_count"], 4)  # includes fragment@model
        self.assertEqual(result["target_paths"], [
            {"path": "/", "exists_in_base_dts": True}
        ])

    def test_missing_symbols_block_fails_closed(self):
        with self.assertRaises(ValueError):
            AUDIT.analyze("/dts-v1/; / { };", "/dts-v1/; / { __fixups__ {}; };")

    def test_braces_inside_strings_do_not_end_block(self):
        text = '''
/ {
    __symbols__ {
        node = "/node";
        note = "brace } in string";
    };
};
'''
        block = AUDIT.extract_block(text, "__symbols__")
        self.assertIn('note = "brace } in string";', block)


if __name__ == "__main__":
    unittest.main()

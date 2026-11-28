import importlib
import unittest


class BrandingAndCompatibilityTests(unittest.TestCase):
    def test_primary_package_has_project_identity_and_version(self):
        package = importlib.import_module("reverse_anything_x")
        self.assertEqual(package.__version__, "4.3.0")

    def test_primary_cli_is_exposed(self):
        cli = importlib.import_module("reverse_anything_x.cli")
        self.assertTrue(callable(cli.main))

    def test_legacy_namespace_is_only_a_compatibility_bridge(self):
        legacy = importlib.import_module("omniverse")
        legacy_cli = importlib.import_module("omniverse.cli")
        primary = importlib.import_module("reverse_anything_x")
        self.assertEqual(legacy.__version__, primary.__version__)
        self.assertIs(legacy_cli.main, importlib.import_module("reverse_anything_x.cli").main)


if __name__ == "__main__":
    unittest.main()

import unittest
from importlib.metadata import version
from reverse_anything_x import __version__
from reverse_anything_x.cli import main
from reverse_anything_x.evidence import build_evidence_index


class BrandingTests(unittest.TestCase):
    def test_primary_package_version(self):
        self.assertEqual(__version__, "4.3.0")
        self.assertEqual(version("reverse-anything-x"), __version__)

    def test_primary_cli_entrypoint_exists(self):
        self.assertTrue(callable(main))

    def test_evidence_graph_module_is_exposed(self):
        self.assertTrue(callable(build_evidence_index))


if __name__ == "__main__":
    unittest.main()

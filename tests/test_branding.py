import unittest
from reverse_anything_x import __version__
from reverse_anything_x.cli import main


class BrandingTests(unittest.TestCase):
    def test_primary_package_version(self):
        self.assertEqual(__version__, "4.3.0")

    def test_primary_cli_entrypoint_exists(self):
        self.assertTrue(callable(main))


if __name__ == "__main__":
    unittest.main()

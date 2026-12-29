import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from PIL import Image

from app import App


class SaveTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def save_as(self, name):
        """Run the save flow without a window, as if the picker returned this name."""
        window = MagicMock()
        window.source_path = self.root / "source.jpg"
        window.result = Image.new("RGBA", (2, 2))
        window.system_save_picker.return_value = str(self.root / name)
        window.next_available_path = App.next_available_path
        window.start_job = lambda kind, operation: operation()
        App.save_image(window)
        return sorted(path.name for path in self.root.iterdir())

    def test_missing_extension_defaults_to_png(self):
        self.assertEqual(self.save_as("photo"), ["photo.png"])

    def test_default_extension_does_not_overwrite_existing_file(self):
        (self.root / "photo.png").write_bytes(b"original")
        self.assertEqual(self.save_as("photo"), ["photo (1).png", "photo.png"])
        self.assertEqual((self.root / "photo.png").read_bytes(), b"original")

    def test_explicit_png_is_unchanged(self):
        self.assertEqual(self.save_as("photo.png"), ["photo.png"])

    def test_other_extension_is_still_rejected(self):
        with self.assertRaises(ValueError):
            self.save_as("photo.jpg")


if __name__ == "__main__":
    unittest.main()

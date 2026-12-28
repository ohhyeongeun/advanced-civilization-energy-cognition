import hashlib
from pathlib import Path
import tempfile
import unittest
from fetch_data import fetch, validate_bytes


class DownloadIntegrityTests(unittest.TestCase):
    def test_changed_bytes_rejected_without_overwriting_cache(self):
        expected = b"measured data\n"
        source = {"filename": "source.csv", "url": "https://example.org/source.csv",
                  "bytes": len(expected), "sha256": hashlib.sha256(expected).hexdigest()}
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / source["filename"]
            target.write_bytes(b"changed data\n")
            with self.assertRaises(ValueError):
                fetch(source, Path(folder))
            self.assertEqual(target.read_bytes(), b"changed data\n")

    def test_html_error_page_is_not_accepted_as_data(self):
        raw = b"a,b\n1,2\n"
        source = {"filename": "source.csv", "bytes": len(raw),
                  "sha256": hashlib.sha256(raw).hexdigest()}
        validate_bytes(raw, source)
        with self.assertRaises(ValueError):
            validate_bytes(b"<html>error</html>", source)


if __name__ == "__main__":
    unittest.main()

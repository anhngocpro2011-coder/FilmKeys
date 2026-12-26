import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from filmkeys import pack
from base64 import b64decode

PNG = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


class PackTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.file = root / "test.json"
        self.out = root / "pack.zip"
        self.data = json.loads(Path(__file__).with_name("example.json").read_text(encoding="utf-8-sig"))
        for name in self.data["keys"]:
            (root / name).write_bytes(PNG)

    def build(self):
        self.file.write_text(json.dumps(self.data))
        pack(self.file, self.out)

    def test_roundtrip(self):
        self.build()
        with ZipFile(self.out) as z:
            self.assertEqual(z.read("01_IMAGE_01__portrait.png"), PNG)
            self.assertEqual(z.read("MAPPING.txt").decode(),
                "@IMAGE_1 = 01_IMAGE_01__portrait.png\n@IMAGE_2 = 02_IMAGE_02__room.png\n")
        self.assertRaises(FileExistsError, self.build)

    def test_continuity(self):
        self.data["shots"][1]["observed"]["watch"] = "left"
        self.assertRaisesRegex(ValueError, "02 / watch", self.build)
        self.assertFalse(self.out.exists())

    def test_prompt(self):
        self.data["prompt"] += " @IMAGE_3"
        self.assertRaises(ValueError, self.build)

    def test_limit(self):
        self.data["keys"] *= 6
        self.assertRaisesRegex(ValueError, "1 to 10", self.build)

    def test_path(self):
        self.data["keys"][0] = "../portrait.png"
        self.assertRaises(ValueError, self.build)

#!/usr/bin/env python3
"""Exercise the validator on an entirely synthetic, disposable sprite grid."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image, ImageDraw

from validate_grid import validate


class GridTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "manifest.json"
        self.image = self.root / "Idle.png"
        art = Image.new("RGBA", (24, 32))
        draw = ImageDraw.Draw(art)
        for row in range(4):
            for col in range(3):
                x, y = col*8, row*8
                draw.rectangle((x+2, y+2, x+5, y+5), fill=(10, 200, 150, 255))
        art.save(self.image)
        self.manifest = {"sheets": [{"id":"idle", "file":"Idle.png", "cell":[8,8],
            "directions":["down","right","up","left"], "durations_ms":[120,120,120], "anchor":[4,6]}]}

    def run_manifest(self, change=None):
        data = copy.deepcopy(self.manifest)
        if change:
            change(data["sheets"][0])
        self.path.write_text(json.dumps(data), encoding="utf-8")
        return validate(self.path)

    def test_valid(self):
        result = self.run_manifest()
        self.assertEqual(result[0][:3], ("idle", 4, 3))
        self.assertEqual(len(result[0][3]), 64)

    def test_invalid_duration(self):
        with self.assertRaisesRegex(ValueError, "positive integers"):
            self.run_manifest(lambda s: s.update(durations_ms=[120,0,120]))

    def test_wrong_size(self):
        with self.assertRaisesRegex(ValueError, "image size"):
            self.run_manifest(lambda s: s.update(cell=[9,8]))

    def test_duplicate_direction(self):
        with self.assertRaisesRegex(ValueError, "directions"):
            self.run_manifest(lambda s: s.update(directions=["down","down","up","left"]))

    def test_bad_anchor(self):
        with self.assertRaisesRegex(ValueError, "anchor"):
            self.run_manifest(lambda s: s.update(anchor=[8,6]))

    def test_path_escape(self):
        with self.assertRaisesRegex(ValueError, "escapes"):
            self.run_manifest(lambda s: s.update(file="../Idle.png"))

    def test_opaque(self):
        Image.new("RGBA", (24,32), (255,255,255,255)).save(self.image)
        with self.assertRaisesRegex(ValueError, "transparent"):
            self.run_manifest()

    def test_empty_frame(self):
        with Image.open(self.image) as original:
            art = original.copy()
        art.paste((0,0,0,0), (0,0,8,8))
        art.save(self.image)
        with self.assertRaisesRegex(ValueError, "empty frame"):
            self.run_manifest()
        self.assertEqual(len(self.run_manifest(lambda s: s.update(allow_empty=True))), 1)


    def test_end_to_end_animation_export(self):
        """A tiny independent playback consumer verifies actual frame order and timing."""
        source = Image.new("RGBA", (24, 8))
        draw = ImageDraw.Draw(source)
        for column, color in enumerate(((255,0,0,255), (0,255,0,255), (0,0,255,255))):
            draw.rectangle((column*8+2, 2, column*8+5, 5), fill=color)
        source.save(self.image)
        self.manifest["sheets"][0]["directions"] = ["default"]
        self.manifest["sheets"][0]["durations_ms"] = [100, 160, 230]
        self.run_manifest()
        with Image.open(self.image) as packed:
            frames = [packed.crop((i*8, 0, (i+1)*8, 8)) for i in range(3)]
        animation = self.root / "preview.gif"
        frames[0].save(animation, save_all=True, append_images=frames[1:],
                       duration=[100,160,230], loop=0, disposal=2)
        with Image.open(animation) as playback:
            self.assertEqual(playback.n_frames, 3)
            self.assertEqual(playback.info["loop"], 0)
            for i, expected in enumerate(((255,0,0), (0,255,0), (0,0,255))):
                playback.seek(i)
                self.assertEqual(playback.convert("RGB").getpixel((3,3)), expected)
                self.assertEqual(playback.info["duration"], [100,160,230][i])

if __name__ == "__main__":
    unittest.main()

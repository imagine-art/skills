"""Run with python3 scripts/test-story-blocking.py on a host with c++."""
import pathlib
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

SOURCE = pathlib.Path(__file__).resolve().parents[1] / "skills/story/scripts/blocking.cpp"
SHOT = "16 9 42\n0 1 6 0 1 4\n0 1 0 0 1 0\n-1 0 1 1 0 1\n0 0 0 0 0 0\n"


class Blocking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.exe = pathlib.Path(folder.name) / "blocking"
        subprocess.run(["c++", "-std=c++17", str(SOURCE), "-o", str(cls.exe)], check=True)

    def render(self, data):
        return subprocess.run([str(self.exe)], input=data, text=True, capture_output=True)

    def test_nearer_actor_drawn_last_and_crosses_centre(self):
        root = ET.fromstring(self.render(SHOT).stdout)
        panels = root.findall("{*}g/{*}svg")
        self.assertEqual(len(panels), 3)
        for panel in panels:
            self.assertEqual([e.text for e in panel.findall("{*}g/{*}text")], ["2", "1"])
        x = [float(panel.findall("{*}g")[-1].get("transform").split("(")[1].split()[0]) for panel in panels]
        self.assertLess(x[0], 320)
        self.assertEqual(x[1], 320)
        self.assertGreater(x[2], 320)

    def test_offscreen_marker(self):
        self.assertIn("crop 1", self.render(SHOT + "0 0 10 0 0 10").stdout)

    def test_invalid_plans(self):
        for data in ("", SHOT + "1", SHOT.replace("16 9", "16 0"), SHOT.replace("0 1 6", "0 1 0")):
            self.assertNotEqual(self.render(data).returncode, 0)


if __name__ == "__main__":
    unittest.main()

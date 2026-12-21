import unittest
import tempfile
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch
from newton_usage import parse_snapshot, query_limits, drop, FIVE, WEEK, load_skin, save_skin


class Tests(unittest.TestCase):
    def test_reading(self):
        b = {"primary": {"usedPercent": 25, "windowDurationMins": WEEK, "resetsAt": 900},
             "secondary": {"usedPercent": 8, "windowDurationMins": FIVE, "resetsAt": 800}}
        self.assertEqual(parse_snapshot({"rateLimits": b})[WEEK]["remaining"], 75)
        self.assertEqual(parse_snapshot({"rateLimits": b})[FIVE]["remaining"], 92)
    def test_unknown_window(self):
        with self.assertRaises(ValueError):
            parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": 15, "usedPercent": 25}}})
    def test_week_only(self):
        a = parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": WEEK, "usedPercent": 4}}})
        self.assertNotIn(FIVE, a)
    def test_bad_percent(self):
        with self.assertRaises(ValueError):
            parse_snapshot({"rateLimits": {"primary": {"windowDurationMins": WEEK, "usedPercent": 130}}})
    def test_drop(self):
        self.assertEqual(drop({WEEK: {"remaining": 95, "reset": 100}},
                              {WEEK: {"remaining": 75, "reset": 100}}), 20)
        self.assertIsNone(drop({WEEK: {"remaining": 25, "reset": 100}},
                               {WEEK: {"remaining": 99, "reset": 100000}}))
    def test_protocol(self):
        real_popen = subprocess.Popen
        fake = Path(__file__).with_name("mock_server.py")
        def popen(*args, **kwargs):
            return real_popen([sys.executable, str(fake)], **kwargs)
        with patch("newton_usage.subprocess.Popen", side_effect=popen):
            result = query_limits("mock", timeout=5)
        self.assertEqual(result[WEEK]["remaining"], 75)
        self.assertEqual(result[FIVE]["remaining"], 92)

    def test_skin_preferences(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            with patch("newton_usage.local_dir", return_value=folder):
                self.assertEqual(load_skin(), "classic")
                save_skin("bar")
                self.assertEqual(load_skin(), "bar")
                save_skin("invalid")
                self.assertEqual(load_skin(), "bar")
                (folder / "preferences.json").write_text("not json")
                self.assertEqual(load_skin(), "classic")

    def test_render_skins(self):
        from renderer import render, render_bar, SKIN_SIZES
        readings=[("5 horas", 100, "3 h 25 m", "#ffd274"), ("Semanal", 0, "6 d 10 h", "#2ee0c2")]
        for skin, draw in (("classic",render),("bar",render_bar)):
            for scale in (.85,1,1.25,2):
                im=draw(scale,readings,"Actualizado 10:25","#97a7ba")
                self.assertEqual(im.size,tuple(round(v*scale) for v in SKIN_SIZES[skin]))
                self.assertEqual(im.mode,"RGBA")
                self.assertEqual(im.getpixel((0,0))[3],0)
                self.assertEqual(im.getpixel((im.width//2,im.height//2))[3],255)

    def test_bar_states(self):
        from renderer import render_bar
        r=[("5 horas",None,"—","#ffd274"),("Semanal",80,"No informado","#2ee0c2")]
        for status, failed in (("Consultando…", False),("DEMO · datos simulados",False),
                               ("Sin conexión · dato anterior",True),("Alerta de consumo",False)):
            self.assertEqual(render_bar(1,r,status,"#ff777d",failed).size,(350,28))


if __name__ == "__main__":
    unittest.main()

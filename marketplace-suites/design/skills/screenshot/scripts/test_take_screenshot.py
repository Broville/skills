import tempfile,unittest,sys
from pathlib import Path
from unittest.mock import patch
import take_screenshot as s
PNG=b'\x89PNG\r\n\x1a\n'+b'\0'*32
class ScreenshotTests(unittest.TestCase):
    def invoke(self,path,content,extra=()):
        def capture(dest,args):dest.write_bytes(content)
        with patch.object(sys,'argv',['capture','--path',str(path),*extra]),patch.object(s,'detect_display_server',return_value='x11'),patch.object(s,'capture_x11',side_effect=capture):
            s.main()
    def test_new_and_existing(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'capture.png';self.invoke(p,PNG);self.assertEqual(p.read_bytes(),PNG)
            with self.assertRaises(SystemExit):self.invoke(p,PNG+b'x')
            self.assertEqual(p.read_bytes(),PNG)
    def test_invalid_capture(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'capture.png'
            with self.assertRaises(SystemExit):self.invoke(p,b'not a png')
            self.assertFalse(p.exists())
if __name__=='__main__':unittest.main()

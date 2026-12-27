import tempfile, unittest, sys
from pathlib import Path
from unittest.mock import patch
import generate_pdf as g

class PDFTests(unittest.TestCase):
    def test_literal_markup_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/'fixture.pdf'
            # The literal tag must not load a file or URL.
            with patch.object(sys,'argv',['pdf','--output',str(out),'--title','A < B & C','--body','<img src="file:///nonexistent">']):
                g.main()
            original=out.read_bytes();self.assertTrue(original.startswith(b'%PDF-'))
            with patch.object(sys,'argv',['pdf','--output',str(out)]),self.assertRaises(SystemExit):
                g.main()
            self.assertEqual(out.read_bytes(),original)

if __name__=='__main__':unittest.main()

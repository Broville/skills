import json
import tempfile
import unittest
from pathlib import Path
from new_notebook import make_notebook,write_notebook

class NotebookTests(unittest.TestCase):
    def test_both_templates(self):
        for kind in ('experiment','tutorial'):
            notebook=make_notebook(kind,'Title')
            self.assertEqual(notebook['nbformat'],4)
            self.assertIn('Title',notebook['cells'][0]['source'][0])
            self.assertTrue(all(c.get('execution_count') is None and c.get('outputs')==[] for c in notebook['cells'] if c['cell_type']=='code'))
    def test_no_clobber(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'fresh.ipynb'
            write_notebook(out,'experiment','First')
            original=out.read_bytes()
            with self.assertRaises(FileExistsError):write_notebook(out,'tutorial','Second')
            self.assertEqual(out.read_bytes(),original)
            self.assertEqual(json.loads(original)['nbformat'],4)
    def test_invalid_title_and_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):write_notebook(Path(tmp)/'x.ipynb','experiment','\ncode')
            with self.assertRaises(ValueError):write_notebook(Path(tmp)/'x.txt','experiment','OK')

if __name__=='__main__':unittest.main()

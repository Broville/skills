import ast, re, unittest
from pathlib import Path
from urllib.parse import parse_qs,urlparse

path=Path(__file__).with_name('get_transcript.py')
module=ast.parse(path.read_text(encoding='utf-8'))
wanted={'YOUTUBE_DOMAINS','VIDEO_ID','extract_video_id'}
parts=[]
for node in module.body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in wanted for t in node.targets):
        parts.append(node)
    elif isinstance(node,ast.FunctionDef) and node.name in wanted:
        parts.append(node)
namespace={'re':re,'parse_qs':parse_qs,'urlparse':urlparse}
exec(compile(ast.Module(body=parts,type_ignores=[]),str(path),'exec'),namespace)
parse=namespace['extract_video_id']
class URLTests(unittest.TestCase):
    def test_supported(self):
        id_='AbCdEf123_-'
        for raw in [id_,f'https://www.youtube.com/watch?v={id_}',f'youtu.be/{id_}?t=4',f'https://m.youtube.com/shorts/{id_}',f'https://youtube.com/embed/{id_}']:
            self.assertEqual(parse(raw),id_,raw)
    def test_disallowed(self):
        for raw in ['https://evilyoutube.com/watch?v=AbCdEf123_-','https://youtube.com.example/watch?v=AbCdEf123_-','https://youtube.com@evil.example/watch?v=AbCdEf123_-','https://evil.example/?x=youtube.com/watch?v=AbCdEf123_-','AbCdEf123_','https://youtube.com/watch?v=AbCdEf123_-&v=zzzzzzzzzzz','https://youtube.com/watchdog?v=AbCdEf123_-']:
            with self.assertRaises(ValueError,msg=raw):parse(raw)
if __name__=='__main__':unittest.main()

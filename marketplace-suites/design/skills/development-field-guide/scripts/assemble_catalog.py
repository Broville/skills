#!/usr/bin/env python3
"""Assemble verified schema-v2 static guide, no hosting."""
import argparse,shutil,hashlib,re
from pathlib import Path
from validate_catalog import validate
p=argparse.ArgumentParser(description=__doc__);p.add_argument('catalog',type=Path);p.add_argument('index',type=Path);p.add_argument('output',type=Path);p.add_argument('--allow-example',action='store_true');p.add_argument('--previous-catalog',type=Path);p.add_argument('--previous-index',type=Path);a=p.parse_args()
c,i=validate(a.catalog,a.index,a.allow_example,a.previous_catalog,a.previous_index)
runtime=Path(__file__).resolve().parents[1]/'templates'/'guide'
files={'index.html','guide.css','guide.js','catalog-resolver.js','reference-catalog.json','guide.json','.nojekyll'}
assets={v['asset']['file'] for v in i['captures'].values()}
assert not assets&files
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
for f in files-{'reference-catalog.json','guide.json','.nojekyll'}:shutil.copyfile(runtime/f,out/f)
shutil.copyfile(a.catalog,out/'reference-catalog.json');shutil.copyfile(a.index,out/'guide.json')
(out/'.nojekyll').touch()
for f in assets:
 dest=out/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a.index.parent/f,dest)
# Content-derived queries prevent a warmed browser from mixing guide releases.
def digest(f):return hashlib.sha256((out/f).read_bytes()).hexdigest()[:12]
js=out/'guide.js';text=js.read_text()
for f in ('catalog-resolver.js','reference-catalog.json','guide.json'):
 text=re.sub(re.escape(f)+r'(?:\?v=[0-9a-f]+)?',f+'?v='+digest(f),text)
js.write_text(text)
html=out/'index.html';text=html.read_text()
for f in ('guide.js','guide.css'):text=re.sub(re.escape(f)+r'(?:\?v=[0-9a-f]+)?',f+'?v='+digest(f),text)
html.write_text(text)
print(f'Assembled {len(assets)} assets; no publishing: {out}')

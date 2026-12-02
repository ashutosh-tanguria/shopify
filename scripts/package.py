from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
r=Path(__file__).resolve().parents[1];d=r/'dist';d.mkdir(exist_ok=True)
def build(dest,files,base):
 with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(files):
   if p.is_file() and not any(x in ('node_modules','__pycache__','.git') for x in p.parts) and not p.name.startswith('.env'):
    z.write(p,p.relative_to(base))
 with ZipFile(dest) as z:assert z.testzip() is None
 print(dest.name, dest.stat().st_size,'bytes')
build(d/'velmont-shopify-theme.zip',(r/'theme').rglob('*'),r/'theme')
files=[r/'README.md',r/'package.json',r/'package-lock.json',r/'.gitignore']
for folder in ['preview','catalog','content','docs','scripts','tests','theme']:
 files.extend((r/folder).rglob('*'))
build(d/'velmont-demo.zip',files,r)
build(d/'velmont-screenshots.zip',(r/'screenshots').rglob('*'),r/'screenshots')
src=[r/'README.md',r/'HANDOFF.md',r/'CHANGELOG.md',r/'TEST_REPORT.md',r/'package.json',r/'package-lock.json',r/'.gitignore']
for folder in ['preview','catalog','content','docs','scripts','tests','theme','screenshots']:
 src.extend((r/folder).rglob('*'))
build(d/'velmont-source.zip',[x for x in src if x.exists()],r)

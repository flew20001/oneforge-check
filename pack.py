import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

files = ['check.py','requirements.txt','examples/studio.html','examples/studio.json',
         'README.md','guide-zh.md','tests/test_check.py']
dist = Path('dist')
dist.mkdir(exist_ok=True)
path = dist/'oneforge-check-0.1.0.zip'
with ZipFile(path,'w') as z:
    for name in files:
        src=Path(name)
        assert src.is_file() and not src.is_symlink()
        info=ZipInfo(name)
        info.external_attr=0o100644<<16
        z.writestr(info,src.read_bytes().replace(b'\r\n',b'\n'),compress_type=ZIP_DEFLATED)
with ZipFile(path) as z:
    assert not z.testzip()
line=hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name
(dist/'SHA256SUMS.txt').write_text(line+'\n',encoding='ascii',newline='\n')
print(line)

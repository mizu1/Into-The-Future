"""Build a separate Windows x64 onedir archive. No game files or user config."""
import argparse
from importlib import metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

root = Path(__file__).resolve().parents[1]
ver = json.loads((root/'.metadata/metadata.json').read_text('utf-8-sig'))['version']
name = 'ITF-Receipts-'+ver+'-win64'
parser=argparse.ArgumentParser()
parser.add_argument('--modules',type=Path,help='Existing Python module directory with Frida 17.32.3')
args=parser.parse_args()
if sys.platform!='win32' or sys.maxsize < 2**32:
    raise SystemExit('Build with Windows x64 Python.')
if args.modules:
    sys.path.insert(0,str(args.modules.resolve()))
import frida
if frida.__version__ != '17.32.3':
    raise RuntimeError('Expected frida==17.32.3')
source=Path(frida.__file__).resolve().parent.parent
if not (root/'tools/receipt/goods.json').is_file():
    raise RuntimeError('Run tools/build_itf.py first.')
out = root/'outputs'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix='itf-release-') as work:
    work = Path(work)
    env = dict(os.environ,PYTHONPATH=str(source),PYTHONUTF8='1')
    cmd = [sys.executable,'-B','-m','PyInstaller','--onedir','--console','--noupx',
           '--name','ITF-Receipts','--workpath',str(work/'build'),'--distpath',str(work/'dist'),
           '--specpath',str(work),'--log-level','ERROR','--paths',str(source),
           '--collect-all','frida','--add-data',str(root/'tools/receipt')+';receipt',
           str(root/'tools/itf_companion.py')]
    subprocess.run(cmd,env=env,check=True,cwd=work)
    folder=work/'dist/ITF-Receipts'
    for key in ('receipts.js','goods.json','link/.metadata/metadata.json',
                'link/common/scripted_effects/zz_itf_receipt_link.txt',
                'link/common/scripted_triggers/zz_itf_receipt_link.txt'):
        assert (folder/'_internal/receipt'/key).read_bytes()==(root/'tools/receipt'/key).read_bytes()
    assert any(folder.rglob('_frida*.pyd'))
    licenses=folder/'licenses'
    licenses.mkdir()
    shutil.copyfile(source/'frida-17.32.3.dist-info/licenses/COPYING',licenses/'Frida.txt')
    shutil.copyfile(Path(sys.base_prefix)/'LICENSE.txt',licenses/'Python.txt')
    boot=metadata.distribution('pyinstaller')
    for file in boot.files or []:
        if file.name=='COPYING.txt':
            shutil.copyfile(boot.locate_file(file),licenses/'PyInstaller.txt')
            break
    shutil.copyfile(root/'docs/单机组件安装.md',folder/'README.md')
    shutil.copyfile(root/'docs/刚需消费抵扣.md',folder/'配给说明.md')
    # Support a standalone preflight without launching a game.
    (folder/'check.cmd').write_bytes(b'@echo off\r\n"%~dp0ITF-Receipts.exe" --check\r\npause\r\n')
    archive=out/(name+'.zip')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(folder.rglob('*')):
            if f.is_file():
                assert f.suffix not in ('.log','.v3','.jsonl') and 'LocalData' not in f.parts
                z.write(f,name+'/'+f.relative_to(folder).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
    print(archive)

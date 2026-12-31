"""Local single-player companion. No remote or already running game targets."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

BUILD = 'E7FE351A1428A6FC402C3C3369E682671A3483C76CEBC1969DF50C84E8056A25'
GOODS = '5EF25E76D498CD4A8603732712A8248E03CB782D9E41BB95DABA6DFD87FEB0AB'
ROOT = Path(__file__).resolve().parent/'receipt'

def fingerprint(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()

def validate(game, mods, alias):
    if (game != Path('E:/Steam/steamapps/common/Victoria 3/binaries/victoria3.exe')
            or fingerprint(game) != BUILD
            or fingerprint(game.parents[1]/'game/common/goods/00_goods.txt') != GOODS):
        raise RuntimeError('当前游戏或商品清单与已验证的 1.15.3 不符，已停用单机组件。')
    if not alias.samefile(ROOT.parents[1]):
        raise RuntimeError('项目路径不匹配。')
    for item in mods:
        folder = Path(item['path'])
        if folder.resolve() == alias.resolve():
            continue
        if not folder.is_dir() or (folder/'common/goods').exists():
            raise RuntimeError('刚需抵扣需要原版商品序号，请先检查其他商品模组。')
    for relpath in ('.metadata/metadata.json', 'common/scripted_effects/zz_itf_receipt_link.txt',
                    'common/scripted_triggers/zz_itf_receipt_link.txt'):
        if not (ROOT/'link'/relpath).is_file():
            raise FileNotFoundError(relpath)

def runtime(home):
    bundled = home/'ReceiptRuntime'
    if (bundled/'frida/__init__.py').exists():
        sys.path.insert(0, str(bundled))
    import frida
    if frida.__version__ != '17.32.3':
        raise RuntimeError('此版本需本机 Frida 17.32.3。')
    return frida

def play(game, home, profile, alias):
    cfg = profile/'content_load.json'
    before = cfg.read_bytes()
    data = json.loads(before.decode('utf-8-sig'))
    validate(game, data['enabledMods'], alias)
    frida = runtime(home)
    data['enabledMods'].append({'path': (alias/'tools/receipt/link').as_posix()})
    active = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
    script_source = (ROOT/'receipts.js').read_text('utf-8-sig')
    def receive(message, _):
        record = message.get('payload',message)
        with (profile/'itf-receipts.jsonl').open('a',encoding='utf-8') as stream:
            print(json.dumps(record), file=stream)
        if 'fault' in record or 'type' in record:
            print('结算异常，请退出游戏并检查 itf-receipts.jsonl。',flush=True)
        if 'ready' in record:
            print('单机抵扣组件已就绪。请在日志里手动开启。游戏结束前请保留此窗口。',flush=True)
    print('仅限单机。读另一个存档前请停发并退出游戏。',flush=True)
    cfg.write_bytes(active)
    try:
        proc = subprocess.Popen([str(game), '-userdir='+profile.as_posix(), '-debug_mode'],cwd=game.parent)
        try:
            session = frida.attach(proc.pid)
            script = session.create_script(script_source)
            script.on('message',receive)
            script.load()
        except Exception:
            print('组件加载失败。请退出本次游戏，普通启动仍可使用手动补贴。',flush=True)
            raise
        proc.wait()
    finally:
        if cfg.read_bytes() == active:
            cfg.write_bytes(before)


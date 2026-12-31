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
    if (game.name.lower() != 'victoria3.exe' or game.parent.name.lower() != 'binaries'
            or fingerprint(game) != BUILD
            or fingerprint(game.parents[1]/'game/common/goods/00_goods.txt') != GOODS):
        raise RuntimeError('当前游戏或商品清单与已验证的 1.15.3 不符，已停用单机组件。')
    meta = json.loads((alias/'.metadata/metadata.json').read_text('utf-8-sig'))
    overlay = json.loads((ROOT/'link/.metadata/metadata.json').read_text('utf-8-sig'))
    if (meta['version'] != overlay['version'] or not (alias/'common/scripted_effects/zz_itf_receipts.txt').is_file()
            or not any(Path(entry['path']).resolve() == alias.resolve() for entry in mods)):
        raise RuntimeError('请在官方启动器中启用与单机组件同版本的 Into The Future。')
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
    if not getattr(sys,'frozen',False) and (bundled/'frida/__init__.py').exists():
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
    local = alias/'tools/receipt/link'
    link = local if local.is_dir() and local.samefile(ROOT/'link') else ROOT/'link'
    data['enabledMods'].append({'path': link.as_posix()})
    active = json.dumps(data, ensure_ascii=False, indent=2).encode('utf-8')
    script_source = (ROOT/'receipts.js').read_text('utf-8-sig')
    catalog = (ROOT/'goods.json').read_text('utf-8')
    if len(json.loads(catalog)) != 35 or script_source.count('/*GAME_GOODS*/null') != 1:
        raise RuntimeError("单机组件与商品清单不匹配。")
    script_source = script_source.replace('/*GAME_GOODS*/null',catalog)
    def receive(message, _):
        record = message.get('payload',message)
        with (profile/'itf-receipts.jsonl').open('a',encoding='utf-8') as stream:
            print(json.dumps(record), file=stream)
        if 'fault' in record or 'type' in record:
            print('结算异常，请退出游戏并检查 itf-receipts.jsonl。',flush=True)
        if 'ready' in record:
            print('单机抵扣组件已就绪。请在日志里手动开启。游戏结束前请保留此窗口。',flush=True)
    print('仅限单机。读另一个存档前请停发并退出游戏。',flush=True)
    try:
        cfg.write_bytes(active)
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


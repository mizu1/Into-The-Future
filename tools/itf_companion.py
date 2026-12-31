"""Standalone Windows launcher for the optional single-player receipts extension."""
import ctypes
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import winreg

import itf_local_receipts as companion

def documents():
    path = ctypes.create_unicode_buffer(32768)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, path) != 0:
        raise RuntimeError('无法定位 Windows 文档目录。')
    return Path(path.value)/'Paradox Interactive/Victoria 3'

def game_paths():
    # Steam library locations may differ from the Steam installation itself.
    roots = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as key:
            roots.append(Path(winreg.QueryValueEx(key, 'SteamPath')[0]))
    except OSError:
        pass
    roots += [Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'))/'Steam',Path('E:/Steam')]
    for root in dict.fromkeys(roots):
        vdf = root/'steamapps/libraryfolders.vdf'
        libraries = [root]
        if vdf.is_file():
            libraries.extend(Path(p.replace('\\\\','\\')) for p in re.findall(
                r'"path"\s+"([^"]+)"', vdf.read_text('utf-8-sig',errors='replace')))
        for lib in libraries:
            game=lib/'steamapps/common/Victoria 3/binaries/victoria3.exe'
            if game.is_file():
                yield game

def resolve_config(original):
    cfg=original/'content_load.json'
    if not cfg.is_file():
        raise RuntimeError('请先在官方启动器中启用 Into The Future，运行一次游戏并退出。')
    config=json.loads(cfg.read_text('utf-8-sig'))
    found=[]
    for item in config.get('enabledMods',[]):
        folder=Path(item['path'])
        if not folder.is_absolute():
            folder=original/folder
        item['path']=folder.as_posix()
        if (folder/'common/scripted_effects/zz_itf_receipts.txt').is_file():
            found.append(item)
    if len(found)!=1:
        raise RuntimeError('官方播放集应启用一份 Into The Future 0.21.0，请勿同时启用本地和工坊版。')
    return config,found[0]

def junction(alias, source):
    if alias.exists() and alias.samefile(source):
        return
    if os.path.lexists(alias) or not source.is_dir():
        raise RuntimeError('无法安全连接已有目录 '+str(alias))
    # Pass paths as data. Existing game directories are never replaced.
    env=dict(os.environ, ITF_ALIAS=str(alias), ITF_FROM=str(source))
    subprocess.run(['powershell.exe','-NoProfile','-Command',
        "New-Item -ItemType Junction -Path $env:ITF_ALIAS -Target $env:ITF_FROM -ErrorAction Stop | Out-Null"],
        env=env,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    if not alias.samefile(source):
        raise RuntimeError('目录连接失败。')

def prepare_profile(original, home, config, entry):
    profile=home/'User'
    profile.mkdir(parents=True,exist_ok=True)
    if profile.resolve()!=profile.parent.resolve()/'User' or profile.samefile(original):
        raise RuntimeError('单机组件需要自己的配置目录。')
    for name in ('save games','shadercache'):
        junction(profile/name,original/name)
    for name in ('pdx_settings.json','user_bindings/user.bindings'):
        src,dest=original/name,profile/name
        if src.is_file() and not dest.exists():
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(src,dest)
    folder=Path(entry['path'])
    if not str(folder).isascii():
        alias=home/'ITF'
        junction(alias,folder)
        entry['path']=alias.as_posix()
    (profile/'content_load.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),'utf8')
    return profile,Path(entry['path'])

def main(check=False):
    root=Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
    home=root/'LocalData'
    if not str(home).isascii() or ' ' in str(home):
        raise RuntimeError('请把单机组件解压到英文无空格的可写目录，例如 D:/ITF-Receipts。')
    game=next(game_paths(),None)
    if game is None:
        raise FileNotFoundError('没有在 Steam 库中找到维多利亚 3。')
    original=documents()
    config,entry=resolve_config(original)
    companion.validate(game,config['enabledMods'],Path(entry['path']))
    companion.runtime(home)
    print('检查通过。游戏 1.15.3，模组 0.21.0，结算组件已安装。')
    if check:
        return
    active=subprocess.check_output(['tasklist.exe','/FI','IMAGENAME eq victoria3.exe','/NH'],
                                   creationflags=subprocess.CREATE_NO_WINDOW)
    if b'victoria3.exe' in active.lower():
        raise RuntimeError('请先退出正在运行的维多利亚 3。')
    profile,alias=prepare_profile(original,home,config,entry)
    companion.play(game,home,profile,alias)

if __name__=='__main__':
    try:
        if sys.argv[1:] not in ([],['--check']):
            raise RuntimeError('只支持双击启动或 --check 检查。')
        main(sys.argv[1:]==['--check'])
    except Exception as error:
        print('未能启动。',error)
        if not sys.argv[1:] and sys.stdin.isatty():
            input('按回车退出。')
        sys.exit(1)

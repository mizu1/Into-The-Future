"""Start the local Victoria 3 mod through an ASCII path, keeping the launcher intact."""
import ctypes
import json
from pathlib import Path
import shutil
import subprocess
import sys

MOD = Path(__file__).resolve().parents[1]
ORIGINAL = MOD.parents[1]
HOME = Path("E:/Victoria3-ITF")
ALIAS = HOME / "Into The Future"
PROFILE = HOME / "Profile"
SCORE = HOME / "ITF_Score"
GAME = Path("E:/Steam/steamapps/common/Victoria 3/binaries/victoria3.exe")


def sync_story(score):
    """Refresh the local event overlay without freezing the main mod's event."""
    name = "events/itf_abundant_depression.txt"
    src, dst = MOD / name, score / name
    anchor = "itf_abundant_depression.1 = {"
    cue = """    immediate = {
        if = {
            limit = { is_player = yes NOT = { has_variable = itf_played_crisis } }
            set_variable = itf_played_crisis
            set_variable = { name = itf_score_story days = 120 }
            play_music_cue = itf_crisis
        }
    }"""
    base = src.read_text(encoding="utf-8-sig") if src.exists() else ""
    # If a later release changes the hook, defer to its event.
    if base.count(anchor) != 1 or "immediate =" in base or "play_music_cue = itf_crisis" in base:
        if dst.exists() and "itf_played_crisis" in dst.read_text(encoding="utf-8-sig"):
            dst.replace(dst.with_suffix(".txt.disabled"))
        return
    patched = base.replace(anchor, anchor + "\n" + cue).strip() + "\n"
    if not dst.exists() or dst.read_text(encoding="utf-8-sig") != patched:
        dst.parent.mkdir(exist_ok=True, parents=True)
        tmp = dst.with_suffix(".new")
        tmp.write_text(patched, encoding="utf-8-sig")
        tmp.replace(dst)


def prepare(profile):
    if not GAME.is_file():
        raise FileNotFoundError(GAME)
    if not ALIAS.samefile(MOD):
        raise RuntimeError("MOD 英文路径没有指向当前项目。请检查 " + str(ALIAS))
    if profile == PROFILE:
        for name in ("save games", "shadercache"):
            if not (profile / name).samefile(ORIGINAL / name):
                raise RuntimeError("目录连接无效：" + str(profile / name))
        for name in ("pdx_settings.json", "user_bindings/user.bindings"):
            source, dest = ORIGINAL / name, profile / name
            if source.is_file() and not dest.exists():
                dest.parent.mkdir(exist_ok=True)
                shutil.copyfile(source, dest)
    cfg = json.loads((ORIGINAL / "content_load.json").read_text(encoding="utf-8-sig"))
    mods = cfg.setdefault("enabledMods", [])
    for entry in mods:
        if Path(entry.get("path", "")).resolve() == MOD:
            entry["path"] = str(ALIAS)
            break
    else:
        mods.append({"path": str(ALIAS)})
    # Keep personal audio outside the shared project and Workshop build.
    if (SCORE / ".metadata/metadata.json").is_file() and (SCORE / "music/itf_tracks.txt").is_file():
        sync_story(SCORE)
        if not any(Path(e.get("path","")).resolve()==SCORE for e in mods):
            mods.append({"path": SCORE.as_posix()})
    dest = profile / "content_load.json"
    temp = dest.with_suffix(".new")
    temp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(dest)


def launch(profile=PROFILE, args=()):
    prepare(profile)
    return subprocess.Popen([str(GAME), "-userdir=" + profile.as_posix(), *args], cwd=GAME.parent)


def main():
    if sys.argv[1:] == ["--prepare"]:
        prepare(PROFILE)
        return
    running = subprocess.check_output(
        ["tasklist.exe", "/FI", "IMAGENAME eq victoria3.exe", "/NH"],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    if b"victoria3.exe" in running.lower():
        raise RuntimeError("游戏正在运行。请先保存并完全退出《维多利亚3》，再使用此快捷方式。")
    if sys.argv[1:] == ["--receipts"]:
        import itf_local_receipts
        prepare(PROFILE)
        itf_local_receipts.play(GAME, HOME, PROFILE, ALIAS)
        return
    game = launch()
    try:
        game.wait(timeout=12)
    except subprocess.TimeoutExpired:
        return
    raise RuntimeError("游戏启动后很快退出。请确认 Steam 已运行，并检查 " + str(PROFILE / "logs"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        if sys.stderr is not None:
            raise
        ctypes.windll.user32.MessageBoxW(None, str(exc), "Victoria 3 - Into The Future", 0x10)

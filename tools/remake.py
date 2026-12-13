#!/usr/bin/env python3
"""Remake Everything command line tools.

Python 3.9+ and the standard library. FFmpeg and ffprobe must be on PATH,
or set FFMPEG and FFPROBE to their paths.

  remake.py new 002 interstellar-docking        start a remake folder from the template
  remake.py probe clip.mp4                       frame-accurate facts about a video
  remake.py ingest clip.mp4 --out work/ref       trim, hash and contact-sheet a reference
  remake.py sheet video.mp4 --every 12           numbered contact sheet
  remake.py diff ref.mp4 remake.mp4 --out d      per-frame SSIM and an edge overlay
  remake.py compare --ref r.mp4 --remake m.mp4   frame-locked comparison film
  remake.py validate remakes/002-...             check a remake folder before commit
  remake.py gallery                              rebuild the README galleries
  remake.py site --out site                      build the gallery website (GitHub Pages)
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "tools" / "fonts" / "Inter-Regular.otf"
SCHEMA = "remake-everything/0.1"
DEFAULT_END_CARD = "Remade with Remake Everything|github.com/flowith-ai/remake-everything"
MAX_FILE_BYTES = 95 * 1024 * 1024
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
ASPECTS = {
    "4:5": (1080, 1350, "stack"),
    "9:16": (1080, 1920, "stack"),
    "1:1": (1080, 1080, "stack"),
    "16:9": (1920, 1080, "side"),
}


class Fail(Exception):
    pass


# ---------------------------------------------------------------- ffmpeg

def tool(name):
    path = os.environ.get(name.upper()) or shutil.which(name)
    if not path:
        raise Fail(f"{name} not found. Install FFmpeg or set {name.upper()}=/path/to/{name}.")
    return path


def run(cmd, quiet=True):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        tail = "\n".join(proc.stderr.strip().splitlines()[-12:])
        raise Fail(f"command failed ({proc.returncode}): {' '.join(cmd[:6])} …\n{tail}")
    if not quiet:
        sys.stderr.write(proc.stderr)
    return proc.stdout


def ffmpeg(args):
    return run([tool("ffmpeg"), "-hide_banner", "-nostdin", "-y", "-loglevel", "error"] + args)


def ffmpeg_version():
    try:
        first = run([tool("ffmpeg"), "-hide_banner", "-version"]).splitlines()[0]
    except Exception:
        return "unknown"
    return first.split(" Copyright")[0].replace("ffmpeg version ", "")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path, count=True):
    """Frame-accurate facts. count=True decodes the stream to count frames."""
    path = str(path)
    entries = "stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,duration,pix_fmt,sample_rate,channels"
    cmd = [tool("ffprobe"), "-v", "error", "-show_entries", entries + ":format=duration", "-of", "json"]
    if count:
        cmd += ["-count_frames"]
        cmd[cmd.index("-show_entries") + 1] = entries + ",nb_read_frames:format=duration"
    data = json.loads(run(cmd + [path]))
    video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    audio = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not video:
        raise Fail(f"no video stream in {path}")
    rate = video.get("r_frame_rate") or video.get("avg_frame_rate") or "0/1"
    fps = Fraction(rate) if rate != "0/0" else Fraction(0)
    frames = video.get("nb_read_frames") or video.get("nb_frames")
    duration = float(video.get("duration") or data.get("format", {}).get("duration") or 0)
    frames = int(frames) if frames not in (None, "N/A") else int(round(duration * float(fps)))
    return {
        "path": path,
        "width": int(video["width"]),
        "height": int(video["height"]),
        "fps": f"{fps.numerator}/{fps.denominator}",
        "fpsFloat": round(float(fps), 6),
        "frames": frames,
        "seconds": round(frames / float(fps), 6) if fps else duration,
        "codec": video.get("codec_name"),
        "pixFmt": video.get("pix_fmt"),
        "audio": {"codec": audio.get("codec_name"), "rate": int(audio.get("sample_rate", 0)),
                  "channels": audio.get("channels")} if audio else None,
    }


def text(value):
    """Escape a literal for drawtext text=…"""
    return (value.replace("\\", "\\\\\\\\").replace("'", "’").replace(":", "\\:")
            .replace("%", "\\%").replace(",", "\\,"))


def font_arg():
    if not FONT.exists():
        raise Fail(f"missing font {FONT}")
    return str(FONT).replace("\\", "/").replace(":", "\\:")


def label(stream, value, w, h, place="top-left"):
    size = max(18, int(min(w, h) / 20))
    pad = max(12, size // 2)
    x = str(pad) if "left" in place else f"w-tw-{pad}"
    y = str(pad) if "top" in place else f"h-th-{pad}"
    return (f"{stream}drawtext=fontfile='{font_arg()}':text='{text(value)}':fontsize={size}:"
            f"fontcolor=white:x={x}:y={y}:box=1:boxcolor=black@0.5:boxborderw={max(6, size // 3)}")


def cover(w, h):
    return f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1"


# ---------------------------------------------------------------- commands

def cmd_probe(a):
    print(json.dumps(probe(a.video), indent=2))


def cmd_ingest(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    src = Path(a.clip)
    if not src.exists():
        raise Fail(f"{src} does not exist")
    ref = out / "reference.mp4"
    args = []
    if a.start is not None:
        args += ["-ss", str(a.start)]
    args += ["-i", str(src)]
    if a.end is not None:
        span = float(a.end) - float(a.start or 0)
        if span <= 0:
            raise Fail("--end must be after --start")
        args += ["-t", f"{span:.6f}"]
    vf = "setsar=1"
    if a.fps:
        vf = f"fps={a.fps}," + vf
    args += ["-map", "0:v:0", "-map", "0:a:0?", "-vf", vf, "-c:v", "libx264", "-crf", "12",
             "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
             "-movflags", "+faststart", str(ref)]
    ffmpeg(args)
    facts = probe(ref)
    facts["path"] = ref.name
    record = {
        "schema": SCHEMA,
        "source": {"file": src.name, "sha256": sha256(src), "start": a.start, "end": a.end},
        "reference": dict(facts, sha256=sha256(ref)),
        "note": "Local only. Never commit reference footage; record its facts in remake.json instead.",
    }
    (out / "reference.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    every = a.every or max(1, int(round(facts["fpsFloat"] / 2)))
    make_sheet(ref, out / "reference_sheet.jpg", every, a.cols)
    frames = out / "frames"
    frames.mkdir(exist_ok=True)
    ffmpeg(["-i", str(ref), "-vf", f"setpts=N/TB,select='not(mod(n\\,{every}))'", "-fps_mode", "passthrough",
            "-enc_time_base", "1", "-frame_pts", "1", str(frames / "frame_%05d.png")])
    print(json.dumps({"reference": str(ref), "frames": facts["frames"], "fps": facts["fps"],
                      "size": f"{facts['width']}x{facts['height']}", "sheetEvery": every}, indent=2))


def make_sheet(video, out, every, cols, width=360):
    facts = probe(video)
    count = math.ceil(facts["frames"] / every)
    rows = max(1, math.ceil(count / cols))
    size = max(14, width // 12)
    vf = (f"drawtext=fontfile='{font_arg()}':text='%{{n}}':fontsize=h/14:fontcolor=white:"
          f"box=1:boxcolor=black@0.6:x=8:y=8,select='not(mod(n\\,{every}))',"
          f"scale={width}:-2,tile={cols}x{rows}:padding=4:margin=4:color=0x111111")
    ffmpeg(["-i", str(video), "-vf", vf, "-frames:v", "1", "-q:v", "3", str(out)])
    return out


def cmd_sheet(a):
    out = Path(a.out or Path(a.video).with_suffix(".sheet.jpg"))
    make_sheet(a.video, out, a.every, a.cols, a.width)
    print(out)


def aligned(ref, remake, allow_trim):
    r, m = probe(ref), probe(remake)
    if Fraction(r["fps"]) != Fraction(m["fps"]):
        raise Fail(f"frame rates differ: reference {r['fps']} vs remake {m['fps']}. Render the remake at the reference rate.")
    if r["frames"] != m["frames"] and not allow_trim:
        raise Fail(f"frame counts differ: reference {r['frames']} vs remake {m['frames']}. Fix the edit or pass --trim.")
    return r, m, min(r["frames"], m["frames"])


def cmd_diff(a):
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    r, m, n = aligned(a.ref, a.remake, a.trim)
    w = a.width
    h = int(round(w * r["height"] / r["width"] / 2)) * 2
    log = out / "ssim.log"
    graph = (f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(w, h)},format=gray[a];"
             f"[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(w, h)},format=gray[b];"
             f"[a][b]ssim=stats_file='{str(log)}'")
    ffmpeg(["-i", a.ref, "-i", a.remake, "-lavfi", graph, "-f", "null", "-"])
    scores = []
    for line in log.read_text().splitlines():
        hit = re.search(r"n:(\d+).*?All:([0-9.]+)", line)
        if hit:
            scores.append((int(hit.group(1)) - 1, float(hit.group(2))))
    if not scores:
        raise Fail("no SSIM values were written")
    values = sorted(s for _, s in scores)
    worst = sorted(scores, key=lambda x: x[1])[:a.worst]
    report = {
        "schema": SCHEMA,
        "reference": {k: r[k] for k in ("fps", "frames", "width", "height")},
        "remake": {k: m[k] for k in ("fps", "frames", "width", "height")},
        "comparedFrames": n,
        "comparedAt": f"{w}x{h} luma",
        "ffmpeg": ffmpeg_version(),
        "ssim": {
            "mean": round(sum(values) / len(values), 4),
            "p10": round(values[int(0.1 * (len(values) - 1))], 4),
            "min": round(values[0], 4),
        },
        "worstFrames": [{"frame": f, "ssim": round(s, 4)} for f, s in worst],
        "note": "SSIM is a coarse alignment check, not a quality score, and it shifts with the FFmpeg build. Compare scores from the same build only, and read the edge overlay at the worst frames.",
    }
    (out / "diff.json").write_text(json.dumps(report, indent=2) + "\n")
    overlay = out / "edges.mp4"
    graph = (f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(w, h)},edgedetect=low=0.08:high=0.25,format=rgb24,"
             f"colorchannelmixer=rr=1:rg=0:rb=0:gr=0:gg=0.25:gb=0:br=0:bg=0:bb=0.25[a];"
             f"[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(w, h)},edgedetect=low=0.08:high=0.25,format=rgb24,"
             f"colorchannelmixer=rr=0:rg=0:rb=0:gr=0:gg=1:gb=0:br=0:bg=0:bb=1[b];"
             f"[a][b]blend=all_mode=lighten,format=yuv420p")
    ffmpeg(["-i", a.ref, "-i", a.remake, "-lavfi", graph, "-c:v", "libx264", "-crf", "18", str(overlay)])
    every = max(1, n // 24)
    make_sheet(overlay, out / "edges_sheet.jpg", every, 6, 320)
    print(json.dumps({"ssim": report["ssim"], "worstFrames": report["worstFrames"][:5],
                      "overlay": str(overlay), "sheet": str(out / 'edges_sheet.jpg')}, indent=2))


def parse_pass(value):
    parts = value.split("@")
    if len(parts) != 3:
        raise Fail(f"--pass wants file@start@seconds, got {value}")
    return parts[0], float(parts[1]), float(parts[2])


def cmd_compare(a):
    if a.aspect not in ASPECTS:
        raise Fail(f"--aspect must be one of {', '.join(ASPECTS)}")
    W, H, layout = ASPECTS[a.aspect]
    if a.layout:
        layout = a.layout
    r, m, n = aligned(a.ref, a.remake, a.trim)
    fps = r["fps"]
    seconds = n / float(Fraction(fps))
    passes = [parse_pass(p) for p in a.passes or []]
    inputs = ["-i", a.ref, "-i", a.remake]
    for f, _, _ in passes:
        inputs += ["-i", f]
    if layout == "stack":
        pw, ph = W, H // 2
    elif layout == "side":
        pw, ph = W // 2, H
    else:
        pw, ph = W, H
    g = [f"[0:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(pw, ph)},format=yuv444p[ref]",
         f"[1:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(pw, ph)},format=yuv444p[m0]"]
    cur = "m0"
    for i, (_, start, dur) in enumerate(passes):
        g.append(f"[{i + 2}:v]trim=end_frame={n},setpts=PTS-STARTPTS,{cover(pw, ph)},format=yuv444p[p{i}]")
        g.append(f"[{cur}][p{i}]blend=all_expr='if(lt(X\\,W*clip((T-{start})/{dur}\\,0\\,1))\\,B\\,A)'[m{i + 1}]")
        cur = f"m{i + 1}"
    top, bottom = a.top_label, a.bottom_label
    if layout == "wipe":
        start, dur = a.wipe_at, a.wipe_seconds
        g.append(f"[ref][{cur}]blend=all_expr='if(lt(X\\,W*clip((T-{start})/{dur}\\,0\\,1))\\,B\\,A)',"
                 f"drawbox=x='iw*clip((t-{start})/{dur},0,1)-2':y=0:w=4:h=ih:color=white@0.9:t=fill[mix]")
        g.append(label("[mix]", bottom, W, H, "bottom-left") + "," + label("", top, W, H, "bottom-right") + "[main]")
    else:
        g.append(label("[ref]", top, pw, ph) + "[rl]")
        g.append(label(f"[{cur}]", bottom, pw, ph) + "[ml]")
        stack = "vstack" if layout == "stack" else "hstack"
        g.append(f"[rl][ml]{stack}=inputs=2[main]")
    out_label = "main"
    card_text = a.end_card or (None if a.no_end_card else DEFAULT_END_CARD)
    if card_text:
        lines = [s for s in card_text.split("|")]
        size = int(min(W, H) / 22)
        card = f"color=c=0x0b0b0c:s={W}x{H}:r={fps}:d={a.end_seconds},format=yuv444p"
        for i, line in enumerate(lines):
            y = f"(h-{len(lines)}*{int(size * 1.6)})/2+{i}*{int(size * 1.6)}"
            card += (f",drawtext=fontfile='{font_arg()}':text='{text(line)}':fontsize={size if i == 0 else int(size * 0.62)}:"
                     f"fontcolor={'white' if i == 0 else '0xb8b8bc'}:x=(w-tw)/2:y={y}")
        g.append(card + "[card]")
        g.append("[main][card]concat=n=2:v=1:a=0[final]")
        out_label = "final"
        seconds += a.end_seconds
    g.append(f"[{out_label}]format=yuv420p[v]")
    args = inputs + ["-filter_complex", ";".join(g), "-map", "[v]"]
    if a.audio and a.audio != "none":
        if a.audio == "ref":
            if not r["audio"]:
                raise Fail("--audio ref but the reference has no audio")
            args += ["-map", "0:a:0"]
        else:
            args = ["-i", a.audio] + args
            # input indices shift by one when audio comes first
            args = shift_inputs(args)
            args += ["-map", "0:a:0"]
        args += ["-c:a", "aac", "-b:a", "256k", "-af", f"apad,atrim=end={seconds:.6f}"]
    args += ["-r", fps, "-t", f"{seconds:.6f}", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "slow",
             "-movflags", "+faststart", a.out]
    ffmpeg(args)
    facts = probe(a.out, count=False)
    print(json.dumps({"out": a.out, "size": f"{facts['width']}x{facts['height']}", "fps": facts["fps"],
                      "seconds": round(seconds, 3), "layout": layout, "framesCompared": n}, indent=2))


def shift_inputs(args):
    """After prepending one -i, bump [k:v] stream refs inside -filter_complex by one."""
    i = args.index("-filter_complex") + 1
    args[i] = re.sub(r"\[(\d+):v\]", lambda mo: f"[{int(mo.group(1)) + 1}:v]", args[i])
    return args


# ---------------------------------------------------------------- remake folders

REQUIRED = {
    "schema": str, "id": str, "slug": str, "status": str, "title": dict, "hook": dict,
    "source": dict, "conversion": dict, "engines": list, "outputs": dict, "license": dict,
}
STATUS = {"planned", "in-production", "in-review", "released"}
RIGHTS = {"third-party", "cc-by", "cc-by-sa", "cc0", "public-domain", "own"}
CONVERSIONS = {"faithful", "leave-frame", "2d-to-3d", "3d-to-2d", "film-to-game", "game-to-film", "combo", "style"}


def load_remake(folder):
    path = Path(folder) / "remake.json"
    if not path.exists():
        raise Fail(f"{path} missing")
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as exc:
        raise Fail(f"{path}: {exc}")


def check_remake(folder):
    folder = Path(folder)
    data = load_remake(folder)
    errs = []
    for key, kind in REQUIRED.items():
        if key not in data:
            errs.append(f"missing {key}")
        elif not isinstance(data[key], kind):
            errs.append(f"{key} should be {kind.__name__}")
    if errs:
        return data, errs
    if data["schema"] != SCHEMA:
        errs.append(f"schema should be {SCHEMA}")
    if not re.fullmatch(r"\d{3}", data["id"]):
        errs.append("id should be three digits")
    if folder.name != f"{data['id']}-{data['slug']}" and folder.name != "_template":
        errs.append(f"folder should be named {data['id']}-{data['slug']}")
    if data["status"] not in STATUS:
        errs.append(f"status should be one of {sorted(STATUS)}")
    for key in ("title", "hook"):
        for lang in ("en", "zh"):
            if not str(data[key].get(lang, "")).strip():
                errs.append(f"{key}.{lang} is empty")
    src = data["source"]
    if src.get("rights") not in RIGHTS:
        errs.append(f"source.rights should be one of {sorted(RIGHTS)}")
    if src.get("rights") == "third-party" and src.get("referenceInRepo"):
        errs.append("third-party reference footage must not be in the repo")
    if data["conversion"].get("kind") not in CONVERSIONS:
        errs.append(f"conversion.kind should be one of {sorted(CONVERSIONS)}")
    for key, value in data["outputs"].items():
        if isinstance(value, str) and value and not value.startswith(("http://", "https://")):
            if data["status"] == "released" and not (folder / value).exists():
                errs.append(f"outputs.{key} points to missing {value}")
    hashes = {h for h in [src.get("sha256"), src.get("referenceSha256")] if h}
    for f in folder.rglob("*"):
        if not f.is_file():
            continue
        size = f.stat().st_size
        rel = f.relative_to(folder)
        if size > MAX_FILE_BYTES:
            errs.append(f"{rel} is {size >> 20} MB; put large media in a release asset")
        if f.suffix.lower() in VIDEO_EXT and src.get("rights") == "third-party":
            if f.name.startswith(("reference", "original", "source")):
                errs.append(f"{rel} looks like reference footage; keep it local")
            elif hashes and size < 2 * MAX_FILE_BYTES and sha256(f) in hashes:
                errs.append(f"{rel} is the reference footage; keep it local")
    return data, errs


def cmd_validate(a):
    folders = [Path(p) for p in a.folders] or sorted(p for p in (ROOT / "remakes").iterdir() if p.is_dir())
    bad = 0
    for folder in folders:
        _, errs = check_remake(folder)
        status = "ok" if not errs else f"{len(errs)} problem(s)"
        print(f"{folder.name}: {status}")
        for e in errs:
            print(f"  - {e}")
        bad += bool(errs)
    if bad:
        raise Fail(f"{bad} folder(s) failed")


def cmd_new(a):
    if not re.fullmatch(r"\d{3}", a.id) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug):
        raise Fail("id is three digits; slug is lowercase-kebab")
    dest = ROOT / "remakes" / f"{a.id}-{a.slug}"
    if dest.exists():
        raise Fail(f"{dest} exists")
    shutil.copytree(ROOT / "remakes" / "_template", dest)
    data = json.loads((dest / "remake.json").read_text())
    data.update(id=a.id, slug=a.slug)
    (dest / "remake.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(dest)


LANG = {
    "en": {"head": "| # | Remake | From | Conversion | Status |", "status": {
        "planned": "Planned", "in-production": "In production", "in-review": "In review", "released": "Released"},
        "empty": "_The first remakes are in production._"},
    "zh": {"head": "| # | 重制 | 原作 | 转换 | 状态 |", "status": {
        "planned": "计划中", "in-production": "制作中", "in-review": "审核中", "released": "已发布"},
        "empty": "_第一批重制正在制作。_"},
}
CONV = {
    "en": {"faithful": "Shot for shot", "leave-frame": "Leave the frame", "2d-to-3d": "2D → 3D", "3d-to-2d": "3D → 2D", "film-to-game": "Film → playable",
           "game-to-film": "Game → film", "combo": "Crossover", "style": "New style"},
    "zh": {"faithful": "逐帧复刻", "leave-frame": "离开原机位", "2d-to-3d": "2D → 3D", "3d-to-2d": "3D → 2D", "film-to-game": "电影 → 可玩",
           "game-to-film": "游戏 → 电影", "combo": "跨作品衔接", "style": "换风格"},
}


def cmd_gallery(a):
    items = []
    for folder in sorted((ROOT / "remakes").iterdir()):
        if folder.is_dir() and not folder.name.startswith("_") and (folder / "remake.json").exists():
            data = load_remake(folder)
            if data.get("status") != "planned" or a.include_planned:
                items.append((folder.name, data))
    for lang, readme in (("en", "README.md"), ("zh", "README.zh-CN.md")):
        path = ROOT / readme
        if not path.exists():
            continue
        L = LANG[lang]
        rows = [L["head"], "| --- | --- | --- | --- | --- |"]
        for name, d in items:
            title = d["title"].get(lang) or d["title"]["en"]
            link = f"[{title}](remakes/{name})"
            if d.get("outputs", {}).get("compare"):
                link += f" · [▶]({d['outputs']['compare']})" if str(d["outputs"]["compare"]).startswith("http") else ""
            work = d["source"].get("work", "")
            conv = " + ".join(CONV[lang].get(k, k) for k in [d["conversion"]["kind"]] + d["conversion"].get("also", []))
            rows.append(f"| {d['id']} | {link} | {work} | {conv} | {L['status'].get(d['status'], d['status'])} |")
        block = "\n".join(rows) if items else L["empty"]
        body = path.read_text()
        new = re.sub(r"(<!-- gallery:start -->\n).*?(\n<!-- gallery:end -->)",
                     lambda mo: mo.group(1) + block + mo.group(2), body, flags=re.S)
        if new == body and "<!-- gallery:start -->" not in body:
            raise Fail(f"{readme} has no gallery markers")
        path.write_text(new)
        print(f"{readme}: {len(items)} remake(s)")


SITE_CSS = """
:root{color-scheme:dark;--bg:#0a0a0b;--card:#141416;--line:#26262a;--dim:#9a9aa2;--hi:#f5f5f7}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--hi);
font:16px/1.5 -apple-system,BlinkMacSystemFont,"SF Pro Text","PingFang SC","Helvetica Neue",Arial,sans-serif}
a{color:inherit}header{max-width:1200px;margin:0 auto;padding:72px 24px 40px}
h1{font-size:clamp(40px,7vw,88px);line-height:1;margin:0;letter-spacing:-.03em;font-weight:800;font-style:italic;
background:linear-gradient(90deg,#fff,#b9c2ff 55%,#ffb4e1);-webkit-background-clip:text;background-clip:text;color:transparent}
header p{font-size:clamp(18px,2.2vw,24px);color:var(--dim);max-width:760px;margin:20px 0 28px}
.btns{display:flex;flex-wrap:wrap;gap:12px}.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;
border-radius:999px;border:1px solid var(--line);text-decoration:none;font-weight:600;font-size:15px}
.btn.main{background:var(--hi);color:#000;border-color:var(--hi)}.lang{float:right;color:var(--dim);font-size:14px;margin-top:-48px}
main{max-width:1200px;margin:0 auto;padding:0 24px 80px;display:grid;gap:20px;grid-template-columns:repeat(auto-fill,minmax(300px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden;display:flex;flex-direction:column}
.card video,.card img{width:100%;aspect-ratio:4/5;object-fit:contain;display:block;background:#000}
.meta{padding:16px 18px 18px;display:flex;flex-direction:column;gap:6px;flex:1}
.n{color:var(--dim);font-size:13px;letter-spacing:.04em}.t{font-weight:700;font-size:18px;line-height:1.3}
.h{color:var(--dim);font-size:15px}.links{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:10px}
.links a{font-size:13px;padding:6px 12px;border-radius:999px;border:1px solid var(--line);text-decoration:none}
.tag{display:inline-block;font-size:12px;padding:2px 8px;border-radius:999px;background:#23232a;color:#cfd3ff;margin-right:6px}
footer{max-width:1200px;margin:0 auto;padding:0 24px 60px;color:var(--dim);font-size:13px}
"""

SITE_TEXT = {
    "en": {"tag": "Any shot, remade in 3D. Then re-film it, play it, or reuse it.",
           "star": "Star on GitHub", "run": "Remake yours on Flowith", "suggest": "Suggest the next shot",
           "play": "Play", "watch": "Watch", "scene": "Scene file", "remix": "Remix on Flowith", "source": "Folder",
           "rights": "Code MIT · our renders CC BY 4.0 unless a remake says otherwise · films, games and artworks belong to their owners and are not included. "
                     "Rights holder? Open an issue with the takedown label or write to support@flowith.cc."},
    "zh": {"tag": "任何镜头，用 3D 重制一遍。然后换机位重拍、玩起来、拿去复用。",
           "star": "GitHub 点星", "run": "在 Flowith 上重制你的", "suggest": "提名下一个镜头",
           "play": "玩", "watch": "看", "scene": "场景文件", "remix": "在 Flowith 做同款", "source": "文件夹",
           "rights": "代码 MIT · 我们的渲染 CC BY 4.0（作品另注的除外）· 电影、游戏和画作归原权利人，仓库里不含原片。"
                     "权利人如需修改或下架，请开带 takedown 标签的 issue，或写信 support@flowith.cc。"},
}
REPO_URL = "https://github.com/flowith-ai/remake-everything"


def _site_media(src, folder, out, name):
    """Copy a local output (path inside the remake folder) or fetch a URL into the site; return its site path."""
    if not src:
        return ""
    dest = out / "media" / name
    dest.parent.mkdir(parents=True, exist_ok=True)
    if str(src).startswith(("http://", "https://")):
        if not src.split("?")[0].lower().endswith((".mp4", ".webm", ".webp", ".gif", ".jpg", ".jpeg", ".png")):
            return ""
        import urllib.request
        dest = dest.with_suffix(Path(src.split("?")[0]).suffix.lower())
        if not dest.exists():
            req = urllib.request.Request(src, headers={"User-Agent": "remake-everything-site"})
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f)
    else:
        p = (folder / src).resolve()
        if not p.is_file() or folder.resolve() not in p.parents:
            raise Fail(f"{folder.name}: {src} is not a file in the folder")
        dest = dest.with_suffix(p.suffix.lower())
        shutil.copyfile(p, dest)
    return dest.relative_to(out).as_posix()


def _lic_note(d):
    """' · CC BY-SA 4.0' when a remake's renders are not under the default CC BY 4.0."""
    lic = (d.get("license") or {}).get("renders", "")
    if not lic or lic == "CC-BY-4.0":
        return ""
    if lic.startswith("CC-") and "-" in lic[3:]:
        body, ver = lic[3:].rsplit("-", 1)
        lic = f"CC {body} {ver}"
    return f" · {lic}"


def cmd_site(a):
    import html
    out = Path(a.out).resolve()
    if out == ROOT or ROOT not in out.parents and not a.force:
        raise Fail("--out must be a new folder inside the repository (or pass --force)")
    if out.exists():
        if any(out.iterdir()) and not (out / ".nojekyll").exists():
            raise Fail(f"{out} is not empty and is not a site this command built")
        shutil.rmtree(out)
    out.mkdir(parents=True)
    cards = {"en": [], "zh": []}
    count = 0
    for folder in sorted((ROOT / "remakes").iterdir()):
        if not folder.is_dir() or folder.name.startswith("_") or not (folder / "remake.json").exists():
            continue
        d = load_remake(folder)
        if d.get("status") not in ("released",) and not a.include_review:
            continue
        o, links = d.get("outputs", {}), d.get("links", {})
        preview = _site_media(o.get("preview") or o.get("compare"), folder, out, f"{folder.name}-preview")
        poster = _site_media(o.get("poster"), folder, out, f"{folder.name}-poster")
        play = ""
        if (folder / "play" / "index.html").exists():
            shutil.copytree(folder / "play", out / folder.name / "play")
            play = f"{folder.name}/play/"
        elif str(o.get("play", "")).startswith("http"):
            play = o["play"]
        count += 1
        for lang in ("en", "zh"):
            T = SITE_TEXT[lang]
            e = lambda s: html.escape(str(s))
            title = d["title"].get(lang) or d["title"]["en"]
            hook = d.get("hook", {}).get(lang) or d.get("hook", {}).get("en", "")
            conv = [CONV[lang].get(k, k) for k in [d["conversion"]["kind"]] + d["conversion"].get("also", [])]
            if preview.endswith((".mp4", ".webm")):
                media = (f'<video src="{e(preview)}" muted loop playsinline autoplay preload="metadata"'
                         + (f' poster="{e(poster)}"' if poster else "") + "></video>")
            elif preview:
                media = f'<img src="{e(preview)}" alt="{e(title)}" loading="lazy">'
            else:
                media = f'<img src="{e(poster)}" alt="{e(title)}" loading="lazy">' if poster else ""
            btns = []
            if play:
                btns.append(f'<a href="{e(play)}">{T["play"]}</a>')
            if str(o.get("remake", "")).startswith("http"):
                btns.append(f'<a href="{e(o["remake"])}">{T["watch"]}</a>')
            if str(o.get("scene", "")).startswith("http"):
                btns.append(f'<a href="{e(o["scene"])}">{T["scene"]}</a>')
            if links.get("flowith"):
                btns.append(f'<a href="{e(links["flowith"])}">{T["remix"]}</a>')
            btns.append(f'<a href="{REPO_URL}/tree/main/remakes/{e(folder.name)}">{T["source"]}</a>')
            cards[lang].append(
                f'<article class="card">{media}<div class="meta"><div class="n">#{e(d["id"])} · {e(d["source"].get("work", ""))}{e(_lic_note(d))}</div>'
                f'<div class="t">{e(title)}</div><div>{"".join(f"<span class=tag>{e(c)}</span>" for c in conv)}</div>'
                f'<div class="h">{e(hook)}</div><div class="links">{"".join(btns)}</div></div></article>')
    utm = "utm_source=github&utm_medium=pages&utm_campaign=remake-everything"
    for lang, fname in (("en", "index.html"), ("zh", "zh.html")):
        T = SITE_TEXT[lang]
        other = ("zh.html", "中文") if lang == "en" else ("index.html", "English")
        page = (f'<!doctype html><html lang="{"zh-CN" if lang == "zh" else "en"}"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>Remake Everything</title>'
                f'<meta name="description" content="{html.escape(T["tag"])}">'
                f'<meta property="og:title" content="Remake Everything"><meta property="og:description" content="{html.escape(T["tag"])}">'
                + (f'<meta property="og:image" content="{html.escape(a.og_image)}">' if a.og_image else "")
                + f'<style>{SITE_CSS}</style></head><body><header><h1>Remake Everything</h1>'
                f'<a class="lang" href="{other[0]}">{other[1]}</a><p>{T["tag"]}</p><div class="btns">'
                f'<a class="btn main" href="{REPO_URL}">★ {T["star"]}</a>'
                f'<a class="btn" href="https://flowith.io/?{utm}">{T["run"]}</a>'
                f'<a class="btn" href="{REPO_URL}/issues/new?template=remake-request.yml">{T["suggest"]}</a></div></header>'
                f'<main>{"".join(cards[lang])}</main><footer>{T["rights"]}</footer></body></html>\n')
        (out / fname).write_text(page)
    (out / ".nojekyll").write_text("")
    print(f"{out}: {count} remake(s)")


# ---------------------------------------------------------------- main

def main(argv=None):
    p = argparse.ArgumentParser(prog="remake", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("probe", help="frame-accurate facts about a video")
    s.add_argument("video")
    s.set_defaults(func=cmd_probe)

    s = sub.add_parser("ingest", help="trim and hash a local reference clip; write a contact sheet")
    s.add_argument("clip")
    s.add_argument("--out", required=True)
    s.add_argument("--start", type=float)
    s.add_argument("--end", type=float)
    s.add_argument("--fps", help="force a frame rate, e.g. 24000/1001 (default: keep the source)")
    s.add_argument("--every", type=int, help="sheet and still interval in frames (default: half a second)")
    s.add_argument("--cols", type=int, default=6)
    s.set_defaults(func=cmd_ingest)

    s = sub.add_parser("sheet", help="numbered contact sheet")
    s.add_argument("video")
    s.add_argument("--every", type=int, default=12)
    s.add_argument("--cols", type=int, default=6)
    s.add_argument("--width", type=int, default=360)
    s.add_argument("--out")
    s.set_defaults(func=cmd_sheet)

    s = sub.add_parser("diff", help="per-frame SSIM and an edge overlay against the reference")
    s.add_argument("ref")
    s.add_argument("remake")
    s.add_argument("--out", required=True)
    s.add_argument("--width", type=int, default=640)
    s.add_argument("--worst", type=int, default=10)
    s.add_argument("--trim", action="store_true", help="compare the common frames when counts differ")
    s.set_defaults(func=cmd_diff)

    s = sub.add_parser("compare", help="frame-locked comparison film")
    s.add_argument("--ref", required=True)
    s.add_argument("--remake", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--aspect", default="4:5", help="4:5 (default), 9:16, 1:1 or 16:9")
    s.add_argument("--layout", choices=["stack", "side", "wipe"])
    s.add_argument("--top-label", default="ORIGINAL")
    s.add_argument("--bottom-label", default="REMAKE · 3D")
    s.add_argument("--pass", dest="passes", action="append",
                   help="breakdown pass revealed over the remake: file@start@seconds (repeatable)")
    s.add_argument("--wipe-at", type=float, default=1.0)
    s.add_argument("--wipe-seconds", type=float, default=2.0)
    s.add_argument("--end-card", help="lines separated by | (default: a short Remake Everything credit)")
    s.add_argument("--no-end-card", action="store_true", help="leave the closing credit card off")
    s.add_argument("--end-seconds", type=float, default=2.0)
    s.add_argument("--audio", default="none", help="none (default), ref, or a path to your own track")
    s.add_argument("--crf", type=int, default=16)
    s.add_argument("--trim", action="store_true")
    s.set_defaults(func=cmd_compare)

    s = sub.add_parser("new", help="start a remake folder from the template")
    s.add_argument("id")
    s.add_argument("slug")
    s.set_defaults(func=cmd_new)

    s = sub.add_parser("validate", help="check remake folders before committing")
    s.add_argument("folders", nargs="*")
    s.set_defaults(func=cmd_validate)

    s = sub.add_parser("gallery", help="rebuild the README galleries from remakes/*/remake.json")
    s.add_argument("--include-planned", action="store_true")
    s.set_defaults(func=cmd_gallery)

    s = sub.add_parser("site", help="build the static gallery site (GitHub Pages) from remakes/*/remake.json")
    s.add_argument("--out", default="site")
    s.add_argument("--include-review", action="store_true", help="also show remakes that are not released yet")
    s.add_argument("--og-image", default="", help="absolute URL of the link-preview image")
    s.add_argument("--force", action="store_true", help="allow --out outside the repository")
    s.set_defaults(func=cmd_site)

    a = p.parse_args(argv)
    try:
        a.func(a)
    except Fail as exc:
        print(f"remake: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

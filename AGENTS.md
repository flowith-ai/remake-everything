# For agents

To remake a shot, read and follow [skills/remake-everything/SKILL.md](skills/remake-everything/SKILL.md).

- Tools: `python3 tools/remake.py --help` (Python 3.9+, FFmpeg on PATH or set `FFMPEG` and `FFPROBE`).
- Output format: [spec/remake-pack.md](spec/remake-pack.md).
- Proven approaches: [skills/remake-everything/references/paths.md](skills/remake-everything/references/paths.md).
- Never commit reference footage. Work in `work/`, which git ignores.
- Before you finish, run `python3 tools/remake.py validate` and `python3 tools/remake.py gallery`.

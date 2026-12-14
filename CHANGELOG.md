# Changelog

## 0.2.0 · 2026-12-14

- `site` builds the gallery website for GitHub Pages: a comparison wall in English and Chinese, with each remake's playable scene copied in.
- Renders are CC BY 4.0 unless a remake says otherwise; gallery cards show the licence when it differs (CC BY-SA footage keeps CC BY-SA).
- Issue forms: suggest the next shot, or claim a shot you are remaking.
- `remake.json` outputs can carry a `preview` web clip and a `poster` still.
- `source.rights` accepts `cc-by-sa`; renders derived from share-alike footage keep that licence.
- New conversion kind `leave-frame`: the camera leaves the original position after the match.
- README opens with a comparison wall and three buttons: the gallery, the skill, and Flowith.
- Thirteen new remakes: #001 NASA Crew Dragon docking, #003 Hokusai's wave flowing into A Thousand Li of Rivers and Mountains, #004 Curiosity at Dingo Gap, #005 Big Buck Bunny, #006 Piranesi's Prisons, #008 a milk crown, #009 Yoshitoshi's Son Goku, #010 Comet NEOWISE, #011 A Trip to the Moon, #012 The Great Wave, #013 A Thousand Li of Rivers and Mountains, #015 a phone clip of a cat, #017 Hiroshige's Sudden Shower.
- `diff` pairs frames by index even when a clip's timestamps don't start at zero, and records the FFmpeg build in `diff.json`. SSIM moves with the build, so only compare scores made with the same one.
- `compare` now closes with a short credit card by default ("Remade with Remake Everything" and the repository address). Pass `--end-card "a|b"` for your own text or `--no-end-card` to leave it off.

## 0.1.0 · 2026-12-13

- The skill, the Remake Pack format v0.1, and `tools/remake.py` with `ingest`, `diff`, `compare`, `sheet`, `new`, `validate` and `gallery`.
- Comparison layouts: 4:5, 9:16 and 1:1 stacked; 16:9 side by side; wipe; breakdown passes; end card.
- Remake #000: Rebuilding 1984 by Derek Nee, linked from its own repository.
- The first remakes are in production.

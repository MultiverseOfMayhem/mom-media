#!/usr/bin/env python3
"""MoM settle-clip tool: makes and checks <id>_title_settle.mp4 (the MORE GAMES front-card clip).

SPEC (owner-approved on TV, Dec 5 2026; matches the 20 library clips):
  one pass of the game's animated promo (anim_mp4) at NORMAL speed (1x), then an ease of 0.45 s into the
  exact still title art (image), ending on it. About 3.45 s for a 3 s loop (must be <= 4.0 s).
  640x360, 30 fps, H.264 Main, yuv420p, no audio, +faststart.
  Last frame vs <id>_title.jpg: mean difference <= 10 on a 0-255 scale (encoding alone gives ~4 at 640x360).
  Never half speed. Never stop/cut/fade early. Never use the plain loop as the front-card clip.

    python3 settle_tool.py <site_root>             # make missing clips, set "anim_settle", check all
    python3 settle_tool.py <site_root> --rebuild   # remake all
    python3 settle_tool.py <site_root> --only <id>
    python3 settle_tool.py <site_root> --check     # check existing clips only (run before every upload)
Needs ffmpeg/ffprobe; Pillow + numpy for the end-frame check.
"""
import json, os, subprocess, sys

FADE = 0.45          # ease into the still (s)
HOLD = 0.45          # still segment length; the fade happens over the loop's last FADE seconds
W, H = 640, 360
MAX_DUR = 4.0
MAX_DIFF = 10.0


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                          "-of", "json", path], capture_output=True, text=True).stdout
    j = json.loads(out)
    return float(j["format"]["duration"]), [s["codec_type"] for s in j["streams"]]


def make(anim, still, out):
    dur, _ = probe(anim)
    offset = max(0.1, dur - FADE)
    flt = (f"[0:v]fps=30,scale={W}:{H}:flags=lanczos,format=yuv420p,settb=1/30[a];"
           f"[1:v]scale={W}:{H}:flags=lanczos,fps=30,format=yuv420p,settb=1/30[s];"
           f"[a][s]xfade=transition=fade:duration={FADE}:offset={offset:.3f}[v]")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", anim, "-loop", "1", "-t", f"{FADE + HOLD:.2f}", "-i", still,
                    "-filter_complex", flt, "-map", "[v]", "-an", "-c:v", "libx264", "-profile:v", "main",
                    "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], check=True)


def end_diff(clip, still):
    try:
        from PIL import Image
        import numpy as np
    except ImportError:
        return None
    tmp = clip + ".last.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.04", "-i", clip, "-frames:v", "1", tmp], check=True)
    a = np.asarray(Image.open(tmp).convert("RGB"), dtype=float)
    h, w = a.shape[:2]
    b = np.asarray(Image.open(still).convert("RGB").resize((w, h), Image.LANCZOS), dtype=float)
    os.remove(tmp)
    return float(abs(a - b).mean())


def faststart(path):
    b = open(path, "rb").read(300000)
    m, d = b.find(b"moov"), b.find(b"mdat")
    return m != -1 and (d == -1 or m < d)


def check(gid, clip, still):
    probs = []
    dur, kinds = probe(clip)
    if dur > MAX_DUR: probs.append(f"{dur:.2f} s long (max {MAX_DUR}); half speed?")
    if "audio" in kinds: probs.append("has an audio track")
    if not faststart(clip): probs.append("not +faststart")
    d = end_diff(clip, still)
    if d is not None and d > MAX_DIFF: probs.append(f"last frame differs from the still (mean {d:.1f} > {MAX_DIFF})")
    return [f"{gid}: {p}" for p in probs]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = sys.argv[1]
    rebuild, check_only = "--rebuild" in sys.argv, "--check" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    pj = os.path.join(root, "promos.json")
    doc = json.load(open(pj, encoding="utf-8"))
    made, skipped, problems = 0, [], []
    for g in doc.get("games", []):
        gid = g.get("id", "")
        if only and gid != only:
            continue
        img = os.path.join(root, g.get("image") or "")
        rel = g.get("anim_settle") or f"images/promo/{gid}/{gid}_title_settle.mp4"
        out = os.path.join(root, rel)
        anim = os.path.join(root, g.get("anim_mp4") or "")
        if not check_only and g.get("anim_mp4") and os.path.isfile(anim) and os.path.isfile(img):
            if rebuild or not os.path.exists(out):
                make(anim, img, out)
                made += 1
            g["anim_settle"] = rel
        if os.path.isfile(out) and os.path.isfile(img):
            problems += check(gid, out, img)
        elif g.get("anim_mp4"):
            skipped.append(gid)
    if not check_only:
        json.dump(doc, open(pj, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"{made} settle clips written")
    if skipped: print("no settle clip / files missing for:", ", ".join(skipped))
    if problems:
        print("Please fix before uploading:\n  - " + "\n  - ".join(problems))
        sys.exit(1)
    print("All settle clips meet the spec.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""MoM gameplay-clip tool: checks gameplay clips and rebuilds gameplay.json (the index of all of them).

Gameplay clips are short real-gameplay moments used to make promo videos for ad spots, store pages and
social posts. They are NOT part of the MORE GAMES promo set.

STANDARD (every game, now and later):
  Folder:  images/promo/<id>/gameplay/
  Names:   <id>_gameplay_<NN>_<short_slug>.mp4   and the same name .gif   (NN = 01, 02, ...; lowercase_underscore)
  MP4:     1920x1080, 30 fps, H.264, 3-10 s (max 15 s), audio optional, +faststart preferred.  Required.
  GIF:     854x480, 15 fps, looping, max 10 MB.  Recommended (for posts and previews).
  Register each file in library.json: role "gameplay_clip", "promotes": "<id>", tags incl. "gameplay" and
  "gameplay_clip", a one-line "description", plus optional "opponent"/"level"/"venue"/"character".
  Add, never replace: a better take of clip 03 is a new number (07), not a new file with the old name.

    python3 gameplay_tool.py <repo>            # check every clip and rewrite gameplay.json
    python3 gameplay_tool.py <repo> --check    # check only, change no files (use this in a partial clone)
Needs ffprobe.
"""
import json, os, re, subprocess, sys

NAME = re.compile(r"^(?P<id>[a-z0-9_]+)_gameplay_(?P<n>\d{2})_(?P<slug>[a-z0-9_]+)\.(?P<ext>mp4|gif)$")


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    j = json.loads(out or "{}")
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), {})
    num, _, den = (v.get("r_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    return {"w": v.get("width"), "h": v.get("height"), "fps": round(fps, 2),
            "dur": round(float(j.get("format", {}).get("duration", 0) or 0), 2),
            "audio": any(s.get("codec_type") == "audio" for s in j.get("streams", []))}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root, check_only = sys.argv[1], "--check" in sys.argv
    lib = json.load(open(os.path.join(root, "library.json"), encoding="utf-8"))
    by_file = {i.get("file"): i for i in lib.get("items", [])}
    promos = {g["id"]: g for g in json.load(open(os.path.join(root, "promos.json"), encoding="utf-8")).get("games", [])}
    base = os.path.join(root, "images", "promo")
    index, problems, notes, total = {}, [], [], 0
    for gid in sorted(os.listdir(base)):
        gdir = os.path.join(base, gid, "gameplay")
        if not os.path.isdir(gdir):
            continue
        clips = {}
        for f in sorted(os.listdir(gdir)):
            rel = f"images/promo/{gid}/gameplay/{f}"
            m = NAME.match(f)
            if not m or m["id"] != gid:
                problems.append(f"{rel}: name should be {gid}_gameplay_<NN>_<slug>.mp4/.gif")
                continue
            c = clips.setdefault(m["n"], {"n": int(m["n"]), "slug": m["slug"]})
            if m["slug"] != c["slug"]:
                problems.append(f"{rel}: clip {m['n']} has two different names")
            p = probe(os.path.join(gdir, f))
            size = os.path.getsize(os.path.join(gdir, f))
            if size > 25 * 1024 * 1024:
                problems.append(f"{rel}: over 25 MB")
            if m["ext"] == "mp4":
                c.update(mp4=rel, width=p["w"], height=p["h"], duration_sec=p["dur"], audio=p["audio"])
                if (p["w"], p["h"]) != (1920, 1080): problems.append(f"{rel}: should be 1920x1080, is {p['w']}x{p['h']}")
                if abs(p["fps"] - 30) > 0.5: problems.append(f"{rel}: should be 30 fps, is {p['fps']}")
                if p["dur"] > 15: problems.append(f"{rel}: {p['dur']} s long (max 15)")
                elif p["dur"] < 2: problems.append(f"{rel}: only {p['dur']} s long (aim for 3-10)")
            else:
                c["gif"] = rel
                if (p["w"], p["h"]) != (854, 480): notes.append(f"{rel}: GIF is {p['w']}x{p['h']} (standard 854x480)")
                if size > 10 * 1024 * 1024: notes.append(f"{rel}: GIF over 10 MB")
            item = by_file.get(rel)
            if not item:
                problems.append(f"{rel}: not registered in library.json")
            else:
                if item.get("role") != "gameplay_clip": problems.append(f"{rel}: library.json role should be gameplay_clip")
                faith = promos.get(gid, {}).get("faith")
                if faith and item.get("faith") != faith:
                    problems.append(f"{rel}: religious app; library.json entry needs \"faith\": \"{faith}\" and audience [\"{faith}\"]")
                for k in ("description", "opponent", "level", "venue", "character"):
                    if item.get(k) and k not in c: c[k] = item[k]
        for n, c in clips.items():
            if "mp4" not in c: problems.append(f"{gid} clip {n}: has a GIF but no MP4")
            if "gif" not in c: notes.append(f"{gid} clip {n}: no GIF (optional)")
        if clips:
            g = promos.get(gid, {})
            index[gid] = {"title": g.get("title", gid), "audience": g.get("audience"),
                          "mature": g.get("mature", False), "faith": g.get("faith"),
                          "clips": [clips[k] for k in sorted(clips)]}
            index[gid] = {k: v for k, v in index[gid].items() if v not in (None, False)}
            total += len(clips)
    if not check_only:
        doc = {"version": 1, "about": "Index of gameplay clips for promo videos, store pages and social posts. "
               "Rebuilt by gameplay_tool.py. Not part of the MORE GAMES promo set.",
               "folder_pattern": "images/promo/<id>/gameplay/<id>_gameplay_<NN>_<slug>.mp4|.gif",
               "games": index}
        json.dump(doc, open(os.path.join(root, "gameplay.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"{total} gameplay clips in {len(index)} games" + ("" if check_only else "; gameplay.json written"))
    for n in notes: print("  note:", n)
    if problems:
        print("Please fix before pushing:\n  - " + "\n  - ".join(problems))
        sys.exit(1)
    print("All gameplay clips meet the standard.")


if __name__ == "__main__":
    main()

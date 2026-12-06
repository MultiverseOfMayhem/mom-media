#!/usr/bin/env python3
"""MoM promo tool - keeps promos.json and its QR codes in order.

Run it after every edit to promos.json, then upload promos.json and any new QR images.

    python3 promo_tool.py <site_root>             # check + make missing QR codes
    python3 promo_tool.py <site_root> --rebuild   # remake every QR code
    python3 promo_tool.py <site_root> --no-image-check   # skip checking art files exist locally
    python3 promo_tool.py <site_root> --check --no-image-check   # READ-ONLY: changes no files.
        Use this in a partial (sparse) clone, where other games' files aren't downloaded.

<site_root> is the local copy of the media site (the folder that holds promos.json,
library.json and images/). For each game with a store_url it:
  * writes images/promo/<id>/<id>_qr.png if missing (or if --rebuild)
  * sets "qr" to that path
  * reads the code back to confirm it opens store_url (when OpenCV is installed)
and it reports problems: duplicate ids, missing titles/images, bad audiences, store links
that are not channelstore.roku.com, and channel ids that are not numbers.

Needs one of:  pip install qrcode[pil]   or   pip install opencv-python
"""
import json, os, re, sys

AUDIENCES = {"toddler", "kids", "big_kids", "general"}
FIELDS = {  # field: default
    "id": "", "title": "", "roku_channel_id": "", "store_url": "", "status": "", "image": "", "thumb": "",
    "qr": "", "audience": ["general"], "mature": False, "tags": [], "tagline": "",
    "priority": 0, "active": True, "hide_in": [], "only_in": [],
}


def make_qr(url, path):
    """1-px-per-module QR at error level M, scaled 10x, quiet zone included."""
    try:
        import qrcode
        q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=4)
        q.add_data(url)
        q.make(fit=True)
        img = q.make_image(fill_color="black", back_color="white").convert("1")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path, optimize=True)
    except ImportError:
        import cv2
        p = cv2.QRCodeEncoder.Params()
        p.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_M
        small = cv2.QRCodeEncoder.create(p).encode(url)
        big = cv2.resize(small, None, fx=10, fy=10, interpolation=cv2.INTER_NEAREST)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        cv2.imwrite(path, big, [cv2.IMWRITE_PNG_COMPRESSION, 9])


def verify_qr(url, path):
    try:
        import cv2
    except ImportError:
        return None  # cannot check without OpenCV
    img = cv2.imread(path, 0)
    if img is None:
        return False
    det = cv2.QRCodeDetector()
    ok_full = det.detectAndDecode(img)[0] == url
    ok_tv = det.detectAndDecode(cv2.resize(img, (265, 265), interpolation=cv2.INTER_LINEAR))[0] == url
    return ok_full and ok_tv


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = sys.argv[1]
    rebuild = "--rebuild" in sys.argv
    check_images = "--no-image-check" not in sys.argv
    check_only = "--check" in sys.argv
    path = os.path.join(root, "promos.json")
    doc = json.load(open(path, encoding="utf-8"))
    games = doc.get("games", [])
    problems, made, seen = [], 0, set()

    for g in games:
        for k, v in FIELDS.items():
            g.setdefault(k, v if not isinstance(v, list) else list(v))
        gid = g["id"]
        tag = gid or "(no id)"
        if not re.fullmatch(r"[a-z0-9_]+", gid or ""):
            problems.append(f"{tag}: id must be lower case letters, numbers and _")
        if gid in seen:
            problems.append(f"{tag}: duplicate id")
        seen.add(gid)
        if not g["title"]:
            problems.append(f"{tag}: no title")
        if not g["image"]:
            problems.append(f"{tag}: no image")
        elif check_images and not g["image"].startswith("http") and not os.path.exists(os.path.join(root, g["image"])):
            problems.append(f"{tag}: image file not found: {g['image']}")
        aud = g["audience"] if isinstance(g["audience"], list) else [g["audience"]]
        bad = [a for a in aud if a not in AUDIENCES]
        if bad or not aud:
            problems.append(f"{tag}: audience must be from {sorted(AUDIENCES)}, got {aud}")
        url = g["store_url"]
        if not g["status"]:
            g["status"] = "live" if url else "coming_soon"
        if g["status"] not in ("live", "coming_soon"):
            problems.append(f"{tag}: status must be live or coming_soon")
        if g["status"] == "live" and not url:
            problems.append(f"{tag}: status is live but there is no store_url (use coming_soon until published)")
        if g["status"] == "coming_soon":
            url = ""   # no code until it is published; keep any store_url ready for launch day
        if url:
            if not url.startswith("https://channelstore.roku.com/details/"):
                problems.append(f"{tag}: store_url is not a channelstore.roku.com/details link")
            if g["roku_channel_id"] and not str(g["roku_channel_id"]).isdigit():
                problems.append(f"{tag}: roku_channel_id should be digits only")
            if not g["roku_channel_id"]:
                problems.append(f"{tag}: has a store_url but no roku_channel_id (optional, but please add it)")
            g["qr"] = f"images/promo/{gid}/{gid}_qr.png"
            qpath = os.path.join(root, g["qr"])
            if not check_only and (rebuild or not os.path.exists(qpath)):
                make_qr(url, qpath)
                made += 1
            ok = verify_qr(url, qpath) if os.path.exists(qpath) else None
            if ok is False:
                problems.append(f"{tag}: QR code does not read back as its store_url (run with --rebuild)")
        else:
            g["qr"] = ""

    if not check_only:
        json.dump(doc, open(path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    linked = sum(1 for g in games if g["store_url"])
    print(f"{len(games)} games, {linked} with store links, {made} QR codes written")
    if problems:
        print("\nPlease fix:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    print("All good. Upload promos.json and any new images/promo/*/*_qr.png files.")


if __name__ == "__main__":
    main()

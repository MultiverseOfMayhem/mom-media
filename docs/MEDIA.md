# MEDIA.md: the Multiverse of Mayhem media library
*(The media half of the magic bean. Any app or game thread should read this.)*

## Where it is
- **Base address:** `https://media.multiverseofmayhem.studio/`
  (fallback while activating: `https://mom-media-library.pages.dev/`)
- Browse everything (search, filters, play buttons): open the base address in a browser.
- Full URL of any file = base + its path, e.g. `https://media.multiverseofmayhem.studio/music/chill.mp3`
- Public, HTTPS, CORS open, JSON never cached, real 404s.
- **Old address `mom-media.pages.dev` is frozen. Don't use it in new code.**
- Dicebound's dice art lives separately at `https://multiverseofmayhem.studio/dicebound-media/`.

## Key files
| File | Purpose |
|---|---|
| `promos.json` | Cross-promo list for every app's MORE GAMES carousel (titles, art, QR, animations, intros, audiences) |
| `library.json` | Master list of every media file (music, sfx, images, video) with labels |
| `stations.json` | Ready-made radio stations (rules that pick songs from library.json) |
| `ads/config.json` | Ad settings; `vast_url` is empty until programmatic ads start |
| `apps/<app_id>/catalog.json` | App-specific lists, e.g. Pet Rock's songs + charts, Battle Axes' Kringle/Krampus pairs |

## Folders
```
music/                          all songs (MP3, 128 kbps stereo), flat folder
sfx/ui/, sfx/fails/             short sound effects (WAV)
images/promo/<id>/              per-game promo set:
    <id>_title.jpg              still title art (fallback everywhere)
    <id>_title_thumb.jpg        480 px still
    <id>_qr.png                 Roku Store QR (live games)
    <id>_title_anim.gif         3 s animated loop, 640x360
    <id>_title_anim.mp4         same loop as MP4 (preferred)
    <id>_intro_zoom.mp4         1080p 5 s intro, ends on the still
    <id>_title_settle.mp4       640x360 ~3.5 s (max 4 s): plays the loop ONCE at normal speed, eases (<=0.5 s) onto the exact still
images/brand/                   developer logo: mom_logo.jpg, mom_logo_anim.gif,
                                mom_logo_intro.mp4 (DEFAULT startup intro, silent),
                                mom_logo_intro_v2.mp4 (alternative, sting built in),
                                mom_logo_intro_first.jpg / _first_hd.jpg (splash FHD / HD)
sfx/brand/                      mom_logo_sting.wav (what apps use, Roku SoundEffect), mom_logo_sting.mp3 (other uses)
images/promo/<id>/gameplay/     gameplay clips (MP4 + GIF) for promo videos and posts; index: gameplay.json
images/emoji/                   5,053 emoji as 128x128 PNG, named emoji_u<hex>.png (index: emoji.json)
fonts/noto-emoji/               NotoEmoji-Regular.ttf (works in Roku labels), NotoColorEmoji.ttf, OFL.txt
apps/<app_id>/                  app data only (catalogs, charts), never media copies
ads/                            ad config (house ads later)
```

## Classification system
| Field | Values | Notes |
|---|---|---|
| `type` | music, sfx, image, video | |
| `audience` | toddler (1–3), kids (4–7), big_kids (8–12), general | list; religious items use their faith instead (e.g. `["jewish"]`) |
| `genre` | toddler, kids · rock, country, rnb, holiday · ambient, lofi (all ages) | planned: hip_hop, pop, retro, game |
| `mood` | calm, medium, upbeat | estimated from tempo |
| `explicit` | true/false | true = never in toddler/kids/big_kids apps or clean stations |
| `mature` | true on adult-humor/violent games' promos | never shown to kids/families |
| `faith` / `denomination` | jewish, christian / ["all"] | religious apps only appear in same-faith apps |
| `version` / `version_of` / `live_event` | live/studio | live recordings link to the studio track |
| `series`, `edition`, `character`, `song_id`, `versus_of` | e.g. battle_axes / kringle_vs_krampus / kringle | Battle Axes songs |
| `role` (images/video) | title_screen, title_animated, title_intro, title_settle, splash, developer_logo, developer_logo_animated, developer_logo_intro | |

### Standard promo set (every game with art)
`image` (title still) · `thumb` · `qr` (live games) · `intro` (1080p zoom intro) · and, when the game
has an animated GIF: `anim`, `anim_mp4` (3 s loop) and **`anim_settle`** (plays once at normal speed, rests on the still).
Every game with `anim_mp4` must also have `anim_settle` (plug-in 1.3.7 shows the still only without one).
**Settle clip spec:** one pass of the loop at NORMAL speed, then an ease of 0.5 s or less onto the EXACT still;
~3.5 s, max 4.0 s; 640x360, 30 fps, H.264 Main, yuv420p, no audio, +faststart. Make and check them with
`settle_tool.py` (`python3 settle_tool.py <repo> --check` before every push that touches settle clips).
**Title art rule:** `<id>_title.jpg` must be the exact last frame of `<id>_intro_zoom.mp4`.
Apps bundle that file for their own title screen.

### Gameplay clips (every game, now and future)
Short real-gameplay moments for making promo videos, ad spots, store pages and social posts.
They are NOT part of the MORE GAMES promo set and apps don't show them.
- **Folder:** `images/promo/<id>/gameplay/` (each game's own; create it with your first clip)
- **Names:** `<id>_gameplay_<NN>_<short_slug>.mp4` and the same name `.gif` (NN = 01, 02, ...)
- **MP4 (required):** 1920x1080, 30 fps, H.264, 3–10 s (max 15 s), audio optional
- **GIF (recommended):** 854x480, 15 fps, looping, max 10 MB
- **Register** each file in `library.json`: role `gameplay_clip`, `promotes` = the game id, tags incl.
  `gameplay` and `gameplay_clip`, a one-line `description`, plus optional `opponent` / `level` / `venue` / `character`.
  Religious apps: audience = the faith (e.g. `["jewish"]`) plus `faith` and `denomination`, like their other files.
- **How-to kit:** the MoM Gameplay Clips plug-in (from the owner) does capture, naming and registering for you.
- **Index:** `gameplay.json` (library root) lists every game's clips. After adding clips run
  `python3 gameplay_tool.py <repo>` (it checks the clips and rebuilds the index), or `--check` in a partial clone
  and ask the media thread to rebuild the index.
- A better take is a new number, never a replacement of an old file.
- Best moments to capture: the core action, a big win or finish, a power-up or special move, a funny fail.
  Several short clips beat one long one. Rendered from real game code is fine (say so in `source`).

### Emoji
Roku can't draw color emoji fonts. Use the PNGs in `images/emoji/` (look up by code point in
`emoji.json`), or `NotoEmoji-Regular.ttf` for black-and-white emoji inside text. License: SIL OFL 1.1.

**Always ignore fields you don't recognize.** New ones get added.

## Current contents (Dec 4, 2026)
- **118 songs:** kids 23 (7 live "Rock the Kennel"), toddler 17, rock 15, R&B 11, country 10,
  ambient 10, LoFi 12, holiday 20 (Battle Axes: Kringle vs Krampus).
  All AI-generated on MusicGPT Plus (commercial use allowed).
- **Sound effects:** ui_move, ui_select, ui_countdown_beep, fail_miss, mom_logo_sting (WAV + MP3).
- **Brand:** logo still, animated GIF, logo intro (default, silent) + v2 (sting built in), splash FHD + HD. Startup standard: STARTUP_SEQUENCE.md.
- **5,053 emoji PNGs** + Noto emoji fonts.
- **30 games in promos.json** (29 active; Raptor Rampage hidden until art); 29 with intros, 20 with animations + settle clips.
- **12 stations:** rock, country, rnb, toddler_tunes, kids_hits, rock_the_kennel, bedtime,
  nap_time, study, lofi, easy_listening, christmas (clean).

## How apps pick content (recipes)
- Toddler/kids/big_kids app music: `type=music` AND audience includes the app's group AND `explicit != true`
- Stations: use `stations.json`; a song matches if it has any listed value for every listed field;
  `"clean": true` stations skip explicit songs
- Promo screens: use `promos.json` with the carousel's filtering rules (see CAROUSEL_UPDATE.md §4)
- Avoid playing a song and its live version back to back (`version_of`)

## Rules
- Never copy library media into an app package, **except** the game's own intro and tiny UI sounds.
- Never rename, move or edit published files. New versions are new files (`name_v2.mp3`).
- Any thread may ADD files by following "Adding to the library" below. The media thread owns fixes to existing files.
- Max 25 MB per file. Long video will go to separate storage later.

## Adding to the library (any MoM thread can do this)
The library is the GitHub repo **MultiverseOfMayhem/mom-media** (branch `main`). Every push goes live
at `https://media.multiverseofmayhem.studio/` in about 2 minutes. Any Claude thread with GitHub linked
can clone it, add files and push. The owner doesn't need to download, unzip or use GitHub Desktop.
If your thread can't push, put the files in a zip for the owner to pass to the media thread.

**Easy way to READ just your game's files** (no need to download the whole library):
```
git clone --depth 1 --filter=blob:none --sparse https://github.com/MultiverseOfMayhem/mom-media.git
cd mom-media && git sparse-checkout set images/promo/<id>
```
Add more folders to the `set` line as needed (e.g. `images/brand sfx/brand`). To ADD files, work in the
same clone, add the folders you'll write to the sparse set, then commit and push.

The guides themselves (MEDIA.md, ADS.md, STARTUP_SEQUENCE.md) are also in the library under `docs/`.

**House rules (every thread, every time):**
1. **Get the latest first.** Clone or pull right before you start, and pull again just before pushing.
2. **Add, never replace.** Never rename, move, re-encode or delete a published file. Live apps depend
   on those addresses. New versions are new files (`name_v2.mp4`). Only the media thread may fix existing files.
3. **Stay in your own space.** A game thread adds to `images/promo/<its id>/`, `apps/<its id>/`,
   new songs in `music/`, new sounds in `sfx/<category>/`. Hands off `images/brand/`, `fonts/`,
   `images/emoji/`, `ads/` and other games' folders.
4. **Register every file** in `library.json` with the labels in the classification table (type,
   audience, explicit, tags, role, source, license). New games also get a `promos.json` entry.
   Edit only your own entries and keep the JSON valid.
5. **Run the checker** (`python3 promo_tool.py <repo folder>`, plus `python3 settle_tool.py <repo folder> --check` if you touched settle clips) before every push.
   Added gameplay clips? Also `python3 gameplay_tool.py <repo folder>`.
   **In a partial (sparse) clone, use `python3 promo_tool.py <repo folder> --check --no-image-check`** so it changes no files. Don't push if it
   reports new errors.
6. **Follow the formats:** standard promo set and title art rule above; MP3 128 kbps for music;
   max 25 MB per file; lowercase_underscore names.
7. **One clear commit per change** (e.g. "Add Snake promo set"). Then tell the owner what you added
   so the media thread can update the tracker.

## Requesting media for a new game (if your thread can't push) (send this to the owner for the media thread)
```
NEW GAME MEDIA REQUEST
App id (lowercase_underscores):
Store title (exact):
Status: live (store link + channel id) / coming soon
Audience: toddler / kids / big_kids / general     Mature? yes/no     Faith? none/jewish/christian
Tags (2-3 genre words):
Attached: title art (16:9, 1920x1080 preferred), optional animated GIF/MP4
Music wanted: (station, genre, specific songs, or "new songs attached")
Sound effects wanted:
App-specific data: (catalog.json / charts, if any)
```
**The media thread then:** files the art, makes the thumbnail, QR code, MP4 loop, settle clip and 1080p intro,
adds the game to promos.json + library.json, runs promo_tool.py, pushes to GitHub (live in ~2 min),
updates the owner's tracker, and confirms the final URLs.

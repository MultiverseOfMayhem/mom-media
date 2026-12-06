# Multiverse of Mayhem media library: rules for Claude threads
This repo is served live at https://media.multiverseofmayhem.studio/ (every push to main deploys in ~2 min).
Full guides: docs/MEDIA.md, docs/STARTUP_SEQUENCE.md, docs/ADS.md (also in the magic bean).

## Adding to the library (any MoM thread can do this)
The library is the GitHub repo **MultiverseOfMayhem/mom-media** (branch `main`). Every push goes live
at `https://media.multiverseofmayhem.studio/` in about 2 minutes. Any Claude thread with GitHub linked
can clone it, add files and push. The owner doesn't need to download, unzip or use GitHub Desktop.
If your thread can't push, put the files in a zip for the owner to pass to the media thread.

**House rules (every thread, every time):**
1. **Get the latest first.** Clone or pull right before you start, and pull again just before pushing.
2. **Add, never replace.** Never rename, move, re-encode or delete a published file. Live apps depend
   on those addresses. New versions are new files (`name_v2.mp4`). Only the media thread may fix existing files.
3. **Stay in your own space.** A game thread adds to `images/promo/<its id>/`, `apps/<its id>/`,
   gameplay clips in `images/promo/<its id>/gameplay/`, new songs in `music/`, new sounds in `sfx/<category>/`. Hands off `images/brand/`, `fonts/`,
   `images/emoji/`, `ads/` and other games' folders.
4. **Register every file** in `library.json` with the labels in the classification table (type,
   audience, explicit, tags, role, source, license). New games also get a `promos.json` entry.
   Edit only your own entries and keep the JSON valid.
5. **Run the checker** (`python3 promo_tool.py <repo folder>`, plus `python3 settle_tool.py <repo folder> --check` if you touched settle clips) before every push.
   Added gameplay clips? Also `python3 gameplay_tool.py <repo folder>` (rebuilds gameplay.json; `--check` in a partial clone).
   **In a partial (sparse) clone, use `python3 promo_tool.py <repo folder> --check --no-image-check`** so it changes no files. Don't push if it
   reports new errors.
6. **Follow the formats:** standard promo set, title art rule and gameplay clip standard (docs/MEDIA.md); MP3 128 kbps for music;
   max 25 MB per file; lowercase_underscore names.
7. **One clear commit per change** (e.g. "Add Snake promo set"). Then tell the owner what you added
   so the media thread can update the tracker.

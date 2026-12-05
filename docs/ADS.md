# ADS.md: agreed ad setup for every MoM Roku app

1. **Roku ads (RAF), active now**
   - Full Roku Advertising Framework integration per Roku's current certification rules: all ads through RAF,
     beacons fired by RAF, Roku ad-count label, RIDA / limit-ad-tracking.
   - Kids/toddler apps: set the child-directed (kids content) flag on ad requests.
   - Ad breaks only at natural pauses (between levels/songs, game over, back to menu), never mid-play.
     Pause game audio during ads; resume after.

2. **Future VAST, built now, empty for now**
   - Read `vast_url` from `<mediaBase>ads/config.json` at startup (currently `""`).
   - Empty or missing = skip. When filled later, request it through RAF (`setAdUrl`). No app update needed.

3. **Backup: our own promos**
   - If RAF and VAST return no ad, show a short "More games from us" screen as **normal app content,
     not an ad** (no ad label or counter): one promo from promos.json following the carousel filters,
     ~5 s, skippable with OK/Back. Use `anim_mp4` or `image`.
   - Later, short promo **videos** will be added as RAF house ads, and this screen can be replaced.
     A 45-second brand promo video already exists (MoM_Brand_Promo_2026.mp4, owner has it).

4. **Never block or crash:** if everything fails, skip the break and return to the game.

**Amazon affiliate links:** never in kids/toddler apps. In general apps only via a QR code to the owner's
website (not a direct affiliate link), no prices shown, and outside of ad breaks. Not part of the
current build.

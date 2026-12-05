# STARTUP SEQUENCE: REQUIRED FOR EVERY MoM APP
*Updated Dec 5, 2026. This is the tested standard (owner-approved on a small and a big Roku TV, Battle Axes v1.1.8).
The library's `promos.json` `brand` block matches it. If any older text disagrees, this file wins.*

## The sequence (in this order)
0. **Splash** (manifest): `splash_screen_fhd=pkg:/images/brand/mom_logo_intro_first.jpg`,
   `splash_screen_hd=pkg:/images/brand/mom_logo_intro_first_hd.jpg`, `splash_color=#FFFFFF`.
   It's the first frame of the logo intro, so the splash flows straight into the animation.
1. **MoM logo intro:** `pkg:/images/brand/mom_logo_intro.mp4`. **Silent**, 1920x1080, 30 fps, **5.4 s**.
   **Logo sting:** `pkg:/sfx/brand/mom_logo_sting.wav` (44.1 kHz, 16-bit, stereo, 6.5 s). MoMStartup starts it on the
   logo intro's first playing frame.
2. **Logo still:** `pkg:/images/brand/mom_logo.jpg` (= the intro's last frame), held **1.0 s**.
3. **Game intro:** `pkg:/video/<id>_intro_zoom.mp4` (1080p, 5 s, silent, ends on the game's title art).
4. **Title screen:** `<id>_title.jpg` (the intro's exact last frame), at full opacity with no fade. **Waits for OK.**

All of this is MoMStartup's default behavior: set `gameIntro`, append it, set `start = true`.

## Rules
- OK or BACK during steps 1–3 skips straight to the title screen. BACK on the title screen exits the app.
- A video that fails, is missing, or doesn't start within 2.5 s is skipped. Never freeze. The whole sequence ends after
  25 s at most, and the app adds a 30 s watchdog.
- **No background work during startup:** no downloads, no carousel config, no background animations until the
  title screen appears. On a small Roku TV, background work made the logo video glitch and freeze.
- **Title art rule:** `<id>_title.jpg` is the exact last frame of `<id>_intro_zoom.mp4`. Bundle that same file.
- **Bundle in every app:** `images/brand/mom_logo_intro.mp4`, `mom_logo.jpg`, `mom_logo_intro_first.jpg`,
  `mom_logo_intro_first_hd.jpg`, `sfx/brand/mom_logo_sting.wav`, plus the game's own `<id>_intro_zoom.mp4` and
  `<id>_title.jpg`. Library copies are the masters.
- The old developer logo is retired everywhere (images, splash, code).
- Test on a small/low-end Roku TV as well as a big one.

## Alternatives (work, but aren't the default)
- `images/brand/mom_logo_intro_v2.mp4` (6.5 s, sting built in, still hold built in; then `logoHold` 0.3 and
  `stingSound ""`). It looked slightly softer and is heavier on small TVs.
- `sfx/brand/mom_logo_sting.mp3`: the same sting as MP3, for other uses. Roku's SoundEffect needs the WAV.

## Animations elsewhere
- MORE GAMES front card and the ad-slot promo: the game's **settle clip** (`anim_settle`, normal speed, ends on the
  still), played once; still art if a game has none. Never the plain loop, never full screen.
- `images/brand/mom_logo_anim.gif`: small spots only, never full screen.

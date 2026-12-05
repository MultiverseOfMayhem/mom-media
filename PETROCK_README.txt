Pet Rock files for the online audio library
============================================
music/                       16 songs (original 128 kbps MP3s, renamed to library style)
apps/petrock/catalog.json    Pet Rock's song list: tier (easy/medium/hard), difficulty rating 1-10,
                             length, and where each song's audio and note chart live
apps/petrock/charts/         note charts (Easy/Normal/Hard patterns) for each song
library.json                 starter master list of the library; fill in "source" and "license"

Keep these paths exactly as they are: the game looks for
  <library address>/apps/petrock/catalog.json
  <library address>/music/<song>.mp3
  <library address>/apps/petrock/charts/<song>.json

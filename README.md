# DROID RGB clips

Static one-at-a-time viewer for 16 RGB clips selected from the
[DROID](https://droid-dataset.github.io/) 1.0.1 release. Each card shows the
ext-camera MP4 of one episode plus a coarse task label. Navigate with
**Prev / Next** or the **← / →** arrow keys; `#N` in the URL deep-links to a clip.

Live: https://jianingnz.github.io/droid-rgb-viz/

## Layout
- `index.html` — viewer (vanilla HTML/JS, no build step)
- `videos/` — the 16 MP4s, named `<lab>_<user>_<timestamp>_<cam>[_object_t##].mp4`
- `manifest.json` — clip id, label, src path
- `build_index.py` — locates each clip in a local DROID 1.0.1 tree, copies the
  MP4 into `videos/`, and regenerates `index.html` + `manifest.json`. Edit the
  `CLIPS` list at the top to change the selection. Requires read access to
  `/weka/oe-training-default/jianingz/dataset/droid/1.0.1`.

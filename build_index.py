#!/usr/bin/env python
"""Locate DROID MP4s for each requested clip, symlink into videos/, emit index.html."""
import os
import re
import json
from pathlib import Path

DROID = Path("/weka/oe-training-default/jianingz/dataset/droid/1.0.1")
SITE = Path("/weka/prior-default/jianingz/home/visual/droid-rgb-viz")
VIDS = SITE / "videos"

# (full_clip_id_as_user_wrote_it, label)
# clip_id may include _object_t## suffix; the underlying MP4 lookup ignores it.
CLIPS = [
    ("AUTOLab_0d4edc83_2023-10-21-19h-16m-18s_22008760",          "Open/Close"),
    ("AUTOLab_0d4edc83_2023-10-21-19h-46m-27s_22008760",          "Open/Close"),
    ("AUTOLab_0d4edc83_2023-10-21-20h-20m-00s_22008760",          "Open/Close"),
    ("AUTOLab_0d4edc83_2023-11-03-15h-58m-46s_22008760",          "Move object"),
    ("AUTOLab_0d4edc83_2023-11-03-16h-52m-04s_22008760",          "Move object"),
    ("AUTOLab_44bb9c36_2023-11-23-19h-41m-33s_22008760",          "Clean/Wipe"),
    ("AUTOLab_5d05c5aa_2023-07-07-18h-52m-04s_22008760",          "Move object"),
    ("AUTOLab_5d05c5aa_2023-07-13-10h-59m-53s_24400334",          "Put/Place"),
    ("GuptaLab_553d1bd5_2023-04-20-12h-41m-59s_22246076_object_t33", "Move object"),
    ("PennPAL_c5f808b7_2023-10-09-21h-10m-27s_27085680_object_t14",  "Move object"),
    ("AUTOLab_5d05c5aa_2023-07-13-10h-59m-53s_24400334_object_t27",  "Put/Place"),
    ("REAL_de601749_2023-06-17-11h-34m-24s_20540549_object_t25",     "Cover/Lid"),
    ("AUTOLab_0d4edc83_2023-10-21-20h-16m-31s_22008760_object_t26",  "Open/Close"),
    ("PennPAL_c5f808b7_2023-10-30-00h-50m-14s_25455306_object_t67",  "Open/Close"),
    ("CLVR_236539bc_2023-06-25-18h-35m-31s_20655732_object_t19",     "Hang/Unhang"),
    ("AUTOLab_84bd5053_2023-07-14-14h-56m-46s_24400334_object_t23",  "Stack"),
]

CLIP_RE = re.compile(
    r"^(?P<lab>[^_]+)_(?P<user>[^_]+)_(?P<date>\d{4}-\d{2}-\d{2})-(?P<hh>\d{2})h-(?P<mm>\d{2})m-(?P<ss>\d{2})s_(?P<cam>\d+)(?:_object_t\d+)?$"
)


def locate_mp4(clip_id: str) -> Path:
    m = CLIP_RE.match(clip_id)
    if not m:
        raise ValueError(f"unparseable clip id: {clip_id}")
    lab = m["lab"]
    date = m["date"]
    hhmmss = f"{m['hh']}:{m['mm']}:{m['ss']}"
    cam = m["cam"]

    # Try success then failure.
    for split in ("success", "failure"):
        date_dir = DROID / lab / split / date
        if not date_dir.is_dir():
            continue
        # Episode dir name pattern: <Weekday>_<Mon>_<Day>_<HH:MM:SS>_<YYYY>
        candidates = [d for d in date_dir.iterdir() if d.is_dir() and f"_{hhmmss}_" in d.name]
        if not candidates:
            continue
        if len(candidates) > 1:
            raise RuntimeError(f"ambiguous episode dirs for {clip_id}: {candidates}")
        ep = candidates[0]
        mp4 = ep / "recordings" / "MP4" / f"{cam}.mp4"
        if not mp4.is_file():
            raise FileNotFoundError(f"missing mp4 for {clip_id}: {mp4}")
        return mp4
    raise FileNotFoundError(f"no episode dir for {clip_id} (lab={lab} date={date} hhmmss={hhmmss})")


def main():
    VIDS.mkdir(parents=True, exist_ok=True)
    items = []
    for clip_id, label in CLIPS:
        mp4 = locate_mp4(clip_id)
        link = VIDS / f"{clip_id}.mp4"
        if link.is_symlink() or link.exists():
            link.unlink()
        link.symlink_to(mp4)
        items.append({"id": clip_id, "label": label, "src": f"videos/{clip_id}.mp4"})
        print(f"OK  {clip_id}  ->  {mp4}")

    (SITE / "manifest.json").write_text(json.dumps(items, indent=2))
    write_html(items)
    print(f"\n{len(items)} clips written. open {SITE/'index.html'}")


def write_html(items):
    items_json = json.dumps(items)
    html = f"""<!doctype html><html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DROID RGB clips</title>
<style>
  :root {{ --bg:#f4f5f7; --card:#ffffff; --ink:#202124; --mute:#5f6368; --accent:#3f51b5; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin:0; padding:0; background:var(--bg); color:var(--ink);
    font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }}
  header {{ padding:18px 22px 6px; }}
  header h1 {{ margin:0 0 4px; font-size:18px; }}
  header p  {{ margin:0; color:var(--mute); font-size:13px; }}
  main {{ max-width:1100px; margin:0 auto; padding:8px 18px 32px; }}
  .nav {{ display:flex; align-items:center; gap:10px; margin:14px 0 10px; }}
  .nav button {{ font-size:14px; padding:6px 14px; border:1px solid #d0d3d7;
    background:#fff; border-radius:6px; cursor:pointer; }}
  .nav button:hover {{ border-color:var(--accent); color:var(--accent); }}
  .nav button:disabled {{ opacity:0.4; cursor:not-allowed; }}
  .counter {{ color:var(--mute); font-size:13px; font-feature-settings:"tnum"; }}
  .card {{ background:var(--card); padding:12px 16px 16px; border-radius:8px;
    box-shadow:0 1px 4px rgba(0,0,0,0.06); }}
  .hdr {{ font-size:13px; margin-bottom:8px; }}
  .hdr b {{ font-size:14px; }}
  .hdr code {{ color:var(--accent); font-size:11.5px; }}
  .label {{ display:inline-block; margin-left:8px; padding:2px 8px;
    background:#eef0fb; color:var(--accent); border-radius:4px; font-size:12px; }}
  video {{ width:100%; height:auto; display:block; background:black; border-radius:4px; }}
  .help {{ color:var(--mute); font-size:12px; margin-top:8px; }}
</style></head>
<body>
<header>
  <h1>DROID RGB clips</h1>
  <p>One ext-camera RGB at a time. Use ← / → or the buttons.</p>
</header>
<main>
  <div class="nav">
    <button id="prev">&larr; Prev</button>
    <button id="next">Next &rarr;</button>
    <span class="counter" id="counter"></span>
  </div>
  <div class="card">
    <div class="hdr"><code id="cid"></code><span class="label" id="lbl"></span></div>
    <video id="vid" controls loop muted preload="metadata" playsinline></video>
    <div class="help">Hash in URL (e.g. <code>#3</code>) deep-links a clip.</div>
  </div>
</main>
<script>
const ITEMS = {items_json};
const vid = document.getElementById('vid');
const cid = document.getElementById('cid');
const lbl = document.getElementById('lbl');
const counter = document.getElementById('counter');
const prevBtn = document.getElementById('prev');
const nextBtn = document.getElementById('next');
let idx = 0;

function show(i) {{
  idx = Math.max(0, Math.min(ITEMS.length - 1, i));
  const it = ITEMS[idx];
  cid.textContent = it.id;
  lbl.textContent = it.label;
  vid.src = it.src;
  vid.load();
  counter.textContent = `${{idx + 1}} / ${{ITEMS.length}}`;
  prevBtn.disabled = idx === 0;
  nextBtn.disabled = idx === ITEMS.length - 1;
  history.replaceState(null, '', '#' + idx);
}}

prevBtn.onclick = () => show(idx - 1);
nextBtn.onclick = () => show(idx + 1);
document.addEventListener('keydown', e => {{
  if (e.key === 'ArrowLeft')  show(idx - 1);
  if (e.key === 'ArrowRight') show(idx + 1);
}});

const start = parseInt(location.hash.slice(1), 10);
show(Number.isFinite(start) ? start : 0);
</script>
</body></html>
"""
    (SITE / "index.html").write_text(html)


if __name__ == "__main__":
    main()

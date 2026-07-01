import json, base64, urllib.request, os, html

DB = json.load(open('/tmp/exercises.json'))
BY = {e['name']: e for e in DB}
RAW = "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/"

# (Exercise name in DB, sets x reps)
PLAN = {
 "Wednesday": {
   "subtitle": "Legs & Abs", "accent": "#e63946",
   "groups": [
     ("Legs", [
        ("Barbell Squat", "4 sets x 8-10 reps"),
        ("Leg Press", "4 sets x 10-12 reps"),
        ("Barbell Lunge", "3 sets x 10 reps / leg"),
        ("Leg Extensions", "3 sets x 12-15 reps"),
        ("Lying Leg Curls", "3 sets x 12-15 reps"),
        ("Standing Calf Raises", "4 sets x 15-20 reps"),
     ]),
     ("Abs", [
        ("Hanging Leg Raise", "3 sets x 12-15 reps"),
        ("Cable Crunch", "3 sets x 15-20 reps"),
        ("Plank", "3 sets x 45-60 sec"),
     ]),
   ],
 },
 "Thursday": {
   "subtitle": "Chest & Shoulders", "accent": "#1d78d1",
   "groups": [
     ("Chest", [
        ("Barbell Bench Press - Medium Grip", "4 sets x 8-10 reps"),
        ("Incline Dumbbell Press", "4 sets x 10-12 reps"),
        ("Dumbbell Flyes", "3 sets x 12-15 reps"),
        ("Cable Crossover", "3 sets x 15 reps"),
     ]),
     ("Shoulders", [
        ("Standing Military Press", "4 sets x 8-10 reps"),
        ("Arnold Dumbbell Press", "3 sets x 10-12 reps"),
        ("Side Lateral Raise", "4 sets x 12-15 reps"),
        ("Reverse Machine Flyes", "3 sets x 15 reps"),
     ]),
   ],
 },
 "Friday": {
   "subtitle": "Back & Legs", "accent": "#2a9d8f",
   "groups": [
     ("Back", [
        ("Barbell Deadlift", "4 sets x 6-8 reps"),
        ("Wide-Grip Lat Pulldown", "4 sets x 10-12 reps"),
        ("Bent Over Barbell Row", "4 sets x 8-10 reps"),
        ("Seated Cable Rows", "3 sets x 12 reps"),
        ("Pullups", "3 sets to failure"),
     ]),
     ("Legs", [
        ("Romanian Deadlift", "3 sets x 10-12 reps"),
        ("Dumbbell Lunges", "3 sets x 10 reps / leg"),
        ("Seated Calf Raise", "4 sets x 15-20 reps"),
     ]),
   ],
 },
 "Saturday": {
   "subtitle": "Abs & Arms", "accent": "#f4a261",
   "groups": [
     ("Arms — Biceps", [
        ("Barbell Curl", "4 sets x 10-12 reps"),
        ("Hammer Curls", "3 sets x 12 reps"),
        ("Preacher Curl", "3 sets x 12-15 reps"),
     ]),
     ("Arms — Triceps", [
        ("Close-Grip Barbell Bench Press", "4 sets x 8-10 reps"),
        ("Triceps Pushdown", "3 sets x 12-15 reps"),
        ("Standing Dumbbell Triceps Extension", "3 sets x 12 reps"),
        ("Dips - Triceps Version", "3 sets to failure"),
     ]),
     ("Abs", [
        ("Crunches", "3 sets x 20 reps"),
        ("Air Bike", "3 sets x 20 reps / side"),
        ("Russian Twist", "3 sets x 20 reps / side"),
     ]),
   ],
 },
}

os.makedirs('/tmp/imgs', exist_ok=True)
cache = {}
def get_img_b64(name):
    if name in cache: return cache[name]
    e = BY[name]
    path = e['images'][0]  # "Name/0.jpg"
    fn = '/tmp/imgs/' + path.replace('/', '__')
    if not os.path.exists(fn):
        url = RAW + urllib.request.quote(path)
        try:
            data = urllib.request.urlopen(url, timeout=30).read()
            open(fn,'wb').write(data)
        except Exception as ex:
            print("FAIL", name, ex); cache[name]=None; return None
    b = base64.b64encode(open(fn,'rb').read()).decode()
    cache[name] = b
    return b

def card(name, scheme):
    e = BY[name]
    b64 = get_img_b64(name)
    img = f'<img src="data:image/jpeg;base64,{b64}"/>' if b64 else '<div class="noimg">image unavailable</div>'
    muscles = ", ".join(m.title() for m in e['primaryMuscles'])
    equip = (e.get('equipment') or 'body only').title()
    instr = " ".join(e['instructions'][:2])
    if len(instr) > 240: instr = instr[:237] + "..."
    return f'''
    <div class="card">
      <div class="thumb">{img}</div>
      <div class="body">
        <div class="cname">{html.escape(e['name'])}</div>
        <div class="sets">{html.escape(scheme)}</div>
        <div class="meta"><span class="tag">{html.escape(equip)}</span><span class="tag muscle">{html.escape(muscles)}</span></div>
        <div class="instr">{html.escape(instr)}</div>
      </div>
    </div>'''

days_html = ""
DAYNUM = {"Wednesday":"","Thursday":"","Friday":"","Saturday":""}
for day, info in PLAN.items():
    groups_html = ""
    total = 0
    for gname, exs in info['groups']:
        cards = "".join(card(n, s) for n, s in exs)
        total += len(exs)
        groups_html += f'<div class="group"><h3>{html.escape(gname)}</h3><div class="grid">{cards}</div></div>'
    days_html += f'''
    <section class="day" style="--accent:{info['accent']}">
      <div class="dayhead">
        <div class="daytitle"><h2>{day}</h2><p>{html.escape(info['subtitle'])}</p></div>
        <div class="daycount">{total} exercises</div>
      </div>
      {groups_html}
    </section>'''

CSS = """
* { box-sizing: border-box; margin:0; padding:0; }
body { font-family: 'Segoe UI', Arial, Helvetica, sans-serif; color:#1f2933; }
.cover { height: 1000px; background: linear-gradient(135deg,#111827 0%,#1f2937 55%,#374151 100%);
  color:#fff; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:60px; page-break-after: always; }
.cover h1 { font-size: 68px; letter-spacing:2px; margin-bottom:14px; }
.cover .sub { font-size:24px; opacity:.85; margin-bottom:40px; font-weight:300; }
.cover .splitbox { display:flex; gap:18px; flex-wrap:wrap; justify-content:center; margin-top:10px; }
.cover .pill { background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.2); border-radius:14px; padding:18px 26px; min-width:210px; }
.cover .pill b { font-size:22px; display:block; margin-bottom:4px; }
.cover .pill span { opacity:.8; font-size:15px; }
.cover .foot { margin-top:48px; font-size:14px; opacity:.6; }
section.day { padding: 34px 40px 10px; page-break-before: always; }
.dayhead { display:flex; justify-content:space-between; align-items:center;
  border-left:8px solid var(--accent); padding:12px 18px; background:#f3f4f6; border-radius:8px; margin-bottom:22px; }
.daytitle h2 { font-size:32px; color:#111827; }
.daytitle p { font-size:16px; color:var(--accent); font-weight:600; text-transform:uppercase; letter-spacing:1px; }
.daycount { font-size:14px; color:#6b7280; font-weight:600; }
.group { margin-bottom:20px; }
.group h3 { font-size:18px; color:#374151; border-bottom:2px solid #e5e7eb; padding-bottom:6px; margin-bottom:14px; }
.grid { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
.card { display:flex; border:1px solid #e5e7eb; border-radius:12px; overflow:hidden; background:#fff; page-break-inside:avoid; box-shadow:0 1px 3px rgba(0,0,0,.06); }
.thumb { width:150px; min-width:150px; background:#f3f4f6; display:flex; align-items:center; justify-content:center; }
.thumb img { width:150px; height:150px; object-fit:cover; }
.noimg { font-size:11px; color:#9ca3af; padding:10px; text-align:center; }
.body { padding:12px 14px; flex:1; }
.cname { font-size:15px; font-weight:700; color:#111827; margin-bottom:3px; }
.sets { display:inline-block; background:var(--accent); color:#fff; font-size:12px; font-weight:700; padding:3px 10px; border-radius:20px; margin-bottom:8px; }
.meta { margin-bottom:8px; }
.tag { display:inline-block; font-size:10px; background:#eef2ff; color:#4338ca; padding:2px 8px; border-radius:6px; margin-right:5px; margin-bottom:4px; }
.tag.muscle { background:#ecfdf5; color:#047857; }
.instr { font-size:11px; color:#6b7280; line-height:1.45; }
@page { size: A4; margin: 0; }
"""

HTML = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="cover">
  <h1>WEEKLY WORKOUT PLAN</h1>
  <div class="sub">Full Gym Split &bull; Wednesday – Saturday</div>
  <div class="splitbox">
    <div class="pill"><b>Wednesday</b><span>Legs &amp; Abs</span></div>
    <div class="pill"><b>Thursday</b><span>Chest &amp; Shoulders</span></div>
    <div class="pill"><b>Friday</b><span>Back &amp; Legs</span></div>
    <div class="pill"><b>Saturday</b><span>Abs &amp; Arms</span></div>
  </div>
  <div class="foot">Rest 60–90s between sets &bull; Warm up 5–10 min &bull; Progressive overload weekly</div>
</div>
{days_html}
</body></html>"""

open('/tmp/workout.html','w').write(HTML)
print("HTML written,", len(HTML), "bytes; images cached:", len([v for v in cache.values() if v]))

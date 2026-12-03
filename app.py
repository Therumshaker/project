import json
import os
from datetime import date

from flask import Flask, redirect, render_template_string, request, session

app = Flask(__name__)
app.secret_key = "smeni-tazi-duma"   # смени я с нещо свое
TEACHER_PASSWORD = "uchitel"         # парола за учителя, смени я
DB = "data.json"

SUBJ = ["Български език", "Математика", "Английски език", "История",
        "Физика", "Биология", "Информатика", "Физическо"]
DAYS = ["Понеделник", "Вторник", "Сряда", "Четвъртък", "Петък"]
HOURS = ["08:00", "08:55", "09:50", "10:55", "11:50"]
SCHED = [[0, 1, 2, 3, 7], [1, 4, 0, 5, 6], [2, 1, 3, 0, 7],
         [4, 6, 1, 2, 5], [0, 3, 1, 6, 2]]

DEFAULT = {
    "grades": {"0": [6, 5, 6], "1": [4, 5, 3, 5], "2": [6, 6], "3": [5, 4],
               "4": [3, 4], "5": [5, 6], "6": [6, 6, 6], "7": [6]},
    "abs": [
        {"d": "2026-11-24", "s": 1, "t": "Неизвинено"},
        {"d": "2026-11-26", "s": 4, "t": "Извинено"},
        {"d": "2026-12-01", "s": 0, "t": "Извинено"},
    ],
    "msgs": [
        {"f": "Г-жа Димитрова (Математика)", "d": "2026-12-02",
         "x": "Контролно по функции в понеделник, 7 декември."},
        {"f": "Директор", "d": "2026-11-30",
         "x": "Коледният концерт е на 18 декември в 18:00 ч."},
    ],
}


def load():
    if os.path.exists(DB):
        with open(DB, encoding="utf-8") as f:
            return json.load(f)
    save(DEFAULT)
    return json.loads(json.dumps(DEFAULT))


def save(data):
    with open(DB, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def avg(lst):
    return f"{sum(lst) / len(lst):.2f}" if lst else "–"


def is_teacher():
    return session.get("role") == "t"


TPL = """
<!DOCTYPE html>
<html lang="bg"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Дневник</title>
<style>
:root{--bg:#f2f5f9;--card:#fff;--ink:#16253b;--mute:#62708a;--line:#dde4ee;--acc:#0e7a6b;--acc2:#e8f4f1;--warn:#c2410c}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,"Segoe UI",Roboto,sans-serif}
.app{display:grid;grid-template-columns:230px 1fr;min-height:100vh}
nav{background:var(--ink);padding:20px 14px;display:flex;flex-direction:column;gap:4px}
nav h1{color:#fff;font-size:20px;margin:0 8px 18px}
nav a{color:#cdd7e6;text-decoration:none;padding:10px 12px;border-radius:8px}
nav a:hover{background:rgba(255,255,255,.08)}
nav a.on{background:var(--acc);color:#fff}
.role{margin-top:auto;color:#cdd7e6;font-size:14px}
.role input,.role button{width:100%;margin-top:6px}
main{padding:28px;max-width:960px;width:100%}
h2{margin:0 0 4px;font-size:26px}
.sub{color:var(--mute);margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.big{font-size:34px;font-weight:700}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line)}
th{color:var(--mute);font-size:14px}
.g{display:inline-block;min-width:28px;text-align:center;padding:1px 7px;margin:1px;border-radius:6px;font-weight:700;color:#fff}
.g6{background:#15803d}.g5{background:#65a30d}.g4{background:#ca8a04}.g3{background:#ea580c}.g2{background:#b91c1c}
.tag{font-size:13px;padding:2px 8px;border-radius:99px;background:var(--acc2);color:var(--acc)}
.tag.w{background:#fde8dc;color:var(--warn)}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:8px}
input,select,textarea,button{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px}
button{background:var(--acc);color:#fff;border:0;cursor:pointer;font-weight:600}
.msg{border-left:3px solid var(--acc);padding-left:12px;margin-bottom:12px}
.msg small{color:var(--mute)}
.today{background:var(--acc2)}
@media(max-width:720px){.app{grid-template-columns:1fr}nav{flex-direction:row;flex-wrap:wrap}main{padding:16px}}
</style></head>
<body><div class="app">
<nav>
  <h1>📘 Дневник</h1>
  {% for key, name in [('home','Начало'),('sched','Програма'),('grades','Оценки'),('abs','Отсъствия'),('msgs','Съобщения')] %}
    <a href="/{{ '' if key=='home' else key }}" class="{{ 'on' if page==key }}">{{ name }}</a>
  {% endfor %}
  <div class="role">
    {% if teacher %}
      Влязъл си като учител
      <form action="/logout" method="post"><button>Изход</button></form>
    {% else %}
      Ученик – Иван Петров
      <form action="/login" method="post">
        <input type="password" name="pw" placeholder="Парола на учителя">
        <button>Вход като учител</button>
      </form>
    {% endif %}
  </div>
</nav>
<main>

{% if page == 'home' %}
  <h2>Здравей, {{ 'колега' if teacher else 'Иван' }}!</h2>
  <p class="sub">7 „Б“ клас · учебна година 2026/2027</p>
  <div class="grid">
    <div class="card"><div class="sub" style="margin:0">Среден успех</div><div class="big">{{ avg(all_grades) }}</div></div>
    <div class="card"><div class="sub" style="margin:0">Отсъствия</div><div class="big">{{ S.abs|length }}</div>
      <span class="tag {{ 'w' if unex }}">{{ unex }} неизвинени</span></div>
    <div class="card"><div class="sub" style="margin:0">Съобщения</div><div class="big">{{ S.msgs|length }}</div></div>
  </div>
  <div class="card"><b>{{ DAYS[di] }}</b>
    <table>{% for s in SCHED[di] %}<tr><td style="width:70px">{{ HOURS[loop.index0] }}</td><td>{{ SUBJ[s] }}</td></tr>{% endfor %}</table>
  </div>

{% elif page == 'sched' %}
  <h2>Програма</h2><p class="sub">Седмичен разпис</p>
  <div class="card" style="overflow-x:auto"><table>
    <tr><th>Час</th>{% for d in DAYS %}<th>{{ d }}</th>{% endfor %}</tr>
    {% for h in range(5) %}
      <tr><td>{{ h+1 }}. {{ HOURS[h] }}</td>
      {% for d in range(5) %}<td class="{{ 'today' if d==today_idx }}">{{ SUBJ[SCHED[d][h]] }}</td>{% endfor %}</tr>
    {% endfor %}
  </table></div>

{% elif page == 'grades' %}
  <h2>Оценки</h2><p class="sub">Първи срок</p>
  {% if teacher %}
  <form class="card" action="/add_grade" method="post"><b>Нова оценка</b>
    <div class="row">
      <select name="subj">{% for s in SUBJ %}<option value="{{ loop.index0 }}">{{ s }}</option>{% endfor %}</select>
      <select name="grade">{% for g in [6,5,4,3,2] %}<option>{{ g }}</option>{% endfor %}</select>
      <button>Запиши оценка</button>
    </div>
  </form>
  {% endif %}
  <div class="card"><table>
    <tr><th>Предмет</th><th>Оценки</th><th>Среден</th></tr>
    {% for s in SUBJ %}
      {% set g = S.grades.get(loop.index0|string, []) %}
      <tr><td>{{ s }}</td>
      <td>{% for x in g %}<span class="g g{{ x }}">{{ x }}</span>{% else %}–{% endfor %}</td>
      <td>{{ avg(g) }}</td></tr>
    {% endfor %}
  </table></div>

{% elif page == 'abs' %}
  <h2>Отсъствия</h2><p class="sub">Общо {{ S.abs|length }}</p>
  {% if teacher %}
  <form class="card" action="/add_abs" method="post"><b>Нов запис</b>
    <div class="row">
      <input type="date" name="d" value="{{ today }}">
      <select name="subj">{% for s in SUBJ %}<option value="{{ loop.index0 }}">{{ s }}</option>{% endfor %}</select>
      <select name="t"><option>Неизвинено</option><option>Извинено</option></select>
      <button>Запиши отсъствие</button>
    </div>
  </form>
  {% endif %}
  <div class="card">
    {% if S.abs %}<table><tr><th>Дата</th><th>Час по</th><th>Статус</th></tr>
      {% for a in S.abs %}<tr><td>{{ a.d }}</td><td>{{ SUBJ[a.s] }}</td>
      <td><span class="tag {{ 'w' if a.t=='Неизвинено' }}">{{ a.t }}</span></td></tr>{% endfor %}
    </table>{% else %}Няма записани отсъствия.{% endif %}
  </div>

{% elif page == 'msgs' %}
  <h2>Съобщения</h2><p class="sub">От учители и администрация</p>
  {% if teacher %}
  <form class="card" action="/add_msg" method="post"><b>Ново съобщение до класа</b>
    <div class="row">
      <textarea name="x" rows="3" style="flex:1;min-width:220px" placeholder="Напишете съобщение" required></textarea>
      <button>Изпрати</button>
    </div>
  </form>
  {% endif %}
  <div class="card">
    {% for m in S.msgs %}<div class="msg"><b>{{ m.f }}</b> <small>{{ m.d }}</small><div>{{ m.x }}</div></div>{% endfor %}
  </div>
{% endif %}

</main></div></body></html>
"""


def show(page):
    S = load()
    all_grades = [g for lst in S["grades"].values() for g in lst]
    wd = date.today().weekday()          # 0 = понеделник
    return render_template_string(
        TPL, page=page, S=S, SUBJ=SUBJ, DAYS=DAYS, HOURS=HOURS, SCHED=SCHED,
        teacher=is_teacher(), avg=avg, all_grades=all_grades,
        unex=sum(1 for a in S["abs"] if a["t"] == "Неизвинено"),
        di=wd if wd < 5 else 0, today_idx=wd, today=date.today().isoformat(),
    )


@app.route("/")
def home():
    return show("home")


@app.route("/sched")
def sched():
    return show("sched")


@app.route("/grades")
def grades():
    return show("grades")


@app.route("/abs")
def absences():
    return show("abs")


@app.route("/msgs")
def msgs():
    return show("msgs")


@app.post("/login")
def login():
    if request.form.get("pw") == TEACHER_PASSWORD:
        session["role"] = "t"
    return redirect("/")


@app.post("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.post("/add_grade")
def add_grade():
    if is_teacher():
        S = load()
        S["grades"].setdefault(request.form["subj"], []).append(int(request.form["grade"]))
        save(S)
    return redirect("/grades")


@app.post("/add_abs")
def add_abs():
    if is_teacher():
        S = load()
        S["abs"].insert(0, {"d": request.form["d"], "s": int(request.form["subj"]),
                            "t": request.form["t"]})
        save(S)
    return redirect("/abs")


@app.post("/add_msg")
def add_msg():
    if is_teacher() and request.form.get("x", "").strip():
        S = load()
        S["msgs"].insert(0, {"f": "Учител", "d": date.today().isoformat(),
                             "x": request.form["x"].strip()})
        save(S)
    return redirect("/msgs")


if __name__ == "__main__":
    app.run(debug=True)

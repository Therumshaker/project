<!DOCTYPE html>
<html lang="bg">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Дневник – електронен училищен дневник</title>
<style>
:root{--bg:#f2f5f9;--card:#fff;--ink:#16253b;--mute:#62708a;--line:#dde4ee;--acc:#0e7a6b;--acc2:#e8f4f1;--warn:#c2410c;--r:10px}
@media(prefers-color-scheme:dark){:root{--bg:#0f1824;--card:#172334;--ink:#e6edf7;--mute:#93a2bb;--line:#26364d;--acc:#34c3ad;--acc2:#12312f;--warn:#fb923c}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.app{display:grid;grid-template-columns:230px 1fr;min-height:100vh}
nav{background:var(--ink);color:#fff;padding:20px 14px;display:flex;flex-direction:column;gap:4px}
@media(prefers-color-scheme:dark){nav{background:#0a111b}}
nav h1{font-size:20px;margin:0 8px 18px}
nav button{all:unset;cursor:pointer;padding:10px 12px;border-radius:8px;color:#cdd7e6}
nav button:hover{background:rgba(255,255,255,.08)}
nav button.on{background:var(--acc);color:#fff}
nav button:focus-visible,button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
.role{margin-top:auto;font-size:13px;color:#cdd7e6}
.role select{width:100%;margin-top:6px}
main{padding:28px;max-width:960px;width:100%}
h2{margin:0 0 4px;font-size:26px}
.sub{color:var(--mute);margin:0 0 20px}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:16px;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px}
.big{font-size:34px;font-weight:700}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600;font-size:14px}
.g{display:inline-block;min-width:28px;text-align:center;padding:1px 7px;margin:1px;border-radius:6px;font-weight:700;color:#fff}
.g6{background:#15803d}.g5{background:#65a30d}.g4{background:#ca8a04}.g3{background:#ea580c}.g2{background:#b91c1c}
.tag{font-size:13px;padding:2px 8px;border-radius:99px;background:var(--acc2);color:var(--acc)}
.tag.w{background:#fde8dc;color:var(--warn)}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
input,select,textarea,button.b{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink)}
button.b{background:var(--acc);color:#fff;border:0;cursor:pointer;font-weight:600}
nav select{background:#1d2e47;color:#fff;border-color:#34496a}
.msg{border-left:3px solid var(--acc);padding-left:12px;margin-bottom:12px}
.msg small{color:var(--mute)}
.today{background:var(--acc2)}
@media(max-width:720px){.app{grid-template-columns:1fr}nav{flex-direction:row;flex-wrap:wrap;padding:10px}nav h1{width:100%;margin:0 0 6px}.role{margin:0;width:100%}main{padding:16px}}
</style>
</head>
<body>
<div class="app">
  <nav aria-label="Основно меню">
    <h1>📘 Дневник</h1>
    <button data-p="home" class="on">Начало</button>
    <button data-p="sched">Програма</button>
    <button data-p="grades">Оценки</button>
    <button data-p="abs">Отсъствия</button>
    <button data-p="msgs">Съобщения</button>
    <div class="role">Влизане като
      <select id="role"><option value="s">Ученик – Иван Петров</option><option value="t">Учител</option></select>
    </div>
  </nav>
  <main id="v"></main>
</div>
<script>
const SUBJ=["Български език","Математика","Английски език","История","Физика","Биология","Информатика","Физическо"];
const DAYS=["Понеделник","Вторник","Сряда","Четвъртък","Петък"];
const SCHED=[[0,1,2,3,7],[1,4,0,5,6],[2,1,3,0,7],[4,6,1,2,5],[0,3,1,6,2]];
const HOURS=["08:00","08:55","09:50","10:55","11:50"];
const DEF={grades:{0:[6,5,6],1:[4,5,3,5],2:[6,6],3:[5,4],4:[3,4],5:[5,6],6:[6,6,6],7:[6]},
abs:[{d:"2026-11-24",s:1,t:"Неизвинено"},{d:"2026-11-26",s:4,t:"Извинено"},{d:"2026-12-01",s:0,t:"Извинено"}],
msgs:[{f:"Г-жа Димитрова (Математика)",d:"2026-12-02",x:"Контролно по функции в понеделник, 7 декември. Моля, повторете темите от параграф 14."},
{f:"Директор",d:"2026-11-30",x:"Коледният концерт ще бъде на 18 декември в 18:00 ч. в голямата зала."}]};
let S;try{S=JSON.parse(localStorage.getItem("dnevnik"))}catch(e){}
S=S||JSON.parse(JSON.stringify(DEF));
const save=()=>{try{localStorage.setItem("dnevnik",JSON.stringify(S))}catch(e){}};
const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0;
const gb=g=>`<span class="g g${g}">${g}</span>`;
const esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const all=()=>Object.values(S.grades).flat();
const bgd=d=>new Date(d).toLocaleDateString("bg-BG",{day:"numeric",month:"long"});
let page="home";
const isT=()=>document.getElementById("role").value==="t";

const pages={
home(){
  const wd=new Date().getDay(),di=wd>=1&&wd<=5?wd-1:0;
  const unex=S.abs.filter(a=>a.t==="Неизвинено").length;
  return `<h2>Здравей, ${isT()?"колега":"Иван"}!</h2><p class="sub">7 „Б“ клас · учебна година 2026/2027</p>
  <div class="grid">
   <div class="card"><div class="sub" style="margin:0">Среден успех</div><div class="big">${avg(all()).toFixed(2)}</div></div>
   <div class="card"><div class="sub" style="margin:0">Отсъствия</div><div class="big">${S.abs.length}</div><span class="tag${unex?" w":""}">${unex} неизвинени</span></div>
   <div class="card"><div class="sub" style="margin:0">Нови съобщения</div><div class="big">${S.msgs.length}</div></div>
  </div>
  <div class="card"><b>${DAYS[di]}</b>${wd>=1&&wd<=5?"":" (следваща учебна седмица)"}
   <table>${SCHED[di].map((s,i)=>`<tr><td style="width:70px">${HOURS[i]}</td><td>${SUBJ[s]}</td></tr>`).join("")}</table></div>`;},
sched(){
  return `<h2>Програма</h2><p class="sub">Седмичен разпис</p><div class="card" style="overflow-x:auto"><table>
  <tr><th>Час</th>${DAYS.map(d=>`<th>${d}</th>`).join("")}</tr>
  ${HOURS.map((h,i)=>`<tr><td>${i+1}. ${h}</td>${SCHED.map((d,j)=>`<td class="${j===(new Date().getDay()-1)?"today":""}">${SUBJ[d[i]]}</td>`).join("")}</tr>`).join("")}
  </table></div>`;},
grades(){
  const form=isT()?`<div class="card"><b>Нова оценка</b><div class="row" style="margin-top:8px">
   <select id="gs">${SUBJ.map((s,i)=>`<option value="${i}">${s}</option>`).join("")}</select>
   <select id="gv">${[6,5,4,3,2].map(g=>`<option>${g}</option>`).join("")}</select>
   <button class="b" id="addg">Запиши оценка</button></div></div>`:"";
  return `<h2>Оценки</h2><p class="sub">Първи срок</p>${form}<div class="card"><table>
  <tr><th>Предмет</th><th>Оценки</th><th>Среден</th></tr>
  ${SUBJ.map((s,i)=>{const g=S.grades[i]||[];return `<tr><td>${s}</td><td>${g.map(gb).join("")||"–"}</td><td>${g.length?avg(g).toFixed(2):"–"}</td></tr>`}).join("")}
  </table></div>`;},
abs(){
  const form=isT()?`<div class="card"><b>Нов запис</b><div class="row" style="margin-top:8px">
   <input type="date" id="ad" value="${new Date().toISOString().slice(0,10)}">
   <select id="as">${SUBJ.map((s,i)=>`<option value="${i}">${s}</option>`).join("")}</select>
   <select id="at"><option>Неизвинено</option><option>Извинено</option></select>
   <button class="b" id="adda">Запиши отсъствие</button></div></div>`:"";
  return `<h2>Отсъствия</h2><p class="sub">Общо ${S.abs.length}</p>${form}<div class="card">
  ${S.abs.length?`<table><tr><th>Дата</th><th>Час по</th><th>Статус</th></tr>${S.abs.map(a=>`<tr><td>${bgd(a.d)}</td><td>${SUBJ[a.s]}</td><td><span class="tag${a.t==="Неизвинено"?" w":""}">${a.t}</span></td></tr>`).join("")}</table>`:"Няма записани отсъствия."}</div>`;},
msgs(){
  const form=isT()?`<div class="card"><b>Ново съобщение до класа</b><div class="row" style="margin-top:8px">
   <textarea id="mx" rows="3" style="flex:1;min-width:220px" placeholder="Напишете съобщение"></textarea>
   <button class="b" id="addm">Изпрати</button></div></div>`:"";
  return `<h2>Съобщения</h2><p class="sub">От учители и администрация</p>${form}<div class="card">
  ${S.msgs.map(m=>`<div class="msg"><b>${esc(m.f)}</b> <small>${bgd(m.d)}</small><div>${esc(m.x)}</div></div>`).join("")}</div>`;}
};
function render(){
  document.getElementById("v").innerHTML=pages[page]();
  document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("on",b.dataset.p===page));
  const on=(id,fn)=>{const e=document.getElementById(id);if(e)e.onclick=fn};
  on("addg",()=>{const s=+gs.value;(S.grades[s]=S.grades[s]||[]).push(+gv.value);save();render()});
  on("adda",()=>{S.abs.unshift({d:ad.value,s:+as.value,t:at.value});save();render()});
  on("addm",()=>{const t=mx.value.trim();if(!t)return;S.msgs.unshift({f:"Учител",d:new Date().toISOString().slice(0,10),x:t});save();render()});
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>{page=b.dataset.p;render()});
document.getElementById("role").onchange=render;
render();
</script>
</body>
</html>

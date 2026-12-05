#!/usr/bin/env python3
"""Generic city audio-guide page builder.
Usage: build_guide.py config.json out_dir
Config: title, subtitle, facts [[value,label]], warn (text), full_audio [[label,file]], route_desc,
tips [text], end_label, stops [{t,id,title,note,q,leg,limit,limit_note,img,img_credit,short,long,vlog}].
Audio expected at audio/{id}-{short|long|vlog}.mp3 next to index.html.
"""
import json, sys, html
from urllib.parse import quote

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
E = html.escape

def maps(q):
    return "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=" + quote(q)

def mins(t):
    h, m = t.split(":"); return int(h) * 60 + int(m)

def stop_html(i, s):
    fig = ""
    if s.get("img"):
        fig = (f'<figure class="ph"><button class="zoom" data-src="{E(s["img"])}" aria-label="Розгорнути фото: {E(s["title"])}">'
               f'<img src="{E(s["img"])}" alt="{E(s["title"])}" loading="lazy"></button>'
               f'<figcaption>Натисни, щоб розгорнути · <a href="{E(s.get("img_credit",""))}">джерело фото</a></figcaption></figure>')
    players = ""
    for kind, label, cls in (("short", "Коротко", ""), ("long", "Детально", ""), ("vlog", "Для влогу", " vl")):
        if s.get(kind):
            players += f'<div class="pl{cls}"><span>{label}</span><audio controls preload="none" src="audio/{s["id"]}-{kind}.mp3"></audio></div>'
    vt = f'<details class="vt"><summary>Текст для влогу</summary><p>{E(s["vlog"])}</p></details>' if s.get("vlog") else ""
    lt = ""
    if s.get("long"):
        lt = '<details><summary>Читати детальний текст</summary>' + "".join(f"<p>{E(p)}</p>" for p in s["long"].split("\n\n")) + "</details>"
    leg = f'<span class="leg">→ {E(s["leg"])}</span>' if s.get("leg") else ""
    lim = f' data-limit="{mins(s["limit"])}" data-lnote="{E(s.get("limit_note",""))}"' if s.get("limit") else ""
    return (f'<li class="stop" data-i="{i}" data-base="{mins(s["t"])}"{lim}><div class="tm"><time>{s["t"]}</time>'
            f'<button class="here" data-i="{i}">Я тут</button></div><div class="body">'
            f'<h3>{E(s["title"])}</h3><p class="note">{E(s.get("note",""))}</p><p class="lim" hidden></p>{fig}{players}{vt}{lt}'
            f'<p class="links"><a href="{maps(s["q"])}">Маршрут у Google Maps</a>{leg}</p></div></li>')

facts = "".join(f'<div><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l in cfg.get("facts", []))
full = "".join(f'<div class="pl"><span>{E(l)}</span><audio controls preload="none" src="{E(f)}"></audio></div>' for l, f in cfg.get("full_audio", []))
tips = "".join(f"<li>{E(t)}</li>" for t in cfg.get("tips", []))
stops = "".join(stop_html(i, s) for i, s in enumerate(cfg["stops"]))
speeds = "".join(f'<button data-r="{r}" aria-pressed="false">{r}×</button>' for r in ["1", "1.25", "1.35", "1.5", "1.75", "2"])
paces = "".join(f'<button data-p="{p}" aria-pressed="false">{l}</button>' for p, l in [("0.75", "Швидко"), ("1", "Звичайно"), ("1.25", "Повільно"), ("1.5", "З компанією")])
key = "guide:" + cfg["title"]

page = f'''<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(cfg["title"])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;800&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE: practical pocket guide, quick to scan while walking
   IDEA: a pocket itinerary whose clock re-plans itself to your pace
   PICTURE: the city's own photos per stop, tap to enlarge
   COLOUR and TYPE: {E(cfg.get("palette_note","harbour teal, brick red"))}; Archivo + Inter
   LAYOUT: one column, sticky controls, big hanging times */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0f1a20);--ink:light-dark(#14202b,#e9eef0);--mut:light-dark(#4d5b66,#a9b7bf);--line:light-dark(#e3e7ea,#24343d);--red:light-dark(#b8362a,#ff8a74);--teal:light-dark({cfg.get("accent","#1f5f63")},#7cc7c2);--card:light-dark(#f4f7f8,#16252d);--ok:light-dark(#1d6b3a,#7bd69a)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}}
.hero{{background:{cfg.get("hero_bg","#12303a")};color:#f3f6f7;padding:24px max(5vw,16px) 22px}}
.hero h1{{font:800 clamp(30px,6vw,48px)/1.05 Archivo,sans-serif;margin:0 0 8px;text-wrap:balance}}
.hero p{{margin:0;color:#d5e0e4;max-width:62ch}}
.ctl{{background:var(--card);border-bottom:1px solid var(--line);padding:6px max(4vw,12px)}}.finbar{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:6px max(4vw,12px)}}
.row{{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin:3px 0}}.row b{{font-size:13px;width:5.6em}}
.row button{{min-height:38px;padding:0 9px;border-radius:20px;border:2px solid var(--teal);background:transparent;color:var(--ink);font:600 14px Inter,sans-serif;cursor:pointer}}
.row button[aria-pressed=true]{{background:var(--teal);color:var(--bg)}}
#fin{{font-size:14px;color:var(--mut);margin:2px 0 0}}#fin b{{color:var(--ink)}}
.wrap{{max-width:760px;margin:0 auto;padding:0 max(4vw,16px) 48px}}
.facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:20px 0}}
.facts div{{background:var(--card);border-radius:12px;padding:12px 14px}}.facts b{{display:block;font:800 22px/1.1 Archivo,sans-serif;white-space:nowrap}}.facts span{{color:var(--mut);font-size:14px}}
.warn{{border-left:4px solid var(--red);padding:10px 14px;background:var(--card);border-radius:0 12px 12px 0;margin:16px 0}}
.full{{background:var(--card);border-radius:14px;padding:14px 16px;margin:16px 0}}.full h2{{font:800 20px Archivo,sans-serif;margin:0 0 8px}}
.desc{{color:var(--mut);margin:4px 0 12px}}
ol{{list-style:none;margin:0;padding:0}}
.stop{{display:grid;grid-template-columns:4.6em minmax(0,1fr);gap:12px;padding:18px 0;border-top:1px solid var(--line)}}
.stop.done{{opacity:.45}}.stop.cur{{background:linear-gradient(90deg,var(--card),transparent);}}
.tm time{{display:block;font:800 22px/1.2 Archivo,sans-serif;color:var(--red);white-space:nowrap}}
.tm time.shift{{color:var(--teal)}}
.here{{margin-top:6px;min-height:36px;padding:0 10px;border-radius:18px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 13px Inter,sans-serif;cursor:pointer}}
.stop h3{{font:800 20px/1.2 Archivo,sans-serif;margin:0 0 4px}}.note{{margin:0 0 10px;color:var(--mut)}}
.lim{{margin:-4px 0 10px;font-weight:600;font-size:14px}}.lim.bad{{color:var(--red)}}.lim.good{{color:var(--ok)}}
.pl{{display:grid;grid-template-columns:5.5em minmax(0,1fr);align-items:center;gap:8px;margin:4px 0}}.pl span{{font-weight:600;font-size:14px;color:var(--mut)}}
.vl span,.vt summary{{color:var(--red)}}.vt p{{font-size:18px;line-height:1.6}}
audio{{width:100%;height:44px}}
details{{margin-top:8px}}summary{{cursor:pointer;color:var(--teal);font-weight:600;min-height:32px}}details p{{margin:6px 0 0}}
.links{{margin:10px 0 0;display:flex;flex-wrap:wrap;gap:6px 14px;font-size:15px}}.links a{{color:var(--teal);font-weight:600}}.leg{{color:var(--mut)}}
.ph{{margin:0 0 12px}}.zoom{{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;border-radius:12px;overflow:hidden}}
.ph img{{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}}.ph figcaption{{font-size:13px;color:var(--mut);margin-top:4px}}.ph figcaption a{{color:var(--mut)}}
#lb{{position:fixed;inset:0;background:rgba(5,12,16,.94);display:flex;align-items:center;justify-content:center;z-index:9;padding:12px}}#lb img{{max-width:100%;max-height:100%;object-fit:contain;border-radius:6px}}
#lb button{{position:absolute;top:10px;right:10px;width:48px;height:48px;border-radius:24px;border:0;background:#fff;color:#111;font:700 22px Inter,sans-serif;cursor:pointer}}
h2.sec{{font:800 26px/1.1 Archivo,sans-serif;margin:32px 0 8px}}ul.tips li{{margin:4px 0}}
button:focus-visible,a:focus-visible,summary:focus-visible{{outline:3px solid var(--red);outline-offset:2px}}
[hidden]{{display:none!important}}
@media(max-width:420px){{.pl{{grid-template-columns:minmax(0,1fr)}}.row b{{width:100%}}}}
</style></head><body>
<header class="hero"><h1>{E(cfg["title"])}</h1><p>{E(cfg.get("subtitle",""))}</p></header>
<div class="ctl">
<div class="row" role="group" aria-label="Швидкість голосу"><b>Голос</b>{speeds}</div>
<div class="row" role="group" aria-label="Мій темп"><b>Мій темп</b>{paces}<button id="reset">Скинути</button></div>
</div>
<div class="finbar"><p id="fin"></p></div>
<main class="wrap">
<div class="facts">{facts}</div>
{f'<p class="warn">{E(cfg["warn"])}</p>' if cfg.get("warn") else ""}
<section class="full"><h2>Увесь маршрут одним файлом</h2>{full}<p class="desc">{E(cfg.get("full_desc",""))}</p></section>
<p class="desc">{E(cfg.get("route_desc",""))} Натисни «Я тут» на точці, де ти зараз, — решта розкладу перерахується від поточного часу з урахуванням твого темпу.</p>
<ol id="list">{stops}</ol>
<h2 class="sec">Що варто знати</h2><ul class="tips">{tips}</ul>
</main>
<div id="lb" hidden role="dialog" aria-label="Фото"><img alt=""><button aria-label="Закрити">×</button></div>
<script>{{
const KEY={json.dumps(key)}, END={json.dumps(cfg.get("end_label","фініш"))};
const st=(()=>{{try{{return JSON.parse(localStorage.getItem(KEY))||{{}}}}catch(e){{return {{}}}}}})();
const save=()=>{{try{{localStorage.setItem(KEY,JSON.stringify(st))}}catch(e){{}}}};
st.rate=st.rate||1.25; st.pace=st.pace||1;
const items=[...document.querySelectorAll(".stop")];
const fmt=m=>{{m=Math.round(m);m=((m%1440)+1440)%1440;return String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0")}};
function plan(){{
  const a=st.anchor||{{i:0,m:+items[0].dataset.base}};
  const b0=+items[a.i].dataset.base; let last=0;
  items.forEach((li,i)=>{{
    const base=+li.dataset.base, t=li.querySelector("time"), lim=li.querySelector(".lim");
    li.classList.toggle("done",i<a.i); li.classList.toggle("cur",i===a.i&&!!st.anchor);
    const m=i<a.i?base:a.m+(base-b0)*st.pace; last=m;
    t.textContent=fmt(m); t.classList.toggle("shift",Math.round(m)!==base);
    if(li.dataset.limit&&i>=a.i){{const d=+li.dataset.limit-m;lim.hidden=false;
      lim.className="lim "+(d<0?"bad":"good");
      lim.textContent=d<0?"⚠ Не встигаєш на "+Math.round(-d)+" хв: "+li.dataset.lnote:"✓ Запас "+Math.round(d)+" хв: "+li.dataset.lnote}}else lim.hidden=true;
  }});
  document.getElementById("fin").innerHTML="Темп ×"+st.pace+" · "+END+": <b>"+fmt(last)+"</b>"+(st.anchor?" · відлік від «Я тут» о "+fmt(st.anchor.m):"");
  for(const b of document.querySelectorAll("[data-p]"))b.setAttribute("aria-pressed",+b.dataset.p===st.pace);
}}
for(const b of document.querySelectorAll(".here"))b.addEventListener("click",()=>{{const d=new Date();st.anchor={{i:+b.dataset.i,m:d.getHours()*60+d.getMinutes()}};save();plan()}});
for(const b of document.querySelectorAll("[data-p]"))b.addEventListener("click",()=>{{st.pace=+b.dataset.p;save();plan()}});
document.getElementById("reset").addEventListener("click",()=>{{delete st.anchor;st.pace=1;save();plan()}});
const setRate=r=>{{st.rate=r;save();for(const a of document.querySelectorAll("audio")){{a.defaultPlaybackRate=r;a.playbackRate=r}}for(const b of document.querySelectorAll("[data-r]"))b.setAttribute("aria-pressed",+b.dataset.r===r)}};
for(const b of document.querySelectorAll("[data-r]"))b.addEventListener("click",()=>setRate(+b.dataset.r));
document.addEventListener("play",e=>{{e.target.playbackRate=st.rate;for(const a of document.querySelectorAll("audio"))if(a!==e.target)a.pause()}},true);
document.addEventListener("loadedmetadata",e=>{{if(e.target.tagName==="AUDIO")e.target.playbackRate=st.rate}},true);
const lb=document.getElementById("lb"),lbi=lb.querySelector("img");
for(const b of document.querySelectorAll(".zoom"))b.addEventListener("click",()=>{{lbi.src=b.dataset.src;lb.hidden=false;lb.querySelector("button").focus()}});
lb.addEventListener("click",()=>{{lb.hidden=true}});document.addEventListener("keydown",e=>{{if(e.key==="Escape")lb.hidden=true}});
setRate(st.rate);plan();
}}</script></body></html>'''
import os
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w").write(page)
print("ok", len(page))

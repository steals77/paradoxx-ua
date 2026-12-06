#!/usr/bin/env python3
"""Generic city audio-guide page builder.
Usage: build_guide.py config.json out_dir
Config: title, out_name (default index.html), tabs [[label,href]] (weather/variant tabs linking sibling pages), subtitle, facts [[value,label]], warn (text), full_audio [[label,file]], route_desc,
tips [text], end_label, stops [{t,id,title,note,q,leg,limit,limit_note,img,img_credit,short,long,vlog}].
Audio expected at audio/{id}-{short|long|vlog}.mp3 next to index.html.
"""
import json, sys, html
from urllib.parse import quote

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
E = html.escape

def maps(q, via=()):
    u = "https://www.google.com/maps/dir/?api=1&travelmode=walking&destination=" + quote(q)
    if via: u += "&waypoints=" + quote("|".join(v[1] for v in via))
    return u

def mins(t):
    h, m = t.split(":"); return int(h) * 60 + int(m)

import re as _re
def walk_min(s):
    if "walk" in s: return int(s["walk"])
    n = _re.findall(r"(\d+)\s*хв", s.get("leg", ""))
    return int(n[-1]) if n else 0

def stop_html(i, s, nxt=None):
    fig = ""
    if s.get("img"):
        g = [[s["img"], s.get("img_cap", s["title"]), s.get("img_credit", "")]] + [list(x) for x in s.get("gallery", [])]
        gj = E(json.dumps(g, ensure_ascii=False))
        badge = f'<span class="cnt">1 / {len(g)} · гортай</span>' if len(g) > 1 else ""
        thumbs = ""
        if len(g) > 1:
            thumbs = '<div class="th">' + "".join(
                f'<button class="zoom" data-g="{gj}" data-k="{k}" aria-label="{E(x[1])}"><img src="{E(x[0])}" alt="" loading="lazy"></button>'
                for k, x in enumerate(g) if k) + '</div>'
        fig = (f'<figure class="ph"><button class="zoom main" data-g="{gj}" data-k="0" aria-label="Розгорнути фото: {E(s["title"])}">'
               f'<img src="{E(s["img"])}" alt="{E(s["title"])}" loading="lazy">{badge}</button>{thumbs}'
               f'<figcaption>Натисни на фото — відкриється галерея з підписами</figcaption></figure>')
    players = ""
    for kind, label, cls in (("short", "Коротко", ""), ("long", "Детально", ""), ("vlog", "Для влогу", " vl")):
        if s.get(kind):
            players += f'<div class="pl{cls}"><span>{label}</span><audio controls preload="none" src="audio/{s["id"]}-{kind}.mp3"></audio></div>'
    vt = f'<details class="vt"><summary>Текст для влогу</summary><p>{E(s["vlog"])}</p></details>' if s.get("vlog") else ""
    lt = ""
    if s.get("long"):
        lt = '<details><summary>Читати детальний текст</summary>' + "".join(f"<p>{E(p)}</p>" for p in s["long"].split("\n\n")) + "</details>"
    leg = f'<span class="leg">До наступної: {E(s["leg"])}</span>' if s.get("leg") else ""
    lim = f' data-limit="{mins(s["limit"])}" data-lnote="{E(s.get("limit_note",""))}"' if s.get("limit") else ""
    via = s.get("via", [])
    vh = ""
    if via:
        vh = '<div class="via"><b>↪ Сюди йди через:</b><ul>' + "".join(
            f'<li><b>{E(v[0])}</b> — {E(v[2])}</li>' for v in via) + '</ul></div>'
    stay = max(0, mins(nxt["t"]) - mins(s["t"]) - walk_min(s)) if nxt else 0
    nb = f'<button class="next" data-n="{i+1}">Далі: {E(nxt["title"])} ↓</button>' if nxt else ""
    sub = f'<span class="sub">{E(s["leg"])}</span>' if s.get("leg") else ""
    return (f'<li class="stop" id="s{i}" data-i="{i}" data-base="{mins(s["t"])}" data-stay="{stay}"{lim}><div class="tm"><small class="tl">прихід</small><time>{s["t"]}</time><small class="dep"></small>'
            f'<button class="here" data-i="{i}">Я тут</button><button class="skp" data-i="{i}" aria-pressed="false">Пропустити</button></div><div class="body">'
            f'<button class="hd" data-i="{i}" aria-expanded="false" aria-controls="d{i}"><h3>{E(s["title"])}</h3>{sub}<span class="chev" aria-hidden="true">▾</span></button>'
            f'<p class="lim" hidden></p><div class="det" id="d{i}"><p class="note">{E(s.get("note",""))}</p>{vh}{fig}{players}{vt}{lt}'
            f'<p class="links"><a href="{maps(s["q"], via)}">{"Як дійти сюди — Google Maps (через проміжні точки)" if via else "Як дійти сюди — Google Maps"}</a>{leg}<span class="dst"></span></p>{nb}</div></div></li>')

facts = "".join(f'<div><b>{E(v)}</b><span>{E(l)}</span></div>' for v, l in cfg.get("facts", []))
tabs = ""
if cfg.get("tabs"):
    cur = cfg.get("out_name", "index.html")
    tabs = '<nav class="tabs">' + "".join((f'<b aria-current="page">{E(l)}</b>' if h == cur else f'<a href="{E(h)}">{E(l)}</a>') for l, h in cfg["tabs"]) + "</nav>"
full = "".join(f'<div class="pl"><span>{E(l)}</span><audio controls preload="none" src="{E(f)}"></audio></div>' for l, f in cfg.get("full_audio", []))
info = "".join(
    f'<details class="info"><summary>{E(sec["title"])}</summary><ul>' + "".join(f"<li>{E(t)}</li>" for t in sec["items"]) + "</ul></details>"
    for sec in cfg.get("info", []))
tips = "".join(f"<li>{E(t)}</li>" for t in cfg.get("tips", []))
_st = cfg["stops"]
stops = "".join(stop_html(i, s, _st[i+1] if i+1 < len(_st) else None) for i, s in enumerate(_st))
speeds = "".join(f'<button data-r="{r}" aria-pressed="false">{r}×</button>' for r in ["1", "1.25", "1.5", "1.75", "2"])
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
.tabs{{display:flex;gap:8px;padding:10px 16px 0;max-width:760px;margin:0 auto}}.tabs a,.tabs b{{flex:1;text-align:center;padding:10px;border-radius:12px;font-weight:700;text-decoration:none}}.tabs a{{background:var(--card);color:var(--ink)}}.tabs b{{background:var(--teal);color:#fff}}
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
.ph img{{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}}.zoom.main{{position:relative}}.cnt{{position:absolute;right:8px;bottom:8px;background:rgba(0,0,0,.65);color:#fff;font-size:12px;padding:3px 8px;border-radius:10px}}.th{{display:flex;gap:6px;overflow-x:auto;margin-top:6px}}.th .zoom{{flex:0 0 auto;width:84px;border-radius:8px}}.th img{{width:84px;height:60px;object-fit:cover;display:block}}.ph figcaption{{font-size:13px;color:var(--mut);margin-top:4px}}.ph figcaption a{{color:var(--mut)}}
#lb{{position:fixed;inset:0;background:rgba(5,12,16,.95);display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:9;padding:56px 8px 8px}}#lb img{{max-width:100%;max-height:calc(100% - 90px);object-fit:contain;border-radius:6px}}#lb .cap{{color:#fff;font-size:15px;line-height:1.35;text-align:center;margin-top:10px;max-width:640px}}#lb .cap a{{color:#9cc;font-size:12px}}#lb .n{{position:absolute;top:22px;left:16px;color:#fff;font-size:14px}}
#lb .pv,#lb .nx{{top:45%!important;background:rgba(255,255,255,.85)!important}}#lb .pv{{left:6px;right:auto!important}}#lb .nx{{right:6px}}#lb button{{position:absolute;top:10px;right:10px;width:48px;height:48px;border-radius:24px;border:0;background:#fff;color:#111;font:700 22px Inter,sans-serif;cursor:pointer}}
.via{{background:var(--card);color:var(--ink);border-left:4px solid var(--teal);border-radius:8px;padding:8px 10px;margin:0 0 10px;font-size:15px}}.via ul{{margin:4px 0 0;padding-left:18px}}.via li{{margin:2px 0}}
.infos{{margin:14px 0}}details.info{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 14px;margin:8px 0}}details.info summary{{font-weight:700;cursor:pointer;font-size:17px}}details.info ul{{padding-left:18px;margin:8px 0 0}}details.info li{{margin:6px 0;line-height:1.45}}
.hd{{display:block;width:100%;text-align:left;background:none;border:0;padding:0 26px 0 0;margin:0 0 4px;color:var(--ink);font:inherit;cursor:pointer;position:relative}}.hd h3{{margin:0}}.sub{{display:block;color:var(--mut);font-size:14px;margin-top:2px}}.chev{{position:absolute;right:0;top:0;font-size:20px;color:var(--teal);transition:transform .2s}}
.stop.open .chev{{transform:rotate(180deg)}}.stop.open .sub{{display:none}}.stop:not(.open) .det{{display:none}}.stop:not(.open){{padding:12px 0}}.stop:not(.open) .tm time{{font-size:19px}}.stop{{scroll-margin-top:96px}}.det{{margin-top:6px}}
.tl{{display:block;font-size:11px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em}}.dep{{display:block;font-size:12px;color:var(--mut);white-space:nowrap}}
.skp{{margin-top:6px;min-height:32px;padding:0 8px;border-radius:16px;border:1px dashed var(--line);background:none;color:var(--mut);font:600 12px Inter,sans-serif;cursor:pointer}}
.stop.skip .hd h3{{text-decoration:line-through;color:var(--mut)}}.stop.skip time{{text-decoration:line-through;opacity:.5}}.stop.skip .here{{display:none}}.stop.skip .skp{{border-style:solid;color:var(--teal);border-color:var(--teal)}}
.dst{{color:var(--mut)}}.dst:not(:empty)::before{{content:"· "}}
.legend{{background:var(--card);border-radius:12px;padding:10px 14px;margin:0 0 12px;font-size:14px;color:var(--mut)}}.legend b{{color:var(--ink)}}
.stop.done .hd h3::before{{content:"✓ ";color:var(--ok)}}
.next{{display:block;width:100%;margin-top:14px;min-height:46px;border-radius:12px;border:2px solid var(--teal);background:transparent;color:var(--teal);font:700 15px Inter,sans-serif;cursor:pointer;text-align:left;padding:0 14px}}
.nav{{display:flex;gap:6px;margin-top:5px}}.nav button{{flex:1;min-height:38px;border-radius:12px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:600 14px Inter,sans-serif;cursor:pointer;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0 8px}}#goCur{{flex:1.6;border-color:var(--teal)}}
#fin{{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:center}}#rst2{{border:1px solid var(--line);background:var(--card);border-radius:14px;padding:3px 10px;font:600 13px Inter,sans-serif;color:var(--ink);cursor:pointer}}
h2.sec{{font:800 26px/1.1 Archivo,sans-serif;margin:32px 0 8px}}ul.tips li{{margin:4px 0}}
button:focus-visible,a:focus-visible,summary:focus-visible{{outline:3px solid var(--red);outline-offset:2px}}
[hidden]{{display:none!important}}
@media(max-width:420px){{.pl{{grid-template-columns:minmax(0,1fr)}}.row b{{width:100%}}}}
</style></head><body>
<header class="hero"><h1>{E(cfg["title"])}</h1><p>{E(cfg.get("subtitle",""))}</p></header>
{tabs}
<div class="ctl">
<div class="row" role="group" aria-label="Швидкість голосу"><b>Голос</b>{speeds}</div>
<div class="row" role="group" aria-label="Мій темп"><b>Мій темп</b>{paces}<button id="reset">↺ Як було спочатку</button></div>
</div>
<div class="finbar"><p id="fin"></p><div class="nav"><button id="goCur">📍 <span>Де я зараз</span></button><button id="allT" aria-pressed="false">☰ Розгорнути всі</button></div></div>
<main class="wrap">
<div class="facts">{facts}</div>
{f'<p class="warn">{E(cfg["warn"])}</p>' if cfg.get("warn") else ""}
<section class="infos">{info}</section>
{f'<section class="full"><h2>Увесь маршрут одним файлом</h2>{full}<p class="desc">{E(cfg.get("full_desc",""))}</p></section>' if full else ""}
<p class="desc">{E(cfg.get("route_desc",""))} </p>
<div class="legend"><b>Як читати:</b> великий час — <b>коли ти приходиш</b> на точку; «вихід ≈» — коли йти далі. «Як дійти сюди — Google Maps» веде <b>до цієї точки від того місця, де ти зараз</b>. «Я тут» — перерахувати розклад від поточного часу. «Пропустити» — точка випадає, решта розкладу зсувається раніше.</div>
<ol id="list">{stops}</ol>
<h2 class="sec">Що варто знати</h2><ul class="tips">{tips}</ul>
</main>
<div id="lb" hidden role="dialog" aria-label="Фото"><span class="n"></span><img alt=""><p class="cap"></p><button class="x" aria-label="Закрити">×</button><button class="pv" aria-label="Попереднє">‹</button><button class="nx" aria-label="Наступне">›</button></div>
<script>{{
const D={json.dumps(cfg.get("dmat"))},KEY={json.dumps(key)}, END={json.dumps(cfg.get("end_label","фініш"))};
const st=(()=>{{try{{return JSON.parse(localStorage.getItem(KEY))||{{}}}}catch(e){{return {{}}}}}})();
const save=()=>{{try{{localStorage.setItem(KEY,JSON.stringify(st))}}catch(e){{}}}};
st.rate=[1,1.25,1.5,1.75,2].includes(st.rate)?st.rate:1.25; st.pace=st.pace||1;
const items=[...document.querySelectorAll(".stop")];
const fmt=m=>{{m=Math.round(m);m=((m%1440)+1440)%1440;return String(Math.floor(m/60)).padStart(2,"0")+":"+String(m%60).padStart(2,"0")}};
let PM=[];
const nowM=()=>{{const d=new Date();return d.getHours()*60+d.getMinutes()}};
const focusIdx=()=>{{if(st.anchor)return st.anchor.i;const n=nowM(),SK=st.skip||[];let f=0;PM.forEach((m,i)=>{{if(m<=n&&!SK.includes(i))f=i}});return f}};
const nextOk=i=>{{const SK=st.skip||[];while(i<items.length-1&&SK.includes(i))i++;return i}};
function applyOpen(){{const f=focusIdx(),o=st.open||[f];items.forEach((li,i)=>{{const on=o.includes(i);li.classList.toggle("open",on);li.querySelector(".hd").setAttribute("aria-expanded",on)}});
  const all=o.length===items.length,ab=document.getElementById("allT");ab.textContent=all?"☰ Згорнути всі":"☰ Розгорнути всі";ab.setAttribute("aria-pressed",all);
  document.querySelector("#goCur span").textContent=(st.anchor?"Я тут: ":"Зараз за планом: ")+items[f].querySelector("h3").textContent}}
const toStop=(i,sm)=>{{const y=items[i].getBoundingClientRect().top+scrollY-document.querySelector(".finbar").offsetHeight-6;scrollTo({{top:y,behavior:sm?"smooth":"auto"}})}};
const jump=(i,only)=>{{if(only||!st.open)st.open=[i];else if(!st.open.includes(i))st.open.push(i);save();applyOpen();requestAnimationFrame(()=>toStop(i,true))}};
function plan(){{
  const a=st.anchor||{{i:0,m:+items[0].dataset.base}};PM=[];
  const b0=+items[a.i].dataset.base; let last=0,cut=0;const SK=st.skip||[];
  items.forEach((li,i)=>{{
    const base=+li.dataset.base, t=li.querySelector("time"), lim=li.querySelector(".lim"), dep=li.querySelector(".dep"), sk=SK.includes(i);
    li.classList.toggle("done",i<a.i); li.classList.toggle("cur",i===a.i&&!!st.anchor); li.classList.toggle("skip",sk);
    li.querySelector(".skp").textContent=sk?"↩ Повернути":"Пропустити"; li.querySelector(".skp").setAttribute("aria-pressed",sk);
    const m=i<a.i?base:a.m+(base-b0)*st.pace-cut; PM[i]=m; if(!sk)last=m;
    const stay=+li.dataset.stay*(i<a.i?1:st.pace);
    if(sk&&i>=a.i)cut+=stay;
    t.textContent=fmt(m); t.classList.toggle("shift",Math.round(m)!==base);
    dep.textContent=(!sk&&i<items.length-1)?"вихід ≈ "+fmt(m+stay):"";
    if(li.dataset.limit&&i>=a.i&&!sk){{const d=+li.dataset.limit-m;lim.hidden=false;
      lim.className="lim "+(d<0?"bad":"good");
      lim.textContent=d<0?"⚠ Не встигаєш на "+Math.round(-d)+" хв: "+li.dataset.lnote:"✓ Запас "+Math.round(d)+" хв: "+li.dataset.lnote}}else lim.hidden=true;
  }});
  let km="";if(D){{const ok=items.map((_,i)=>i).filter(i=>!SK.includes(i));let tot=0,rem=0;
    ok.forEach((i,k)=>{{const n=ok[k+1];const d=n===undefined?0:D[i][n];tot+=d;if(i>=a.i)rem+=d;const el=items[i].querySelector(".dst");el.textContent=d?"≈ "+(d<1000?Math.round(d/10)*10+" м":(d/1000).toFixed(1).replace(".",",")+" км"):""}});
    SK.forEach(i=>items[i].querySelector(".dst").textContent="");
    const f=x=>(x/1000).toFixed(1).replace(".",",");km=" · пішки <b>≈ "+f(tot)+" км</b>"+(st.anchor?" (лишилось ≈ "+f(rem)+")":"")}}
  document.getElementById("fin").innerHTML="<span>Темп ×"+st.pace+" · "+END+": <b>"+fmt(last)+"</b>"+km+((st.skip||[]).length?" · пропущено: "+st.skip.length:"")+(st.anchor?" · відлік від «Я тут» о "+fmt(st.anchor.m):"")+"</span>"+((st.anchor||st.pace!=1||(st.skip||[]).length)?'<button id="rst2">↺ Як було спочатку</button>':"");
  const r2=document.getElementById("rst2");if(r2)r2.onclick=()=>{{delete st.anchor;delete st.open;delete st.skip;st.pace=1;save();plan();applyOpen()}};
  for(const b of document.querySelectorAll("[data-p]"))b.setAttribute("aria-pressed",+b.dataset.p===st.pace);
}}
for(const b of document.querySelectorAll(".here"))b.addEventListener("click",()=>{{const d=new Date();st.anchor={{i:+b.dataset.i,m:d.getHours()*60+d.getMinutes()}};st.open=[+b.dataset.i];save();plan();applyOpen()}});
for(const b of document.querySelectorAll(".hd"))b.addEventListener("click",()=>{{const i=+b.dataset.i;st.open=st.open||[focusIdx()];st.open=st.open.includes(i)?st.open.filter(x=>x!==i):[...st.open,i];save();applyOpen()}});
for(const b of document.querySelectorAll(".next"))b.addEventListener("click",()=>jump(nextOk(+b.dataset.n),true));
for(const b of document.querySelectorAll(".skp"))b.addEventListener("click",()=>{{const i=+b.dataset.i;st.skip=st.skip||[];const was=st.skip.includes(i);st.skip=was?st.skip.filter(x=>x!==i):[...st.skip,i];
  if(!was&&st.open&&st.open.includes(i)){{st.open=st.open.filter(x=>x!==i);const n=nextOk(i+1);if(!st.open.includes(n))st.open.push(n)}}save();plan();applyOpen()}});
document.getElementById("goCur").addEventListener("click",()=>jump(focusIdx(),true));
document.getElementById("allT").addEventListener("click",()=>{{const all=(st.open||[]).length===items.length;st.open=all?[focusIdx()]:items.map((_,i)=>i);save();applyOpen()}});
for(const b of document.querySelectorAll("[data-p]"))b.addEventListener("click",()=>{{st.pace=+b.dataset.p;save();plan()}});
document.getElementById("reset").addEventListener("click",()=>{{delete st.anchor;delete st.open;delete st.skip;st.pace=1;save();plan();applyOpen()}});
const setRate=r=>{{st.rate=r;save();for(const a of document.querySelectorAll("audio")){{a.defaultPlaybackRate=r;a.playbackRate=r}}for(const b of document.querySelectorAll("[data-r]"))b.setAttribute("aria-pressed",+b.dataset.r===r)}};
for(const b of document.querySelectorAll("[data-r]"))b.addEventListener("click",()=>setRate(+b.dataset.r));
document.addEventListener("play",e=>{{e.target.playbackRate=st.rate;for(const a of document.querySelectorAll("audio"))if(a!==e.target)a.pause()}},true);
document.addEventListener("loadedmetadata",e=>{{if(e.target.tagName==="AUDIO")e.target.playbackRate=st.rate}},true);
const lb=document.getElementById("lb"),lbi=lb.querySelector("img"),cap=lb.querySelector(".cap"),cn=lb.querySelector(".n");let G=[],K=0;
const show=()=>{{const x=G[K];lbi.src=x[0];cap.textContent=x[1]||"";if(x[2]){{const a=document.createElement("a");a.href=x[2];a.textContent=" · джерело";a.target="_blank";cap.append(a)}}cn.textContent=G.length>1?(K+1)+" / "+G.length:"";lb.querySelector(".pv").hidden=lb.querySelector(".nx").hidden=G.length<2}};
const go=d=>{{K=(K+d+G.length)%G.length;show()}};
for(const b of document.querySelectorAll(".zoom"))b.addEventListener("click",()=>{{G=JSON.parse(b.dataset.g);K=+b.dataset.k;show();lb.hidden=false;lb.querySelector(".x").focus()}});
lb.querySelector(".x").addEventListener("click",()=>{{lb.hidden=true}});
lb.querySelector(".pv").addEventListener("click",e=>{{e.stopPropagation();go(-1)}});lb.querySelector(".nx").addEventListener("click",e=>{{e.stopPropagation();go(1)}});
lbi.addEventListener("click",e=>{{e.stopPropagation();go(1)}});cap.addEventListener("click",e=>e.stopPropagation());
lb.addEventListener("click",()=>{{lb.hidden=true}});
let sx=null;lb.addEventListener("touchstart",e=>{{sx=e.touches[0].clientX}},{{passive:true}});lb.addEventListener("touchend",e=>{{if(sx===null)return;const dx=e.changedTouches[0].clientX-sx;sx=null;if(Math.abs(dx)>40)go(dx<0?1:-1)}});
document.addEventListener("keydown",e=>{{if(lb.hidden)return;if(e.key==="Escape")lb.hidden=true;if(e.key==="ArrowRight")go(1);if(e.key==="ArrowLeft")go(-1)}});
setRate(st.rate);plan();applyOpen();
if(st.anchor||focusIdx()>0)setTimeout(()=>toStop(focusIdx(),false),150);
}}</script></body></html>'''
import os
os.makedirs(out, exist_ok=True)
open(os.path.join(out, cfg.get("out_name", "index.html")), "w").write(page)
print("ok", len(page))

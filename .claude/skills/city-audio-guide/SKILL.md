---
name: city-audio-guide
description: Build a walking city tour as a phone page with Ukrainian audio guide tracks (short, detailed, first-person vlog), photos, Google Maps links and a pace control. Use when the user is going to a city (layover, day trip, "склади маршрут", "екскурсія", "аудіогід") and wants a route.
---

# City audio-guide (owner's format)

The owner liked this format in Copenhagen (Dec 2026) and asked to reuse it for every city trip.

## What the owner wants
- Language: Ukrainian (the owner writes in Russian; answer in Ukrainian). Verified facts only; say when a time or price is unconfirmed.
- Walking route with optional public transport. Lunch is often in an airport lounge: ask or check.
- Every stop has three audio tracks:
  - **short** (~30–40 s): what it is, one striking fact, where to go next;
  - **long** (2–4 min): history, interesting details, practical tips, directions;
  - **vlog**: in the first person, in the owner's manner. For example: "Друзі, привіт!", "Подивіться за мою спину…", "Зверніть увагу…". Lively, short sentences, room for pauses. It's for filming a video blog.
- **Voice speed** buttons 1 / 1.25 / 1.5 / 1.75 / 2 (no 1.35: the owner asked to remove it). The default is 1.25: the owner wants it faster.
- **Pace control** for the timing:
  - Швидко ×0.75 when walking alone, Звичайно ×1, Повільно ×1.25, З компанією ×1.5.
  - "Я тут" re-anchors the plan at the current time.
  - Hard limits (sunset, closing time) show "⚠ Не встигаєш / ✓ Запас".
- A **gallery** for each stop: the main photo plus 2–6 more, each with a Ukrainian caption. Tap opens a swipeable lightbox. Include what to look at (interior, details, view) and **what to eat there** (e.g. smørrebrød with herring, kanelbolle, local stew) so the owner knows what to order. Config: `gallery: [[src, caption, credit_url], ...]`. Photos come from open sources (Wikimedia Commons), saved as artifact files; remote images are blocked by the page CSP. The guide is private, owner-only. If it's ever shared, drop non-free images.
- Google Maps walking link for each stop. Check leg times with OSM routing (see below). Planned walking was ~25% short in Copenhagen.
- **Waypoints**: where a nicer street, square, bridge or view lies between two stops, add `via: [[name, maps_query, why (+N хв)], ...]` to the arriving stop. It renders as "↪ Сюди йди через" and the Google Maps link gets `waypoints=`. Skip it when the direct way is just as good.
- **Info tabs** at the top (`info: [{title, items[]}]`, collapsible): walking and bike rules, what bike share actually runs now (verify; e.g. Copenhagen Bycyklen closed 2022, Trondheim Bysykkel is off in winter), practical tips (payment, tipping, tap water, Sunday rules) and fun facts about the country.
- **Reset**: "↺ Як було спочатку" in the sticky bar after "Я тут" or a pace change. It restores the original timetable.
- **Navigation for long lists** (built into `build_guide.py`): stops are collapsible cards (time + title + leg when closed). Only the current stop is open on load — the "Я тут" stop, or the one that matches the clock — and the page scrolls to it. The sticky bar has "📍 Я тут / Зараз за планом: …" (jump) and "☰ Розгорнути всі". Every open stop ends with "Далі: <next> ↓". Done stops get ✓.
- **Пропустити** on each stop: it drops the stop and its stay, and later times move earlier. "↩ Повернути" undoes it. Reset clears skips too. Stay = next arrival − this arrival − walk minutes (the last "N хв" in `leg`, or an explicit `walk`). Set `walk` on transfer stops (airport → centre) so their stay is 0.
- **Total walking distance** is always shown: run `scripts/route_dist.py config.json coords.json` (OSM foot table → `dmat` in the config). The sticky bar then shows "пішки ≈ X км (лишилось ≈ Y)" and each stop shows "≈ N м" to the next one. Both update when a stop is skipped. Keep `route_desc` km in sync with it.
- **Be explicit about meaning**: the big time is the ARRIVAL ("прихід"), with "вихід ≈" under it. The Maps link is "Як дійти сюди" (from the current location TO this stop), and the leg line reads "До наступної: …". A legend above the list explains this.
- **Weather variants as tabs — always.** Build at least two routes: «☀️ Сухо» (outdoor, viewpoints) and «🌧 Дощ» (most time under a roof: museums, cafés, churches, covered markets; short outdoor legs; drop steep or slippery climbs and viewpoints). In Trondheim it rained and only the dry route existed.
  - Each variant is its own page in the same artifact: `out_name: "rain.html"` and the same `tabs: [["☀️ Сухо","index.html"],["🌧 Дощ","rain.html"]]` in both configs. Give each a different `title` (the page state is stored per title).
  - Reuse shared stops (same `id` → same audio files); only new stops need TTS. Warn that reused audio may mention the dry-route next stop.
  - Check the indoor places' hours for that weekday too; put a fallback indoor stop in tips.
- **Start where the owner actually is.** Ask or infer the real start/end (e.g. airport hotel, not the railway station) and the hard return time; include the transfer both ways and an app for live times (Entur, DOT, etc.).
- Mention: sunrise and sunset, opening hours for the actual weekday, tickets (single vs day pass), luggage, return transfer time.

## Pipeline
0. **Check closures, renovation and scaffolding for EVERY stop, for the exact date. This is mandatory.**
   - In Copenhagen on 5 Dec 2026 this was missed. Børsen was fenced off for reconstruction. Vor Frelsers Kirke was wrapped in construction netting and closed. The owner walked there for nothing.
   - Search news in the local language (e.g. "restaurering", "stillads/stillas", "lukket/stengt", "renovering" + name + year) and the official site.
   - Tell the owner to check Google Maps → Photos → newest, because scaffolding shows there at once.
   - Put the result on the page:
     - in the stop's `note` ("⚠ закрито / на ремонті …");
     - in a first info tab "⚠ Закрито / на ремонті — що відомо" or "Що я перевірив і що не підтверджено".
   - Never present a stop as visitable when it is unverified. Say "не підтверджено".
   - If a highlight is closed, replace it or move the freed time to another stop.
1. **Research.**
   - Hours for that date, sunset, transport and tickets. Use WebSearch and mark anything unconfirmed.
   - Pick stops in daylight order: viewpoints before sunset, interiors and markets after.
2. **Geocode and route.**
   - Geocode with Nominatim (1 req/s).
   - Get walking legs in ONE request with all waypoints: `https://routing.openstreetmap.de/routed-foot/route/v1/driving/{lon,lat;lon,lat;...}?overview=false`.
3. **Write the config** (see `examples/*.json`).
   - Keys: title, out_name, tabs, subtitle, facts, warn, full_audio, full_desc, route_desc, end_label, tips, stops[].
   - Each stop: t, id, title, note, q, leg, limit, limit_note, img, img_credit, short, long, vlog.
   - In TTS text, write numbers as words ("тисяча шістсот вісімдесят першому").
4. **Photos.**
   - `scripts/commons_fetch.py queries.json 4` (`{key: search}` → `gal/key/NN.jpg` + names.txt) via Commons Special:Search HTML, then `scripts/contact_sheet.py sheet.jpg key1 key2…`. Look at the sheet and pick; searches often return wrong things.
   - Wikimedia APIs rate-limit (429). Use the REST `page/summary` with `curl -sL` or grep Commons category HTML for `File:` names.
   - Thumbnail URL: `https://upload.wikimedia.org/wikipedia/commons/thumb/{md5[0]}/{md5[:2]}/{File_name}/960px-{File_name}`.
   - Save to `out/img/{id}.jpg`.
5. **Audio.** `python3 scripts/make_audio.py config.json out` (edge-tts, voice uk-UA-OstapNeural).
6. **Page.**
   - `python3 scripts/build_guide.py config.json out`.
   - Check it at 390 px with Playwright: no page errors; pace and "Я тут" change the times.
7. **Publish** as a new artifact with publish_files. Owner-only, icon "map", one artifact per city.
8. **Reply** with the link, the schedule in a short table and the open uncertainties.

## Lessons
- **Photos must show the object itself, as the owner will see it.**
  - No composites, unrelated scenes (Børsen's main photo was a split image with kayaks on top) or archival postcards as the main image. Archival pictures go into the gallery, captioned as archival.
  - Check that every downloaded file is a real image (`file *.jpg`). One "jpg" was an HTML error page and showed as a broken image.
  - Look at a contact sheet of all main photos before publishing.
- Never leave old labels ("Варіант Б") in titles: the owner reads the list as one route, in order.

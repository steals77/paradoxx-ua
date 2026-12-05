#!/usr/bin/env python3
"""TTS for every stop + combined day files.
Usage: make_audio.py config.json out_dir [voice]
Writes out_dir/audio/{id}-{short|long|vlog}.mp3 and out_dir/Day-{short|long|vlog}.mp3.
Guide tracks at -5%, vlog at +8% (the page plays everything at 1.25x by default).
Needs: pip install edge-tts; ffmpeg. In a CCR container the proxy CA is patched in below."""
import json, sys, os, asyncio, subprocess, certifi
if os.path.exists('/root/.ccr/ca-bundle.crt'):
    certifi.where = lambda: '/root/.ccr/ca-bundle.crt'
import edge_tts
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; voice = sys.argv[3] if len(sys.argv) > 3 else "uk-UA-OstapNeural"
RATE = {"short": "-5%", "long": "-5%", "vlog": "+8%"}
os.makedirs(f"{out}/audio", exist_ok=True)
sem = asyncio.Semaphore(6)
async def one(text, path, rate):
    async with sem:
        for a in range(3):
            try:
                await edge_tts.Communicate(text, voice, rate=rate).save(path); return
            except Exception as e:
                print("retry", path, e); await asyncio.sleep(3)
        raise SystemExit("TTS failed: " + path)
async def main():
    await asyncio.gather(*[one(s[k], f"{out}/audio/{s['id']}-{k}.mp3", RATE[k])
                           for s in cfg["stops"] for k in RATE if s.get(k)])
asyncio.run(main())
sil = f"{out}/audio/_sil.mp3"
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","lavfi","-i","anullsrc=r=24000:cl=mono","-t","2","-b:a","48k",sil], check=True)
for k in RATE:
    lst = f"{out}/audio/_{k}.txt"
    with open(lst, "w") as f:
        for s in cfg["stops"]:
            if s.get(k): f.write(f"file '{s['id']}-{k}.mp3'\nfile '_sil.mp3'\n")
    subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",lst,"-ac","1","-ar","24000","-b:a","48k",f"{out}/Day-{k}.mp3"], check=True)
    os.remove(lst)
os.remove(sil); print("ok")

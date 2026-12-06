import json, sys, re, time, subprocess, os, urllib.parse, html
Q=json.load(open(sys.argv[1])); N=int(sys.argv[2]); out='gal'
UA="Mozilla/5.0 travel-guide"
def get(url, path):
    for a in range(4):
        r=subprocess.run(["curl","-sL","-A",UA,"-o",path,"-w","%{http_code}",url],capture_output=True,text=True)
        if r.stdout=="200": return True
        time.sleep(5*(a+1))
    return False
for key,q in Q.items():
    d=f"{out}/{key}"
    if os.path.exists(d+"/names.txt"): continue
    os.makedirs(d,exist_ok=True)
    u="https://commons.wikimedia.org/w/index.php?"+urllib.parse.urlencode({"search":q+" filetype:bitmap","title":"Special:Search","ns6":1,"fulltext":1,"limit":20})
    get(u,d+"/s.html"); time.sleep(1.2)
    seen=[]
    for m in re.findall(r'href="/wiki/(File:[^"]+?\.(?:jpe?g|JPE?G|png|PNG))"',open(d+"/s.html").read()):
        if m not in seen: seen.append(m)
    names=[]
    for f in seen[:N]:
        fn=urllib.parse.unquote(html.unescape(f))[5:]
        p=f"{d}/{len(names):02d}.jpg"
        if get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(fn)+"?width=960",p):
            names.append(fn)
        time.sleep(1.2)
    open(d+"/names.txt","w").write("\n".join(names)); print(key,len(names),flush=True)

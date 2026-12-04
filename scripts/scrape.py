"""Resumable polite scraper: one page per file in raw/pages/. Sequential, ~1 req/s pause."""
import json, gzip, time, urllib.request, datetime, os, hashlib, sys, glob
BASE="https://standwithjensen.com"
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","raw")
PG=os.path.join(OUT,"pages")
UA="open-data-research-scraper/1.0 (public signer list snapshot; ~1 req/s)"
def get(path, tries=6):
    for i in range(tries):
        try:
            t=time.time()
            b=urllib.request.urlopen(urllib.request.Request(BASE+path,headers={"User-Agent":UA}),timeout=20).read()
            return b, time.time()-t
        except Exception as e:
            print("retry",path,e,flush=True); time.sleep(min(60,2**i*2))
    raise RuntimeError(path)
mp=os.path.join(OUT,"scrape_meta.json")
meta=json.load(open(mp)) if os.path.exists(mp) else {}
if "scrape_started_utc" not in meta:
    meta["scrape_started_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
    camp,_=get("/api/campaign"); html,_=get("/")
    meta.update(campaign_at_start=json.loads(camp),index_html_sha256=hashlib.sha256(html).hexdigest())
    open(os.path.join(OUT,"index.html"),"wb").write(html); json.dump(meta,open(mp,"w"),indent=1)
page=1; total=None; lat=[]
while True:
    fp=os.path.join(PG,f"{page:05d}.json")
    if os.path.exists(fp):
        d=json.load(open(fp))
    else:
        b,dt=get(f"/api/signatures?page={page}"); lat.append(dt)
        d=json.loads(b); d["_fetched_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
        json.dump(d,open(fp,"w")); time.sleep(1)
    total=d["total"]
    if page%25==0: print(page,total,f"avg_latency={sum(lat[-25:])/max(1,len(lat[-25:])):.1f}s",datetime.datetime.now().strftime("%H:%M:%S"),flush=True)
    if not d["items"] or page*d["pageSize"]>=total: break
    page+=1
items={}
for f in sorted(glob.glob(PG+"/*.json")):
    for it in json.load(open(f))["items"]: items[it["id"]]=it
camp,_=get("/api/campaign")
meta.update(scrape_finished_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),campaign_at_end=json.loads(camp),api_total_last=total,pages=page,unique_items=len(items),sort_note="API order appears organizer-prioritized (notables first), not chronological")
with gzip.open(os.path.join(OUT,"signatures_raw.json.gz"),"wt") as f: json.dump(list(items.values()),f)
json.dump(meta,open(mp,"w"),indent=1)
print("done",{k:v for k,v in meta.items() if 'campaign' not in k})

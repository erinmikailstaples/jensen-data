"""Senate LDA (lda.gov API) lookups for signer-linked orgs, 2025-2026. Keyword-matches lobbying issue text."""
import json, time, urllib.request, urllib.parse, re, os, csv
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","crossref")
ORGS={"NVIDIA":"nvidia","Tesla":"tesla","SpaceX":"space exploration","xAI":"x.ai","Replit":"replit","Epic Games":"epic games",
"Databricks":"databricks","Shopify":"shopify","Y Combinator":"y combinator","Hugging Face":"hugging face","Cohere":"cohere",
"Serve Robotics":"serve robotics","Vercel":"vercel","Figure AI":"figure ai","Binance":"binance","Cribl":"cribl","PrizePicks":"prizepicks",
"Chainlink Labs":"chainlink","Sequoia Capital":"sequoia capital","Turing":"turing enterprises","Insilico Medicine":"insilico",
"Boom Supersonic":"boom technology","37signals":"37signals","Atreides Management":"atreides","Fundstrat":"fundstrat","Prime Intellect":"prime intellect","Celesta Capital":"celesta"}
KW=re.compile(r"(?i)export control|export administration|\bchips?\b|semiconductor|artificial intelligence|\bAI\b|GAIN AI|Chip Security|diffusion|China|national security|BIS\b|Bureau of Industry")
UA={"User-Agent":"open-data-research/1.0"}
def get(url):
    for i in range(4):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40))
        except Exception as e: print("retry",url,e); time.sleep(5*(i+1))
    return {"results":[],"next":None}
rows=[]
for org,q in ORGS.items():
    for yr in (2025,2026):
        url=f"https://lda.gov/api/v1/filings/?client_name={urllib.parse.quote(q)}&filing_year={yr}"
        while url:
            d=get(url); time.sleep(1.2)
            for f in d.get("results",[]):
                issues=[a.get("description") or "" for a in f.get("lobbying_activities",[])]
                codes=[a.get("general_issue_code_display") or "" for a in f.get("lobbying_activities",[])]
                txt=" | ".join(issues)
                rows.append(dict(org=org,client=f["client"]["name"],registrant=f["registrant"]["name"],year=yr,period=f.get("filing_period_display"),
                  type=f.get("filing_type_display"),income=f.get("income"),expenses=f.get("expenses"),
                  issue_codes="; ".join(sorted(set(c for c in codes if c))),
                  policy_keyword_hit=bool(KW.search(txt)),keywords="; ".join(sorted(set(m.group(0).lower() for m in KW.finditer(txt)))),
                  issue_text=txt[:1500],url=f.get("filing_document_url") or f.get("url")))
            url=d.get("next")
    print(org,sum(1 for r in rows if r["org"]==org),flush=True)
with open(f"{D}/lda_filings.csv","w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

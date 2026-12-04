"""Raw signatures -> signees.csv with derived columns. Rule-based only."""
import json, gzip, re, os, csv, collections, unicodedata
D=os.path.join(os.path.dirname(__file__),"..")
raw=json.load(gzip.open(f"{D}/raw/signatures_raw.json.gz","rt"))
meta=json.load(open(f"{D}/raw/scrape_meta.json"))
SCRAPED=meta["scrape_finished_utc"]
pub=json.load(open(f"{D}/public_figures.json")) if os.path.exists(f"{D}/public_figures.json") else {}
ties=json.load(open(f"{D}/org_ties.json")) if os.path.exists(f"{D}/org_ties.json") else {}

def norm(s): return re.sub(r"\s+"," ",unicodedata.normalize("NFKC",s or "")).strip()

# --- org extraction from free-text title ---
ROLE=r"(?:co-?\s?founder|founder|ceo|cto|coo|cfo|cpo|cmo|chief [a-z ]+? officer|president|chair(?:man|woman)?|managing partner|general partner|gp|partner|managing director|md|vp|svp|evp|vice president|director|head of [a-z ]+|principal|investor|advisor|board member|professor(?: emeritus)?|engineer|scientist|architect|lead|manager|owner|creator of|former)"
def extract_org(t):
    t=norm(t)
    if not t: return ""
    for pat in [r"(?:@|\bat\b|,|/|\||–|-|\bof\b)\s*([^,/|@]+)$", r"^([A-Z][\w&.\- ]{1,40}?)\s+"+ROLE+r"\b"]:
        m=re.search(pat,t,re.I)
        if m:
            o=m.group(1).strip(" .")
            o=re.sub(r"^(the|my)\s+","",o,flags=re.I)
            if o and not re.fullmatch(ROLE+r"(?:\s.*)?",o,re.I): return o
    return ""
ALIASES={"nvidia":"NVIDIA","nvidia corporation":"NVIDIA","nvidia corp":"NVIDIA","nvda":"NVIDIA","space x tesla":"SpaceX/Tesla",
 "y combinator":"Y Combinator","yc":"Y Combinator","hugging face":"Hugging Face","huggingface":"Hugging Face"}
def canon_org(o):
    k=re.sub(r"[^\w ]","",o.lower()).strip()
    k=re.sub(r"\b(inc|llc|ltd|corp|corporation|co)\b","",k).strip()
    if "nvidia" in k: return "NVIDIA"
    return ALIASES.get(k, o.strip())

def role_level(t):
    t=t.lower()
    if re.search(r"\b(senator|congress(wo)?man|representative|governor|mayor|minister|member of parliament|\bmp\b|assemblymember|councilmember|legislator|state rep)",t): return "elected_official"
    if re.search(r"\b(ceo|cto|coo|cfo|chief|president|chair|founder|co-?founder|owner)\b",t): return "executive_founder"
    if re.search(r"\b(managing partner|general partner|\bgp\b|venture|capital|fund|investor|angel|managing director)\b",t): return "investor"
    if re.search(r"\b(vp|vice president|svp|evp|director|head of|distinguished)\b",t): return "senior_mgmt"
    if re.search(r"\b(professor|phd|researcher|scientist|dr\b)",t): return "academic_research"
    if re.search(r"\b(engineer|architect|developer|designer|manager|analyst|lead|staff|technician)\b",t): return "staff"
    if re.search(r"\b(student)\b",t): return "student"
    return "other_unknown" if t else "blank"

# --- testimonial frames (keyword rules; first match by priority, multi-label kept separately) ---
FRAMES=[
 ("national_security_china", r"\b(china|chinese|huawei|ccp|beijing|spy|spies|espionage|intelligence|national security|export|smuggl|adversar|taiwan|geopolit|honey ?trap)"),
 ("us_competitiveness", r"\b(america[n]?|u\.?s\.?a?\b|united states|ai race|the race|our country|the nation|national (interest|champion)|lead(ership)? in ai|west(ern)?)"),
 ("due_process_fairness", r"\b(due process|fair(ness| hearing| trial)?|mob justice|cancel|investigation|transparen|evidence|facts|innocent|presum|rush(ed)?|accountab|explain|explanation|trust me|governance|board)"),
 ("shareholder_value", r"\b(sharehold|stock|share price|shares|invest(ed|or|ment|ing)|portfolio|market cap|valuation|returns?|fiduciary|401k|retirement|dividend)"),
 ("employee_pride", r"\b(i joined|i work|my ceo|our ceo|employees?|coworkers?|colleague|culture|nvidian|years at nvidia|worked (at|for|with)|we stand)"),
 ("innovation_free_market", r"\b(innovat|founder|builder|entrepreneur|visionar|vision|gpu|cuda|ai revolution|technolog|future|accelerat|compute|free market|built)"),
 ("personal_admiration", r"\b(hero|inspir|legend|greatest|admire|love|kind|humble|humility|mentor|irreplaceable|heart|soul|thank|leader(ship)?|goat|bring (him|jensen) back|come back|leather)"),
]
def frames(t):
    t=(t or "").lower()
    if not t.strip(): return "none",""
    hits=[f for f,p in FRAMES if re.search(p,t)]
    return (hits[0] if hits else "other"), ";".join(hits)

# --- quality flags ---
def is_junk_name(n):
    s=n.strip()
    return (len(s)<3 or not re.search(r"[A-Za-z\u00C0-\uFFFF]",s) or re.fullmatch(r"(.)\1+",s.lower()) is not None
            or re.search(r"\b(test|asdf|qwer|fake|anonymous|anon|none|n/?a|xxx|lol|fuck|shit)\b",s.lower()) is not None
            or "http" in s.lower())
ORG_NAME=re.compile(r"\b(inc|llc|ltd|corp|corporation|gmbh|capital|ventures|partners|fund|foundation|labs?|technologies|group|association|institute|holdings)\b\.?$",re.I)

rows=[]; sig_ct=collections.Counter(); name_ct=collections.Counter(); testi_ct=collections.Counter()
for r in raw:
    n=norm(r["name"]).lower(); sig_ct[(n,norm(r["title"]).lower())]+=1; name_ct[n]+=1
    t=norm(r.get("testimonial")).lower()
    if len(t)>20: testi_ct[t]+=1
for r in sorted(raw,key=lambda x:x["createdAt"]):
    name=norm(r["name"]); title=norm(r["title"]); testi=(r.get("testimonial") or "").strip()
    org=canon_org(extract_org(title)) if title else ""
    lvl=role_level(title)
    flags=[]
    if is_junk_name(name): flags.append("junk_name")
    if sig_ct[(name.lower(),title.lower())]>1: flags.append("dup_name_title")
    elif name_ct[name.lower()]>1: flags.append("dup_name")
    if len(norm(testi).lower())>20 and testi_ct[norm(testi).lower()]>2: flags.append("repeated_testimonial")
    aff=r.get("affiliation") or ""
    if aff=="current_employee" and org and org!="NVIDIA": flags.append("employee_title_non_nvidia_org")
    pf=pub.get(str(r["id"]))
    if ORG_NAME.search(name): etype="organization"
    elif pf and pf.get("public"): etype="person_public"
    else: etype="person_private"
    if pf and pf.get("impersonation_risk"): flags.append("unverified_famous_name")
    fr,fr_all=frames(testi)
    tie_key=(pf or {}).get("org") or org
    has_tie = etype!="person_private" and bool(ties.get(tie_key,{}).get("has_policy_tie") or (pf or {}).get("has_policy_tie"))
    priv = etype=="person_private"
    rows.append(dict(id=r["id"],name=name,title_raw=title,affiliation=aff or "unspecified",
        org_extracted=org,role_level=lvl,entity_type=etype,
        has_testimonial=bool(testi),testimonial=testi,testimonial_frame=fr,testimonial_frames_all=fr_all,
        has_policy_tie=has_tie,quality_flags=";".join(flags),has_photo=bool(r.get("photoUrl")),
        created_at=r["createdAt"],source_url="https://standwithjensen.com/api/signatures",scraped_at=SCRAPED))
cols=list(rows[0].keys())
with open(f"{D}/signees.csv","w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows),"rows written")

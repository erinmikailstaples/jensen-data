"""Employer extraction + rankings from self-reported signer titles.
Measures (denominators kept distinct):
  M1 count            = publicly listed signer records classified current_employment at employer X
  M2 share_of_current = M1 / all publicly listed records classified current_employment with a parsed employer
  M3 per_headcount    = M1 / employer's publicly reported headcount (reference/headcounts.csv); blank where unavailable
Counts are self-reported, unverified records, not verified or unique people."""
import csv, json, gzip, glob, re, os, collections, sys
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")
def load():
    p=f"{D}/raw/signatures_raw.json.gz"
    if os.path.exists(p): return json.load(gzip.open(p,"rt")), "full"
    items={}
    for f in sorted(glob.glob(f"{D}/raw/pages/*.json")):
        for it in json.load(open(f))["items"]: items[it["id"]]=it
    return list(items.values()), "partial"
ALIASES=[(r["alias"].lower(),r["canonical"]) for r in csv.DictReader(open(f"{D}/reference/employer_aliases.csv"))]
ALIASES.sort(key=lambda a:-len(a[0]))
def alias_re(a):
    if re.search(r"[\u4e00-\u9fff]",a): return re.compile(re.escape(a))
    if a=="arm": return re.compile(r"(?:\bat\b|@|,|/|\|)\s*arm\b(?!\s*(?:chair|wrestl))")
    if a=="meta": return re.compile(r"\bmeta\b(?![\s-]*(?:learning|data|verse|physics))")
    return re.compile(r"(?<![\w.])"+re.escape(a)+r"(?![\w])")
AL=[(re.compile(alias_re(a).pattern),c,a) for a,c in ALIASES]
FORMER=re.compile(r"(?i)\b(former(ly)?|ex[- ]|retired|previously|prev\.?|alum(nus|ni|na)?|used to)\b|退休|前(?=\S)")
INVESTOR=re.compile(r"(?i)\b(share ?holders?|stock ?holders?|investors?|retail|holder|long nvda|nvda (long|bull|holder)|individual)\b|股東|股东|投資人")
STUDENT=re.compile(r"(?i)\b(student|undergrad(uate)?|ph\.?d\.? (student|candidate)|grad student)\b|學生|学生")
SELF=re.compile(r"(?i)\b(self[- ]?employed|stealth|freelance|independent|consultant|retired|student|unemployed|homemaker|n/?a|none|private)\b")
SEP=re.compile(r"\s*(?:\bat\b|@|,|/|\||\s[-–—]\s|\bof\b|\bfor\b)\s*",re.I)
JUNK=set("""a an the inc inc. ltd ltd. llc corp co company the company self ceo cto cfo coo founder co-founder cofounder president engineer manager
director vp investor investors shareholder shareholders supporter retired technology engineering ai operations sales finance product growth phd
individual na n/a none gamer jensen nvda cuda av vlsi hr it ml research marketing hardware software design gpu semiconductor semiconductors
fan father mother dad mom husband wife citizen human american patriot taxpayer voter owner member team user customer developer artist
self-employed stealth stealth startup self employed private myself law hospital data center ai company gmailcom nv ms startup business entrepreneur trader investment investing tech it 負責人 股東 台灣""".split()) | {
 "technical staff","the company","the public","small business","nvidia shareholder","managing partner","ai engineer","science and technology"}
PLACES=set("""taiwan china japan singapore india korea usa us america canada uk germany france israel hong kong toronto chicago dallas houston taipei shenzhen
shanghai beijing california texas washington new york florida illinois michigan pennsylvania minnesota queensland cambridge waterloo seattle
boston austin europe asia davis colorado malaysia pittsburgh remote bay area silicon valley 台灣 台湾 中國""".split())|{"south florida","british columbia","hong kong","new york","bay area","silicon valley","southern california"}
ROLE_ONLY=re.compile(r"(?i)^(sr\.?|senior|principal|staff|lead|chief|head|junior|distinguished|associate|assistant)?\s*(software|hardware|asic|system|systems|solutions?|research|data|ml|ai|product|program|design|verification|test|field|sales|marketing)?\s*(engineer|architect|scientist|manager|director|developer|analyst|designer|lead|consultant|specialist|vp|ceo|cto|founder|president|partner|investor|owner|professor|student|researcher|member)s?\b")
def fallback_org(t):
    parts=[p.strip(" .;:-") for p in SEP.split(t) if p and p.strip(" .;:-")]
    if len(parts)<2: return ""
    o=parts[-1]; k=o.lower()
    if k in JUNK or k in PLACES or len(k)<2 or ROLE_ONLY.match(o) or re.search(r"(?i)\b(university|college|institute|school)\b",o)==None and len(o.split())>6: return ""
    return o
def canon_fallback(o):
    k=re.sub(r"[^\w\s&]","",o.lower())
    k=re.sub(r"\b(inc|llc|ltd|corp|corporation|co|limited|gmbh|plc)\b","",k)
    return re.sub(r"\s+"," ",k).strip()
def classify(r):
    t=re.sub(r"\s+"," ",(r.get("title") or "")).strip(); tl=t.lower(); aff=r.get("affiliation") or ""
    hits=[]
    for rx,c,a in AL:
        if rx.search(tl) and c not in hits: hits.append(c)
    method="alias_map" if hits else ""
    emp=hits[0] if len(hits)==1 else ""
    if not hits:
        fo=fallback_org(t)
        if fo: emp=canon_fallback(fo); method="title_parse_unmapped"
    is_former=bool(FORMER.search(t)); is_inv=bool(INVESTOR.search(t))
    if STUDENT.search(t) and not is_former:
        return dict(employer="",employer_method="",employment_status="student",employer_candidates=";".join(hits))
    if len(hits)>1:
        return dict(employer="",employer_method="alias_map",employment_status="ambiguous_multiple_employers",employer_candidates=";".join(hits))
    if emp=="NVIDIA" and is_inv and aff!="current_employee":
        return dict(employer="",employer_method=method,employment_status="investor_or_shareholder_role",employer_candidates="NVIDIA")
    if method=="title_parse_unmapped":
        return dict(employer="",employer_method=method,employment_status="former_unmapped_employer_text" if is_former else "unmapped_employer_text",employer_candidates=emp)
    if emp:
        if is_former: st="former_employment"
        elif aff=="current_employee" and emp!="NVIDIA": st="ambiguous_label_conflict"   # campaign says NVIDIA employee, title names another employer
        else: st="current_employment"
        return dict(employer=emp,employer_method=method,employment_status=st,employer_candidates=emp)
    # no employer parsed from title
    if aff=="current_employee":
        return dict(employer="NVIDIA",employer_method="campaign_label_current_employee",employment_status="current_employment",employer_candidates="NVIDIA")
    if aff=="former_employee":
        return dict(employer="NVIDIA",employer_method="campaign_label_former_employee",employment_status="former_employment",employer_candidates="NVIDIA")
    if is_inv: st="investor_or_shareholder_role"
    elif SELF.search(t): st="self_employed_student_retired_or_none"
    elif not t: st="blank_title"
    else: st="unknown_employer"
    return dict(employer="",employer_method="",employment_status=st,employer_candidates="")
if __name__=="__main__":
    rows,mode=load()
    hc={r["employer"]:r for r in csv.DictReader(open(f"{D}/reference/headcounts.csv"))} if os.path.exists(f"{D}/reference/headcounts.csv") else {}
    cls=[(r,classify(r)) for r in rows]
    status=collections.Counter(c["employment_status"] for _,c in cls)
    cur=[(r,c) for r,c in cls if c["employment_status"]=="current_employment"]
    denom=len(cur)
    m1=collections.Counter(c["employer"] for _,c in cur)
    via=collections.defaultdict(collections.Counter)
    for _,c in cur: via[c["employer"]][c["employer_method"]]+=1
    former=collections.Counter(c["employer"] for _,c in cls if c["employment_status"]=="former_employment")
    # display names for unmapped
    disp=collections.defaultdict(collections.Counter)
    for r,c in cur:
        if c["employer_method"]=="title_parse_unmapped": disp[c["employer"]][fallback_org(r["title"])]+=1
    MIN_CELL=5  # privacy: employers with <5 records are rolled into one 'Other' row (prevents re-identifying private people)
    out=[]; other_n=0; other_k=0
    for e,n in m1.most_common():
        if n<MIN_CELL: other_n+=n; other_k+=1; continue
        h=hc.get(e,{}); hn=h.get("headcount","")
        try: hn_i=int(str(hn).replace(",",""))
        except: hn_i=None
        name=disp[e].most_common(1)[0][0] if e in disp else e
        out.append(dict(rank=len(out)+1,employer=name,employer_key=e,
          m1_current_signer_records=n,
          m1_via_title=via[e]["alias_map"]+via[e]["title_parse_unmapped"],
          m1_via_campaign_label_only=via[e]["campaign_label_current_employee"],
          m2_share_of_current_employment_records=round(n/denom,5) if denom else "",
          m2b_share_of_all_public_records=round(n/len(rows),5),
          m3_records_per_reported_headcount=round(n/hn_i,5) if hn_i else "",
          m3_denominator_headcount=hn if hn_i else "unavailable",
          headcount_as_of=h.get("as_of_date",""),headcount_scope=(h.get("scope_geography","")+" / "+h.get("scope_entity","")).strip(" /"),
          headcount_source=h.get("source_url",""),headcount_reliability=h.get("reliability",""),
          scope_or_time_flag=h.get("mismatch_flag",""),
          former_employment_records=former.get(e,0),
          employer_mapping=("alias_map" if via[e]["alias_map"] or via[e]["campaign_label_current_employee"] else "title_parse_unmapped")))
    out.append(dict({k:"" for k in out[0]},rank="",employer=f"Other employers ({other_k} employers with <{MIN_CELL} records each)",employer_key="_other",
        m1_current_signer_records=other_n,m2_share_of_current_employment_records=round(other_n/denom,5),m2b_share_of_all_public_records=round(other_n/len(rows),5),m3_denominator_headcount="n/a",employer_mapping="rolled_up"))
    os.makedirs(f"{D}/analysis",exist_ok=True)
    with open(f"{D}/analysis/employer_rankings.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    cov=dict(mode=mode,total_public_records=len(rows),status_counts=dict(status),
        m2_denominator_current_employment_with_employer=denom,
        current_employment_via_campaign_label_only=sum(1 for _,c in cur if c["employer_method"]=="campaign_label_current_employee"),
        distinct_employers=len(m1),min_cell_size=MIN_CELL,employers_published=len(out)-1,other_rollup_records=other_n,other_rollup_employers=other_k,
        titles_with_contact_like_text=sum(1 for r in rows if re.search(r"(?i)@\S+\.\w|\b\S+\.(com|net|org)\b|gmail|\+?\d[\d\s().-]{8,}\d",r.get("title") or "")),employers_with_headcount=sum(1 for o in out if o["m3_records_per_reported_headcount"]!=""))
    DESC=dict(current_employment="Title (alias-mapped) or campaign current_employee label indicates a current employer; ranked",
        former_employment="Title says former/retired/ex- at a mapped employer, or campaign former_employee label (NVIDIA)",
        ambiguous_label_conflict="Campaign label says current NVIDIA employee but title names another employer",
        ambiguous_multiple_employers="Title names 2+ mapped employers",
        investor_or_shareholder_role="Title describes investor/shareholder role (incl. NVIDIA + investor wording)",
        student="Title says student/PhD candidate",
        self_employed_student_retired_or_none="Self-employed, freelance, retired, stealth, none, etc.",
        unmapped_employer_text="UNASSIGNED: org-like text parsed from title but not in alias map (may be a real employer, a place, a role or noise)",
        former_unmapped_employer_text="UNASSIGNED: as above with former/retired wording",
        unknown_employer="UNASSIGNED: title present but no employer identifiable",
        blank_title="UNASSIGNED: empty title field")
    with open(f"{D}/analysis/employer_status_summary.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["employment_status","records","share_of_all_public_records","in_ranking_denominator","definition"])
        for k,v in status.most_common(): w.writerow([k,v,round(v/len(rows),5),"yes" if k=="current_employment" else "no",DESC.get(k,"")])
    json.dump(cov,open(f"{D}/analysis/employer_coverage.json","w"),indent=1)
    print(json.dumps(cov,indent=1))
    for o in out[:30]: print(o["rank"],o["employer"],o["m1_current_signer_records"],o["m1_via_campaign_label_only"],o["m2_share_of_current_employment_records"])

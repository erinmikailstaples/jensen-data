"""Build regulation-gaps.csv and next-watch.csv; check every URL; look up Wayback snapshots.
Run: python3 build_next.py (writes the CSVs and a local URL-check cache)."""
import csv, json, os, re, subprocess, time, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131 Safari/537.36"
CACHE = os.path.join(HERE, "raw", "url_checks.json")

# ---- shared source URLs ----
U = dict(
    fr_el_nov="https://www.federalregister.gov/documents/2026/11/25/2026-23999/additions-to-the-entity-list",
    fr_el_dec="https://www.federalregister.gov/documents/2026/12/22/2026-26009/additions-and-revisions-to-the-entity-list",
    fr_aff="https://www.federalregister.gov/documents/2026/11/09/2026-22793/extension-of-the-suspension-of-expansion-of-end-user-controls-for-affiliates-of-certain-listed",
    fr_remote="https://www.federalregister.gov/documents/2026/11/19/2026-23529/addressing-remote-access-to-advanced-semiconductors",
    fr_quantum="https://www.federalregister.gov/documents/2026/12/15/2026-25447/implementation-of-certain-controls-on-critical-quantum-and-semiconductor-technologies",
    fr_cv="https://www.federalregister.gov/documents/2025/01/16/2025-00592/securing-the-information-and-communications-technology-and-services-supply-chain-connected-vehicles",
    ecfr_erc="https://www.ecfr.gov/current/title-15/subtitle-B/chapter-VII/subchapter-C/part-744/section-744.16",
    wsj_balked="https://www.msn.com/en-us/news/other/commerce-balked-on-blacklisting-dozens-of-firms-including-megaspeed/ar-AA2k9VAu",
    newsmax_delay="https://www.msn.com/en-us/money/economy/commerce-delayed-blacklisting-suspected-chip-smugglers/ar-AA2kdejM",
    cbs_clout="https://www.cbsnews.com/news/commerce-officials-nvidia-jensen-huang-trump-china/",
    techtimes_el="https://www.techtimes.com/articles/331401/20261123/us-adds-nvidia-customer-megaspeed-entity-list-exports-seven-firms-now-need-licenses.htm",
    straits_bessent="https://www.straitstimes.com/world/united-states/bessent-blames-us-commerce-dept-over-lack-of-export-controls-for-nvidia-partner-megaspeed",
    vanhollen="https://www.govinfo.gov/content/pkg/CREC-2026-12-19/html/CREC-2026-12-19-pt1-PgS6766-2.htm",
    cortezmasto="https://www.cortezmasto.senate.gov/news/press-releases/cortez-masto-ricketts-introduce-entity-list-transparency-act/",
    s6088="https://www.congress.gov/bill/119th-congress/senate-bill/6088",
    s6088_text="https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm",
    reuters_track="https://www.msn.com/en-us/news/other/lutnick-says-chip-tracking-requirement-in-the-works/ar-AA2jOq7A",
    techtimes_track="https://www.techtimes.com/articles/332681/20261217/nvidia-chip-tracking-stalls-house-rule-fails-212-216-ping-tests-miss-who-runs-overseas-gpus.htm",
    usc_1604="https://www.law.cornell.edu/uscode/text/2/1604",
    lda="https://lda.gov/",
    uk_pet="https://petition.parliament.uk/help",
    x_letter="https://x.com/TheJensenLetter/status/2121761578513318388",
    catanzaro="https://x.com/ctnzr/status/2121324405112635467",
    gizmodo="https://gizmodo.com/theres-a-burgeoning-stand-with-jensen-movement-2000840178",
    mint="https://www.livemint.com/companies/news/jensen-huang-back-as-nvidia-ceo-what-led-to-his-comeback-180-000-signature-petition-board-support-and-us-govt-input-11795445547061.html",
    nv_reinstate="https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director",
    q3_10q="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm",
    k_1207="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000100/nvda-20261207.htm",
    def14a="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000036/nvda-20260512.htm",
    vote26="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000056/nvda-20260624.htm",
    vote25="https://www.sec.gov/Archives/edgar/data/1045810/000104581025000179/nvda-20250625.htm",
    cnn_board="https://www.cnn.com/2026/11/24/tech/nvidia-board-jensen-huang",
    cnbc_gov="https://www.cnbc.com/2026/12/09/nvidia-jensen-huang-governance-controls.html",
    reuters_indep="https://www.reuters.com/legal/government/huang-falters-before-lawmakers-nvidia-board-confronts-governance-test-2026-12-04/",
    nasdaq5605="https://listingcenter.nasdaq.com/rulebook/nasdaq/rules/nasdaq-5600-series",
    usc_202="https://www.law.cornell.edu/uscode/text/18/202",
    cbs_stock="https://www.cbsnews.com/news/trump-nvidia-stock-jensen-huang/",
    yf_stock="https://www.msn.com/en-us/money/top-stocks/trump-held-millions-in-nvidia-just-before-scrutiny-intensified-and-stock-foundered/ar-AA2k6oD4",
    oge="https://www.oge.gov/web/OGE.nsf/Officials%20Individual%20Disclosures%20Search%20Collection",
    teter15="https://www.msn.com/en-us/news/other/nvidia-refused-proposed-15-charge-on-certain-china-chip-revenue/ar-AA2jgpX5",
    yahoo_h200="https://www.yahoo.com/news/politics/articles/trump-administration-approved-sale-580-154926296.html",
    constitution="https://www.archives.gov/founding-docs/constitution-transcript",
    amend20="https://www.archives.gov/founding-docs/amendments-11-27",
    usc_4820="https://www.law.cornell.edu/uscode/text/50/4820",
    nbc_s6088="https://www.nbcnews.com/politics/white-house/trump-wont-sign-ai-chip-export-bill-unanimously-passed-cong-rcna616142",
    ap_s6088="https://www.dailyherald.com/2026/12/28/trump-chip-export-control-bill/",
    techtimes_pocket="https://www.techtimes.com/articles/332842/20261222/chip-export-bill-passed-331-0-can-die-unsigned-if-donald-trump-gets-it-after-tuesday.htm",
    mast="https://foreignaffairs.house.gov/news/press-releases/chairman-mast-applauds-house-passage-of-the-export-controls-modernization-act-of-2026",
    nbc_sg="https://www.nbcnews.com/world/asia/singapore-formally-charges-megaspeed-conspiring-transfer-nvidia-chips-rcna616693",
    booker1="https://www.booker.senate.gov/news/press/booker-demands-answers-from-nvidia-on-trumps-intervention-in-ceo-jensen-huangs-reinstatement",
    booker2="https://www.booker.senate.gov/news/press/booker-presses-nvidia-on-board-talks-with-bessent-and-clayton-after-huangs-resignation",
    h1203="https://www.techpolicy.press/transcript-of-nvidia-ceo-jensen-huangs-testimony-before-the-senate-banking-committee/",
    h1217="https://www.techpolicy.press/transcript-of-commerce-secretary-howard-lutnicks-testimony-to-the-senate-banking-committee/",
    hfac1201="https://foreignaffairs.house.gov/news/press-releases/top-five-takeaways-from-jensen-huang-s-transcribed-interview-with-the-house-foreign-affairs-committee",
    nypost_warren="https://www.msn.com/en-us/news/other/senate-calling-scott-bessent-us-trade-rep-jamieson-greer-to-testify-after-lutnick-points-finger-over-china-chip-access/ar-AA2jNDC4",
    washex_scott="https://www.msn.com/en-us/news/other/tim-scott-requests-scott-bessent-and-jamieson-greer-appear-before-banking-committee/ar-AA2jNwoM",
    yahoo_memo="https://finance.yahoo.com/technology/ai/articles/jensen-huang-maps-nvidias-2027-193005271.html",
    reg_remote="https://www.regulations.gov/docket/BIS-2026-0628",
    reg_quantum="https://www.regulations.gov/docket/BIS-2026-0265",
    k_earn26="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000019/nvda-20260225.htm",
    k_earn25="https://www.sec.gov/Archives/edgar/data/1045810/000104581025000021/nvda-20250226.htm",
    tenk26="https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm",
)

def G(*keys):
    return " ".join(U[k] for k in keys)

GAPS = [
 dict(gap_id="G1", gap="Entity List additions are discretionary and slow; Megaspeed was recommended in 2025 but not listed until Nov 23, 2026",
  current_rule="Entity List additions are decided by the End-User Review Committee (Commerce chairs; majority vote) under 15 CFR 744.16. There is no statutory deadline to act on an interagency recommendation or to explain a delay.",
  rule_url=U["ecfr_erc"],
  evidence_gap_mattered="An interagency panel recommended 20-30 names, including Megaspeed, in summer 2025 (WSJ via MSN). The Nov 23 rule was the first new listing in 410 days (Tech Times). Bessent said Treasury, the Pentagon, State and USTR favored listing Megaspeed (Straits Times). Lutnick testified that recommendations for 100+ companies were held over fears of Chinese retaliation (Newsmax summary of WSJ). Former Commerce officials told CBS that Huang's clout slowed probes.",
  counter_evidence="Commerce listed Megaspeed plus six entities (FR 2026-23999, effective Nov 23) and 47 more, including Megaspeed Indonesia, the day after Lutnick's hearing (FR 2026-26009). The Cortez Masto–Ricketts Entity List Transparency Act was introduced Dec 15.",
  label="confirmed", verdict="HOLDS UP: the gap is unaccountable discretion and delay, not a missing rule.",
  source_urls=G("wsj_balked","techtimes_el","straits_bessent","newsmax_delay","cbs_clout","fr_el_nov","fr_el_dec","cortezmasto","vanhollen")),
 dict(gap_id="G2", gap="The Affiliates Rule (coverage of unnamed subsidiaries of listed firms) is suspended",
  current_rule="BIS's Sept 30, 2025 interim final rule extending Entity List controls to affiliates was stayed on Nov 10, 2025, and the stay was extended through Jan 10, 2027.",
  rule_url=U["fr_aff"],
  evidence_gap_mattered="The Nov 23 listing reaches only the seven named parties. Unnamed related companies are not covered while the Affiliates Rule stays suspended (Tech Times). Megaspeed's Indonesian unit had to be listed separately on Dec 18 (FR 2026-26009).",
  counter_evidence="The stay expires Jan 10, 2027 unless extended again. Congress has no codifying vote on record (no evidence found).",
  label="confirmed", verdict="HOLDS UP: documented in the Federal Register.",
  source_urls=G("fr_aff","techtimes_el","fr_el_dec","vanhollen")),
 dict(gap_id="G3", gap="No chip location verification requirement is in force",
  current_rule="No BIS rule in force as of Dec 28, 2026. If S.6088 becomes law, §4 orders an assessment (report within 210 days), proposed regulations within 270 days and a requirement within one year. §4(c) bars requiring a kill switch or geofencing, or hardware changes for location verification.",
  rule_url=U["s6088_text"],
  evidence_gap_mattered="Lutnick said on Dec 17 that a location-verification rule was coming 'within the next couple of weeks' (Reuters via MSN). The Chip Security Act stalled when the House rejected the defense-bill rule 212-216 on Dec 15 (Tech Times). NVIDIA's tracking steps are voluntary and their terms are not fully public (Tech Times).",
  counter_evidence="S.6088 passed both chambers, including the House 331-0 (House Foreign Affairs). NVIDIA announced expanded compliance and tracking. Expert caveat: tracking may be unreliable and is no substitute for controls (Chris McGuire, quoted by Reuters).",
  label="confirmed", verdict="HOLDS UP, but closing: Congress acted. Caveat: Lutnick's 'brick and shut down' idea conflicts with S.6088 §4(c)(1)(A), which bars kill-switch mandates.",
  source_urls=G("reuters_track","techtimes_track","s6088_text","mast")),
 dict(gap_id="G4", gap="Lobbying disclosures show issues and bill numbers, not positions",
  current_rule="2 U.S.C. 1604(b)(2)(A) requires 'a list of the specific issues', including bill numbers 'to the maximum extent practicable'. It does not require stating a position.",
  rule_url=U["usc_1604"],
  evidence_gap_mattered="In 2025-26, NVIDIA filed 42 LDA reports. 14 name chip bills (Chip Security Act, GAIN AI, AI OVERWATCH, Remote Access Security), and none states a position. None of the 21 export-control filings across all organizations in the project lobbying dataset does either (project analysis of lda.gov filings).",
  counter_evidence="The LDA did reveal that NVIDIA lobbied on each chip bill and its quarterly spending.",
  label="confirmed", verdict="HOLDS UP: the public can see that NVIDIA lobbied on these bills, but not which side it took.",
  source_urls=G("usc_1604","lda")),
 dict(gap_id="G5", gap="Petition signatures are not verified (compared with the UK Parliament e-petitions model)",
  current_rule="No US rule governs private open letters or petitions to a company board. The UK Parliament model requires a name, a confirmed email, a UK postcode and citizenship or residency. Petitions get a government response at 10,000 signatures and are considered for debate at 100,000.",
  rule_url=U["uk_pet"],
  evidence_gap_mattered="Organizers self-policed ('AI helps filter out obvious trolls'). Impersonation and troll entries remained on the public list in our Dec 4 checks. NVIDIA VP Bryan Catanzaro publicly called a letter claiming his involvement 'obviously fake'. Mint credited a '180,000-signature petition' in the comeback story.",
  counter_evidence="There is no evidence that the board relied on the petition. NVIDIA's reinstatement release cites consultation with senior US government officials, not signatures. The UK model governs petitions to a legislature, so it is not a like-for-like comparison with a letter to a private board.",
  label="hypothesis", verdict="PARTLY HOLDS: weak verification is confirmed, but evidence that it changed any outcome is thin.",
  source_urls=G("uk_pet","x_letter","catanzaro","gizmodo","mint","nv_reinstate")),
 dict(gap_id="G6", gap="Board independence and CEO-conduct oversight failed",
  current_rule="Nasdaq Rule 5605 requires a majority-independent board. NVIDIA's Code of Conduct and Conflict of Interest Policy require self-reporting of relationships. SEC rules require disclosure of material weaknesses in internal control.",
  rule_url=U["nasdaq5605"],
  evidence_gap_mattered="NVIDIA's own 10-Q discloses material weaknesses: senior management 'failed to set an appropriate tone at the top' and failed to report relationships. It also says Speak Up hotline reports about the former executive were not escalated and 'our policy did not specify when such matters must be escalated'. Four directors have served about three decades (CNN), and Reuters (Dec 4) framed the reinstatement as a governance test for the board. The 2025 board-backed charter amendment to drop supermajority voting FAILED despite about 99.1% of votes cast in favor, because it needed 66⅔% of outstanding shares.",
  counter_evidence="Huang resigned over Code violations. His salary was cut to $1, and he forfeited about $189M in unvested equity (8-K Dec 7). SEC disclosure rules forced the material-weakness admission. In 2026, about 86.8% of For/Against votes backed a non-binding proposal for simple-majority voting. The SEC, DOJ, Commerce and states are investigating (10-Q).",
  label="confirmed", verdict="HOLDS UP as a governance failure. But the rules existed and were not followed, so this points more to weak enforcement and structure than to a lack of regulation.",
  source_urls=G("q3_10q","k_1207","cnn_board","reuters_indep","cnbc_gov","vote25","vote26","def14a")),
 dict(gap_id="G7", gap="A president can hold stock in a company his decisions affect",
  current_rule="Under 18 U.S.C. 202(c), the criminal conflict-of-interest statute (§208) does not apply to the President. Holdings are disclosed to OGE in broad value ranges.",
  rule_url=U["usc_202"],
  evidence_gap_mattered="Trump held $13M-$58M in NVIDIA stock at the end of 2025 and made more than 100 NVIDIA trades from Jan 2025 to Sept 2026, per OGE filings (CBS). Yahoo Finance estimates holdings of up to $87.6M and notes that the law requires only broad ranges.",
  counter_evidence="The disclosures worked as designed: they made the holdings public. Trump's team says neither he nor his family has a role in investment decisions. No evidence shows the holdings drove any decision.",
  label="confirmed", verdict="HOLDS UP as a legal gap. Influence is UNVERIFIED.",
  source_urls=G("usc_202","cbs_stock","yf_stock","oge")),
 dict(gap_id="G8", gap="AI-chip export licensing tied to revenue-share deals",
  current_rule="The Export Control Reform Act (50 U.S.C. 4801 et seq.) has no revenue-share mechanism. The Constitution's Export Clause (Art. I §9) says 'No Tax or Duty shall be laid on Articles exported from any State.'",
  rule_url=U["constitution"],
  evidence_gap_mattered="NVIDIA general counsel Timothy Teter testified that the administration expected 15% of certain H20 China revenue. He said NVIDIA found 'no regulation, no statute' for it, refused and paid nothing (Dec 2 transcript, reported). House Foreign Affairs records reportedly show about 580,000 H200 chips approved under a revenue-share framework (Yahoo).",
  counter_evidence="NVIDIA refused to pay. Congress surfaced the license records. S.6088 §2 writes a statutory license requirement into law.",
  label="reported", verdict="HOLDS UP AS REPORTED: we did not read the primary records. Whether any payment was made is unverified.",
  source_urls=G("teter15","yahoo_h200","constitution","s6088_text")),
 dict(gap_id="G9", gap="Unanimous-consent passage leaves no recorded Senate vote",
  current_rule="Constitution Art. I §5: yeas and nays are recorded 'at the Desire of one fifth of those Present'. Unanimous consent needs no roll call.",
  rule_url=U["constitution"],
  evidence_gap_mattered="S.6088 passed the Senate by unanimous consent on Dec 20, so there is no individual vote record.",
  counter_evidence="Under unanimous consent, any single senator could have objected and none did. The House recorded 331-0. 45 senators went on the record in statements (project senators dataset).",
  label="refuted", verdict="REFUTED as a gap in this saga: the missing roll call hid no dissent.",
  source_urls=G("s6088","nbc_s6088","mast","constitution")),
 dict(gap_id="G10", gap="(Additional) Export-license records are shielded from FOIA",
  current_rule="Under 50 U.S.C. 4820(h), license applications and licenses 'shall be withheld from public disclosure' unless the Commerce Secretary finds release is in the national interest.",
  rule_url=U["usc_4820"],
  evidence_gap_mattered="The public learned of the H200 approvals only after House Foreign Affairs disclosed records (Yahoo).",
  counter_evidence="Congress can obtain the records, and it did.",
  label="confirmed", verdict="HOLDS UP: the public depends on Congress for license data.",
  source_urls=G("usc_4820","yahoo_h200")),
 dict(gap_id="G11", gap="(Additional) Export-enforcement capacity was cut",
  current_rule="Enforcement is by BIS Export Enforcement and DOJ. The interagency Disruptive Technology Strike Force was created in 2023.",
  rule_url=U["cbs_clout"],
  evidence_gap_mattered="Per CBS sources, the Strike Force was disbanded in early 2025, leaving at least 40 cases about illegal NVIDIA-chip trading 'hanging'. Commerce rescinded the AI Diffusion Rule in May 2025.",
  counter_evidence="Singapore charged Megaspeed (Dec 28) over 576 servers worth more than $161M. US agencies are investigating, according to NVIDIA's 10-Q.",
  label="reported", verdict="PLAUSIBLE: anonymous sourcing, not independently confirmed.",
  source_urls=G("cbs_clout","nbc_sg","q3_10q")),
]

WATCH = [
 ("2027-01-01","S.6088's 10-day signing window ends (presented Dec 21)","Current position (U-turn, Dec 27): Trump pledged as recently as Dec 24 to sign, then reversed and said he will NOT sign, calling the bill 'ridiculous' but saying he 'will allow this misguided Legislation to move forward.' AP (Dec 28) reports it becomes law Jan 1 without his signature. Unresolved: no veto has been issued, he can still act before the window closes, and if Congress's adjournment prevents a veto return an unsigned bill could be pocket-vetoed (the Senate scheduled pro forma sessions through Jan 3). Watch whether it is enacted Jan 1.","reported (enactment unresolved until Jan 1; pocket-veto risk: hypothesis)",G("ap_s6088","nbc_s6088","techtimes_pocket","constitution")),
 ("2027-01-03","120th Congress convenes; Warren set to chair Senate Banking; Democrats take the House","Bills that haven't passed die and must be reintroduced (e.g., the Entity List Transparency Act). Committee leadership changes control of the oversight agenda.","confirmed date (20th Amendment); leadership reported",G("amend20","nypost_warren")),
 ("2027-01-10","Stay on BIS Affiliates Rule expires","If it isn't extended again, Entity List controls reach unnamed affiliates of listed firms, including Megaspeed's network.","confirmed",U["fr_aff"]),
 ("2027-01-12","NVIDIA Rule 14a-8 shareholder-proposal deadline for the 2027 annual meeting","Chevedden (simple-majority director removal/bylaws) and Zevin (lobbying disclosure) reportedly filed. Others may follow.","confirmed (deadline); proposals reported",G("def14a","yahoo_memo")),
 ("2027-01-19","Comments due: BIS remote-access interim final rule (docket BIS-2026-0628)","Covers overseas data centers renting US AI-chip compute to China-headquartered firms. It's the live channel for public input on the cloud loophole. 0 comments posted as of Dec 28.","confirmed",G("fr_remote","reg_remote")),
 ("2027-01-20","LDA Q4 2026 lobbying reports due","These are the first reports covering the Nov-Dec scandal period: which issues NVIDIA and others lobbied on, and spending.","confirmed",U["usc_1604"]),
 ("2027-02-01","LD-203 contribution reports due (30 days after Dec 31; Jan 30 falls on a Saturday)","Shows lobbyists' and registrants' political contributions for Jul-Dec 2026.","confirmed",U["usc_1604"]),
 ("2027-02-07","Approximate: Lutnick's written answers to Senate Banking","The chair gave 45 days 'from when we receive all those letters and questions'. Questions were due Dec 24, so the date may slip.","reported (approximate)",U["h1217"]),
 ("2027-02-16","Comments due: BIS quantum/semiconductor controls interim final rule (BIS-2026-0265)","A second open BIS docket on chip-related controls.","confirmed",G("fr_quantum","reg_quantum")),
 ("2027-02-22","Megaspeed case resumes in Singapore court","Local reports say the case was adjourned to Feb 22. Possible fine of up to S$1 million.","reported",U["nbc_sg"]),
 ("late Feb 2027 (not announced)","NVIDIA Q4 FY2027 earnings and 10-K","By pattern (Feb 26, 2025 and Feb 25, 2026), expect late February. The 10-K should update the status of the material weaknesses and the investigations.","hypothesis (pattern)",G("k_earn25","k_earn26","tenk26")),
 ("Mar 2027","NVIDIA FY2028 executive-compensation process","Per the Dec 7 8-K, Huang gets no new equity in this cycle and his $1 salary runs through FY2028.","confirmed (company statement)",U["k_1207"]),
 ("TBD","Lutnick's chip location-verification rule","He said Dec 17 it would come 'within the next couple of weeks'. Watch the Federal Register.","reported",U["reuters_track"]),
 ("TBD","Bessent, Greer (and Rubio) testimony sought by Senate Banking; letters to NVIDIA board members","The panel signaled possible subpoenas of board members.","reported",G("washex_scott","nypost_warren","cnn_board")),
 ("TBD (months ahead)","Trump's next OGE disclosures covering Q4 2026 NVIDIA trades","These will show trades during the ouster and reinstatement window.","reported",U["yf_stock"]),
 ("~May 2027 / late Jun 2027 (not announced)","NVIDIA proxy and annual meeting","By pattern (proxy May 12, meeting June 24, 2026). Shareholders vote on directors and any 14a-8 proposals.","hypothesis (pattern)",G("def14a","vote26")),
 ("2027-05-31 (if enacted Jan 1)","S.6088: Commerce/State certification on allied chip-equipment controls (150 days)","First statutory deadline.","conditional",U["s6088_text"]),
 ("2027-07-30 (if enacted Jan 1)","S.6088 §4: chip-security assessment report to Senate Banking and House Foreign Affairs (210 days)","Names the mechanisms Commerce plans to require. The assessment must include 'robust consultation with the public'.","conditional",U["s6088_text"]),
 ("2027-09-28 (if enacted Jan 1)","S.6088 §4: proposed chip-security regulations (270 days)","Must 'solicit public feedback'. This is a comment opportunity.","conditional",U["s6088_text"]),
 ("2028-01-01 (if enacted Jan 1)","S.6088 §4: chip-security interim final rule required (one year)","Location-verification requirement takes effect.","conditional",U["s6088_text"]),
]

def load():
    return json.load(open(CACHE)) if os.path.exists(CACHE) else {}

def check(url, cache):
    if url in cache: return cache[url]
    r = subprocess.run(["curl","-sL","--compressed","-o","/dev/null","-w","%{http_code}","--max-time","25","-A",UA,url],capture_output=True,text=True)
    code = r.stdout.strip() or "000"
    wb = ""
    try:
        a = subprocess.run(["curl","-s","--max-time","25","https://archive.org/wayback/available?url="+urllib.parse.quote(url,safe="")],capture_output=True,text=True).stdout
        s = json.loads(a).get("archived_snapshots",{}).get("closest") or {}
        wb = s.get("url","") if s.get("available") else ""
    except Exception:
        pass
    cache[url] = {"http": code, "wayback": wb}
    time.sleep(0.5)
    return cache[url]

def main():
    cache = load()
    allurls = sorted({u for g in GAPS for u in (g["source_urls"].split()+[g["rule_url"]])} | {u for w in WATCH for u in w[4].split()})
    for u in allurls: check(u, cache)
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(cache, open(CACHE,"w"), indent=1)
    bad = {u:c for u,c in cache.items() if u in allurls and c["http"] not in ("200",)}
    with open(os.path.join(OUT,"regulation-gaps.csv"),"w",newline="") as f:
        cols=["gap_id","gap","current_rule","rule_url","evidence_gap_mattered","counter_evidence","label","verdict","source_urls","wayback_snapshots"]
        w=csv.DictWriter(f,fieldnames=cols); w.writeheader()
        for g in GAPS:
            assert g["label"] in ("confirmed","reported","hypothesis","unverified","refuted")
            wbs=[cache[u]["wayback"] for u in g["source_urls"].split() if cache[u]["wayback"]]
            w.writerow({**g,"wayback_snapshots":" ".join(wbs) or "none found"})
    with open(os.path.join(OUT,"next-watch.csv"),"w",newline="") as f:
        w=csv.writer(f); w.writerow(["date","event","why_it_matters","label","source_url"])
        for row in WATCH: w.writerow(row)
    print(f"gaps={len(GAPS)} watch={len(WATCH)} urls={len(allurls)}")
    print("Non-200 (bot-blocked or truncated URL):"); [print(" ",c["http"],u) for u,c in bad.items()]
    print("wayback coverage:",sum(1 for u in allurls if cache[u]["wayback"]),"/",len(allurls))

if __name__ == "__main__":
    main()

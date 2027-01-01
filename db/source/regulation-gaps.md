# What can we learn? Testing the "lack of regulation" premise

*Research as of Mon Dec 28, 2026. Data: `regulation-gaps.csv` (11 gaps) and `next-watch.csv` (20 dated events). Built by `next/build_next.py`, which checks every URL and looks up Wayback snapshots (26 of 56 sources have one).*

Labels: **confirmed** = we read the primary source. **reported** = from a secondhand news report. **hypothesis** = plausible, but evidence is thin. **refuted** = the evidence contradicts it.

## Bottom line

The premise needs a sharper form. This was **not** a story of no oversight. Congress, courts, foreign prosecutors and SEC disclosure rules all moved. The evidence points to three narrower failures:

1. **Discretion without deadlines.** Commerce sat on interagency Entity List recommendations for more than a year.
2. **Disclosure without substance.** Lobbying reports name bills but never positions. Presidential holdings appear only in broad ranges. License records are exempt from FOIA.
3. **Rules that existed but weren't followed.** NVIDIA's own 10-Q admits its conduct and escalation controls failed.

| # | Gap | Label | Verdict |
|---|---|---|---|
| G1 | Entity List delay (Megaspeed) | confirmed | **Holds.** First new listing in 410 days came Nov 23 ([FR 2026-23999](https://www.federalregister.gov/documents/2026/11/25/2026-23999/additions-to-the-entity-list)). An interagency panel had recommended Megaspeed in 2025 ([WSJ via MSN](https://www.msn.com/en-us/news/other/commerce-balked-on-blacklisting-dozens-of-firms-including-megaspeed/ar-AA2k9VAu)). |
| G2 | Affiliates Rule suspended | confirmed | **Holds** until at least Jan 10, 2027 ([FR 2026-22793](https://www.federalregister.gov/documents/2026/11/09/2026-22793/extension-of-the-suspension-of-expansion-of-end-user-controls-for-affiliates-of-certain-listed)). |
| G3 | No chip location verification | confirmed | **Holds, but closing.** S.6088 §4 sets 210/270-day and one-year deadlines and bars kill-switch mandates ([enrolled text](https://www.govinfo.gov/content/pkg/BILLS-119s6088enr/html/BILLS-119s6088enr.htm)). |
| G4 | LDA shows bills, not positions | confirmed | **Holds.** NVIDIA filed 42 reports and named chip bills in 14, but stated no position in any. Across the dataset, 0 of 21 export-control filings state a position ([2 U.S.C. 1604](https://www.law.cornell.edu/uscode/text/2/1604)). |
| G5 | Unverified petition signatures | hypothesis | **Partly holds.** Verification is weak (impersonated entries). But there's no evidence the board relied on the signatures, and this is a gap in norms, not law ([UK model](https://petition.parliament.uk/help)). |
| G6 | Board and CEO-conduct controls | confirmed | **Holds**, by NVIDIA's own admission. Its 10-Q says management "failed to set an appropriate tone at the top" and its hotline policy "did not specify when such matters must be escalated" ([10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm)). These are failures of enforcement and structure, not missing law. |
| G7 | Presidential stock holdings | confirmed (legal gap) / unverified (influence) | **Holds as a legal gap.** The President is exempt from 18 U.S.C. 208 ([§202(c)](https://www.law.cornell.edu/uscode/text/18/202)). Trump held $13M–$58M in NVIDIA ([CBS](https://www.cbsnews.com/news/trump-nvidia-stock-jensen-huang/)). No evidence the holdings drove any decision. |
| G8 | Licenses via revenue share | reported | **Holds as reported.** NVIDIA's general counsel testified it found "no regulation, no statute" for a 15% charge and paid nothing ([MSN](https://www.msn.com/en-us/news/other/nvidia-refused-proposed-15-charge-on-certain-china-chip-revenue/ar-AA2jgpX5)). |
| G9 | Unanimous consent, no recorded vote | **refuted** | **Doesn't hold.** Any senator could have objected. The House recorded 331-0 ([Mast](https://foreignaffairs.house.gov/news/press-releases/chairman-mast-applauds-house-passage-of-the-export-controls-modernization-act-of-2026)). |
| G10 | License records exempt from FOIA | confirmed | **Holds.** [50 U.S.C. 4820(h)](https://www.law.cornell.edu/uscode/text/50/4820). The public saw H200 approvals only through House records. |
| G11 | Enforcement capacity cut | reported | **Plausible.** Anonymous sources say the Strike Force was disbanded, leaving 40+ NVIDIA-chip cases ([CBS](https://www.cbsnews.com/news/commerce-officials-nvidia-jensen-huang-trump-china/)). |

## Where oversight did work

This is the counter-evidence, and the solutions angle.

- **Congress legislated.** S.6088 passed the Senate by unanimous consent (Dec 20) and the House 331-0 (Dec 21). Trump pledged as recently as Dec 24 to sign it, then reversed on Dec 27: he now says he will *not* sign the "ridiculous" bill but "will allow this misguided Legislation to move forward." AP (Dec 28) reports it becomes law Jan 1 without his signature ([AP via Daily Herald](https://www.dailyherald.com/2026/12/28/trump-chip-export-control-bill/)). Enactment stays unresolved until the window closes Jan 1, and whether a pocket veto is possible is disputed ([NBC](https://www.nbcnews.com/politics/white-house/trump-wont-sign-ai-chip-export-bill-unanimously-passed-cong-rcna616142), [Tech Times](https://www.techtimes.com/articles/332842/20261222/chip-export-bill-passed-331-0-can-die-unsigned-if-donald-trump-gets-it-after-tuesday.htm)).
- **Hearings coincided with action.** Commerce added 47 entities, including Megaspeed Indonesia, the day after Lutnick's Dec 17 testimony ([FR 2026-26009](https://www.federalregister.gov/documents/2026/12/22/2026-26009/additions-and-revisions-to-the-entity-list)). The timing is suggestive; causation is unverified.
- **Foreign enforcement.** Singapore charged Megaspeed on Dec 28 over 576 servers (about $161.8M) ([NBC](https://www.nbcnews.com/world/asia/singapore-formally-charges-megaspeed-conspiring-transfer-nvidia-chips-rcna616693)).
- **Letters got answers.** NVIDIA's board replied to Sen. Booker and named its contacts with Bessent and Clayton ([Booker](https://www.booker.senate.gov/news/press/booker-presses-nvidia-on-board-talks-with-bessent-and-clayton-after-huangs-resignation)).
- **Disclosure forced admissions.** The SEC rules produced NVIDIA's material-weakness disclosure. The Dec 7 8-K cut Huang's salary to $1, and he forfeited about $189M in equity ([8-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000100/nvda-20261207.htm)).
- **Shareholders voted.** A non-binding simple-majority proposal won about 87% of votes in 2026 ([8-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000056/nvda-20260624.htm)). The 2025 binding charter change failed despite about 99% of votes cast in favor, because it needed two-thirds of *outstanding* shares ([8-K](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000179/nvda-20250625.htm)). That is a structural lesson in itself.

## User-supplied sources

- **Yahoo/Benzinga, Dec 27: read.** Covers Huang's 2027 memo, the new board oversight and compliance roles, and the reported Chevedden and Zevin proposals. [Link](https://finance.yahoo.com/technology/ai/articles/jensen-huang-maps-nvidias-2027-193005271.html)
- **BBC, Nov 18: read.** [Link](https://www.bbc.com/news/articles/c68798vdprwpo) ([Wayback](http://web.archive.org/web/20261223004719/https://www.bbc.com/news/articles/c68798vdprwpo))
- **WSJ CIO Journal: partially read via Wayback.** The paywall truncates the text, so only the lead is used. [Wayback](http://web.archive.org/web/20261112142521/https://www.wsj.com/cio-journal/why-nvidia-ceo-jensen-huang-is-unique-586439c8)
- **NYT Dec 23 interactive: UNREAD.** The site and every Wayback snapshot returned a bot-check page, so we have not inferred any content. Design-reference note: the user likes how it "maps things out", but we couldn't verify its structure. Before modeling the chapter on it, someone with access should note its layout, e.g. whether it uses a network map or a timeline.

## Caveats

- WSJ, CBS and Reuters internals come via syndicated copies or summaries (labeled reported).
- Bot-blocked sources (congress.gov, Nasdaq, Reuters, Seeking Alpha) are cited but couldn't be re-checked automatically.
- Whether pro forma sessions block a pocket veto of S.6088 is disputed (hypothesis).

# Stand with Jensen on social media: who posted, who signed, and what they did not talk about

*Say it with your chest · social monitoring memo · collected Dec 4, 2026 (logged out, public endpoints only)*

**Labels:** every claim is tagged **[confirmed]** (public link supports it), **[hypothesis]** (plausible, not yet proven), or **[refuted]** (public evidence contradicts it).

Files:
- [Private social engagement aggregates](../../db/source/social_engagement_private_agg.csv). Individual records and signer match tables are not published.
- Charts:
  - `chart_volume_by_platform.png`
  - `chart_stance.png`
  - `chart_frames_by_stance.png`

---

## 1. Top findings

1. **Public support for the petition came almost entirely from X, from a small circle of tech executives and investors. It did not come from Bluesky or Mastodon.** [confirmed]
   - Bluesky: none of the 924 posts from verified or ≥25k-follower accounts supports reinstatement.
   - Mastodon: none of 80.
   - X: 31 of 82 public-figure posts (from the news-embedded sample) are support.
   - Across all collected Bluesky posts, 33 of 9,209 (0.36%) are support. 29 of those 33 are the petition's pre-filled share text ("Read the Stand with Jensen letter and consider adding your name") or relay/mirror accounts.
2. **Supporters almost never engage the national-security question; opponents almost always do.** [confirmed, within the coded sample]
   - Support posts: 3 of 71 (4%) touch China, export controls, or espionage. Two of those three turn it around:
     - Palmer Luckey: "China wants Jensen out, so I want him in" ([X](https://x.com/PalmerLuckey/status/2120770412741263858)).
     - Peter Steinberger: "If that Spy’s goal was to destabilize one of the most successful American companies, they achieved their goal" ([X](https://x.com/steipete/status/2120903527803564397)). He frames the ouster itself as the security harm.
   - Support posts lean on gratitude, due process, and shareholder value.
   - Oppose posts: 748 of 1,285 (58%) carry the national-security/China frame, and 631 (49%) carry the Trump/politics frame.
   - This is story angle **D** in one number.
3. **Two public figures in the sample publicly said they signed.** [confirmed]
   - Elon Musk: "[I'm signing it too](https://x.com/elonmusk/status/2121345211959804234)", Nov 13.
   - Garry Tan: "[I signed](https://x.com/garrytan/status/2121462697787342932)", Nov 14.
   - Name-and-title matches without a public statement are not published as signer links.
4. **The first public correction came from inside Nvidia.** [confirmed] On Nov 13, VP Bryan Catanzaro said a "made-up letter" claimed his involvement: "obviously fake, and even if it were real I would not sign it" ([X](https://x.com/ctnzr/status/2121324405112635467)). He is not on the signer list.
5. **Volume tracks events, not the petition.** [confirmed for Mastodon and HN; Bluesky is capped, see §2]
   - Mastodon and Hacker News spike on the Nov 12 resignation and the Nov 23 reinstatement.
   - Neither spikes for the Nov 14–16 petition press wave.

---

## 2. Volume over time, against events

![Volume](chart_volume_by_platform.png)

| Date | Event | Event type | Source |
|---|---|---|---|
| Nov 12 | Huang resigns | company announcement | [Nvidia](https://nvidianews.nvidia.com/news/nvidia-announces-ceo-transition) |
| Nov 13–16 | Petition launch; press wave (36k → ~175k signatures) | petition / press | [Stocktwits via Yahoo](https://finance.yahoo.com/markets/stocks/articles/elon-musk-tom-lee-shopify-042453542.html), [Gizmodo](https://gizmodo.com/theres-a-burgeoning-stand-with-jensen-movement-2000840178), [TNW](https://thenextweb.com/news/stand-with-jensen-letter-nvidia-board-huang-return) |
| Nov 17 | Board says it will not reinstate; Commerce + DOJ statement on the Megaspeed probe | company / government statement | [Yahoo](https://www.yahoo.com/news/politics/articles/ex-nvidia-ceo-jensen-huang-174707571.html), [Commerce on X](https://x.com/CommerceGov/status/2122533142137614375) |
| Nov 23 | Board reinstates Huang | company announcement | [Nvidia](https://nvidianews.nvidia.com/news/nvidia-board-reinstates-jensen-huang-as-president-ceo-and-board-director) |
| Dec 1 | House Foreign Affairs Committee **closed-door transcribed interview**, summarized in a **committee press release** (not the transcript) | closed-door interview / committee press release | [HFAC](https://foreignaffairs.house.gov/news/press-releases/top-five-takeaways-from-jensen-huang-s-transcribed-interview-with-the-house-foreign-affairs-committee) |
| Dec 3 | Senate Banking Committee **public hearing** (about 3 hours) | public hearing (independent press report) | [PBS NewsHour](https://www.pbs.org/newshour/politics/3-takeaways-from-nvidia-ceo-jensen-huangs-senate-testimony) |
| Dec 17 | Lutnick scheduled to appear (upcoming) | scheduled hearing | PBS (above) |

Posts in the dataset, Nov 10 – Dec 4:

| Platform | Posts | How collected | Trend reliable? |
|---|---|---|---|
| Bluesky | 9,209 | AppView `searchPosts`, 10 queries × 1-day windows | **No.** Logged-out search returns at most 100 posts per query and no page 2, so daily counts are flat at the ceiling (~300–450/day). The Dec 4 bump reflects an extra collection pass that day. Treat as a **lower bound**. |
| Mastodon | 6,587 | Public hashtag timelines (#jensenhuang, #huang, #jensen, #nvidia, #standwithjensen, #bringbackjensen) on mastodon.social, mas.to, techhub.social, and others; federated, deduplicated by URI | Mostly. #nvidia stopped at 4,000 items per instance. Hashtagged posts only. |
| Hacker News | 1,682 | Algolia search, stories and comments | Yes |
| X | 93 | Only posts embedded or quoted in 196 news articles, resolved via public oEmbed | **No.** Selection is by journalists, not by the platform. |

- Mastodon: about 790 posts on Nov 12 and about 830 on Nov 23. HN: 187 on Nov 12 and 334 on Nov 23. Both run at about 60–300/day during the petition press window (Nov 14–16). [confirmed]
- On Dec 1 (closed-door interview) neither platform rises much. Both rise on Dec 3–4 (public hearing): Mastodon 299, HN 51 → 133. [confirmed] The gap fits the idea that a public, televised hearing draws more posting than a press release about a closed-door session. [hypothesis: two data points, other news happened the same days]
- 415 Mastodon posts predate the resignation (Nov 10–11). They are on topic: the Alice Huang/espionage story and a shareholder lawsuit were already running. [confirmed]

---

## 3. Stance and frame

![Stance](chart_stance.png)

| Platform | Support | Oppose | Neutral/news | Unclear |
|---|---|---|---|---|
| Bluesky (all) | 33 | 945 | 5,859 | 2,372 |
| Bluesky (public figures, n=924) | **0** | 100 | 643 | 181 |
| Mastodon (all) | 3 | 809 | 4,674 | 1,101 |
| Mastodon (public, n=80) | **0** | 3 | 74 | 3 |
| Hacker News | 0 | 321 | 357 | 1,004 |
| X (news-embedded, n=93) | 35 | 19 | 33 | 6 |

![Frames](chart_frames_by_stance.png)

Frames are multi-label. Shares are the % of posts in that stance carrying each frame.

| Frame | Support (n=71) | Oppose (n=1,285) |
|---|---|---|
| National security / China | **4%** | **58%** |
| Trump / politics | 7% | 49% |
| Affair / ethics | 4% | 24% |
| Shareholder value | 6% | 13% |
| Gratitude | 17% | 6% |
| Due process | 10% | 1% |

Interpretation:
- The petition's own text frames the issue as due process and gratitude. It says the signers "had not been presented with evidence" that Alice Huang was a spy (per [Stocktwits/Yahoo](https://finance.yahoo.com/markets/stocks/articles/elon-musk-tom-lee-shopify-042453542.html)). Supporters' posts keep to that frame. [confirmed]
- An organizer told [Business Insider](https://www.businessinsider.com/jensen-huang-relationship-with-alice-huang-unfaithful-2026-11) that the campaign "does not treat espionage allegations as proven facts" (quoted in Gizmodo). [confirmed]
- After the HFAC release (Huang "did not recall" Megaspeed details and acknowledged that chip diversion exists) and the Senate hearing, we found **no** public-figure supporter post that revisits the national-security evidence. [confirmed absence within the collected sample; X coverage is partial]
- On Dec 3–4, supporters' visible voices go quiet while opposition and neutral news rise. [hypothesis: X is undersampled]

**"I signed" posts**
- Aggregate only for private individuals: 15 Bluesky posts and 1 HN comment say "I signed", and 49 Bluesky posts mention signing.
- 23 posts (21 Bluesky, 2 Mastodon) reuse the petition's share template.
- Among public figures, only Musk and Tan say "I signed".

---

## 4. Notable public-figure posts (all public, all linked)

**Support (X)**
- Elon Musk, Nov 13: "A petition is underway to reinstate Jensen and I'm signing it too" ([link](https://x.com/elonmusk/status/2121345211959804234)). Nov 23: "The mistake has been corrected" ([link](https://x.com/elonmusk/status/2124875939133751684)).
- Garry Tan (YC), Nov 14: "Jensen deserves due process, not whatever is happening right now. I signed." ([link](https://x.com/garrytan/status/2121462697787342932))
- Tim Sweeney (Epic), Nov 12: "Save Jensen. This would be an Apple firing Steve Jobs level of idiocy" ([link](https://x.com/TimSweeneyEpic/status/2120708404096168032))
- Tobi Lütke (Shopify), Nov 12: "there is no replacing a founder like Jensen" ([link](https://x.com/tobi/status/2121001100166001049))
- DHH, Nov 12: "His marital indiscretions are between him, his wife…" ([link](https://x.com/dhh/status/2120801995615604849)). This is an affair/ethics frame used to *dismiss* the issue.
- Palmer Luckey, Nov 12: "China wants Jensen out, so I want him in." ([link](https://x.com/PalmerLuckey/status/2120770412741263858)). This is the only supporter post that engages China, and it does so by reversal, not evidence.
- Gavin Baker (Atreides), Nov 14: a separate **shareholder letter** sent to the board ([link](https://x.com/GavinSBaker/status/2121401397346521412); see also [CNBC](https://www.cnbc.com/2026/11/14/nvidia-investors-jensen-huang-return-board-letter.html)). Relevant to story angle **A**. Baker's name and title also appear on the signer list (#9725, candidate).

**Oppose (Bluesky, verified accounts)**
- Bill Kristol, Nov 14: "There was no honeypot… There was collusion." (6.6k likes, [link](https://bsky.app/profile/billkristolbulwark.bsky.social/post/3n2cewgmbg22q))
- Sen. Adam Schiff, Nov 13, on Lutnick and the chip approvals ([link](https://bsky.app/profile/schiff.senate.gov/post/3n2a5fqw3xc2e))
- Jon Cooper, Nov 25: Trump pressured Nvidia to reinstate Huang "while personally profiting" ([link](https://bsky.app/profile/joncooper-us.bsky.social/post/3n35gz6hbxs2e)). This is an opinion claim. Trump's stake and his board call are reported by others (see Norm Eisen below); profiting from the stock move is **[hypothesis]**.
- Norm Eisen, Dec 3: senators "must ask why Trump… personally called the board" ([link](https://bsky.app/profile/normeisen.bsky.social/post/3n3rmjqo5wk2n))

**Oppose (X, from news embeds)** Senators Cornyn, Ricketts, Cramer, Gallego, Warren, and Cotton; Reps Bacon and Dingell; Gov. Pritzker; and Mike Pence. All use the national-security frame.

---

## 5. Signers matched to public accounts (story angle C)

The public statements cited above confirm what Musk and Tan said, not that any particular petition entry belongs to them. We observed suspected impersonations and name-and-title matches, but omit those rows and identities. Not appearing in a name search is not evidence that someone opposed the petition.

---

## 6. Responses, corrections, and their limits (solutions-journalism lens)

| Response | Who | Evidence of effect | Limits |
|---|---|---|---|
| Fake-signature filtering ("AI helps filter out obvious trolls"), plus work on Nvidia-employee verification | Petition organizers, [@TheJensenLetter Nov 15](https://x.com/TheJensenLetter/status/2121761578513318388) | Troll entries Business Insider cited ("Tim Cruise", "Xi Jingping") were reported publicly ([Gizmodo](https://gizmodo.com/theres-a-burgeoning-stand-with-jensen-movement-2000840178)). Our lookups still find troll and impersonation entries on Dec 4 (§5). [confirmed] | Self-policed, method not published. No employee verification is visible on the public list. The Nov 16 claim that "Over 20% of NVIDIANs signed" ([X](https://x.com/TheJensenLetter/status/2122207681968754701)) rests on self-reported affiliation. **[hypothesis: unverified]** |
| Public denial of a fabricated association | Bryan Catanzaro, Nvidia VP ([X](https://x.com/ctnzr/status/2121324405112635467)) | He is not on the signer list. [confirmed] | One-off. Only people with a platform can correct the record. |
| Fact-check of a *different* fake letter calling for the Nvidia board's resignation | Reuters Fact Check, Nov 20 ([link](https://www.reuters.com/fact-check/fake-letter-calls-nvidia-boards-resignation-over-huang-exit-2026-11-20/)) | Shows that copycat or fabricated letters circulated alongside the real one. [confirmed by headline] | The page returned 401 to our logged-out fetch. Only the headline was verified, so its body is **[hypothesis]**. |
| Deleted endorsement | Vijay Shekhar Sharma ([NDTV via MSN](https://www.msn.com/en-in/news/other/paytm-s-vijay-shekhar-sharma-posts-support-for-jensen-huang-deletes-later/ar-AA2hAXw6)) | The public post was removed. [confirmed by report] | The deletion tells us nothing about whether he signed the petition. |
| Platform verification | X: Huang lost his Nvidia affiliation badge after resigning; Musk offered to restore verification "on the house" ([Business Insider](https://www.businessinsider.com/jensen-huang-removes-ceo-x-bio-blue-check-nvidia-2026-11), [MSN](https://www.msn.com/en-in/news/other/on-the-house-elon-musk-offers-to-restore-jensen-huangs-x-verification-badge/ar-AA2hCHqD)) | Shows that verification on X follows the platform owner's discretion. [confirmed] | The platform owner is also a public signer, a conflict of interest. Bluesky verification worked as designed for opposing officials (e.g., Sen. Schiff's .senate.gov handle) but has no bearing on petition entries. |
| Government accountability statements | Commerce + DOJ statement on the Megaspeed probe ([X](https://x.com/CommerceGov/status/2122533142137614375)); HFAC [press release](https://foreignaffairs.house.gov/news/press-releases/top-five-takeaways-from-jensen-huang-s-transcribed-interview-with-the-house-foreign-affairs-committee); Senate public hearing ([PBS](https://www.pbs.org/newshour/politics/3-takeaways-from-nvidia-ceo-jensen-huangs-senate-testimony)) | Huang apologized at the hearing, and a further hearing (Lutnick, Dec 17) is scheduled (PBS). [confirmed] | The House summary is the committee's framing, not a transcript. We found no supporter post that responds to these findings (§3). |
| Company accountability | The Nvidia board said it would not reinstate (Nov 17), then reinstated six days later | The 8-K was filed. [confirmed] | The board's reasoning for the reversal is not public. Reports that Trump dialed into the board meeting (Semafor) remain a **[hypothesis]** about influence on the decision. |

Do the corrections work? There is no evidence that any of them changed the petition's public count or list. [confirmed absence: impersonation entries persist and the deleted endorsement's entry persists]

---

## 7. Coverage gaps (what we could not see)

- **X**: logged-out search is unavailable. We saw only the 93 posts that journalists embedded in 196 articles, so the sample over-represents famous accounts and newsworthy posts. Rates computed from it describe what the press amplified, not what X users posted.
- **LinkedIn**: no logged-out search. **Zero** LinkedIn posts appeared in the news embeds. This is a full gap, and LinkedIn is where executive and employee support would most likely appear. [hypothesis]
- **Reddit**: returned a block page to logged-out requests, so it was not collected.
- **Threads**: login wall, so it was not collected.
- **Truth Social**: the API is blocked logged-out. Trump's posts are cited only through news reports.
- **Mastodon**: full-text search requires login, so only hashtagged posts were collected. Posts without hashtags are missing.
- **Bluesky**:
  - Logged-out search caps at 100 results per query with no further pages, and `#hashtag` queries return HTTP 400.
  - The user offered API credentials. The project coordinator directed us to stay logged out and not request or handle passwords, so none were used.
  - Authenticated access would not lift the per-query cap by itself, but would allow pagination.
- **Deleted posts**: anything deleted before Dec 4 (e.g., Sharma's) is absent from our data.

---

## 8. Methodology

1. **Collection** (Dec 4, 2026), Nov 10 – Dec 4:
   - Bluesky: `api.bsky.app/xrpc/app.bsky.feed.searchPosts`, 10 queries × daily windows.
   - Mastodon: tag timelines.
   - HN: Algolia `search_by_date`.
   - X: Bing News RSS → article HTML → embedded `x.com/status` links → `publish.twitter.com/oembed`.
   - Collection respected rate limits (pauses of 0.8 s or more) with no login and no block evasion.
2. **Relevance filter**: a regex for Jensen/Huang/Nvidia CEO/petition terms. It removes #nvidia gaming and stock noise. In total, 17,571 posts were kept.
3. **Coding**:
   - Stance and frames were coded with rules.
   - Validation: a random sample of 80 Bluesky/HN posts was hand-labelled. Stance agreement was 64%; most disagreements were neutral vs. unclear. Hand labels found 0 support in 80 posts (95% upper bound about 4%).
   - Support has low base rates, so **every support candidate was hand-reviewed**: 51 on Bluesky, 11 on Mastodon (3 kept), and all 93 X posts hand-coded.
   - Frames are dictionary-based and multi-label. Read them as indicative, not precise.
4. **Public-figure rule**: Bluesky accounts that are verified, trusted-verifier, or have ≥25k followers; Mastodon accounts with ≥25k followers; X accounts hand-flagged (officials, executives, investors, journalists, organizations). All HN users are treated as private.
5. **Signer matching**: name search on the public signer API, compared against title, organization, and public statements. Statuses are as in §5.

## 9. Ethics

- Private social data appears only in aggregate. Groups with fewer than five posts do not expose engagement; their engagement contributes to a platform-level remainder.
- No private person's social account was cross-matched to a signer entry.
- Public-figure matches below "confirmed" are explicitly labelled and should not be published as fact without the person's own statement.

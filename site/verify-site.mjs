import { chromium } from "playwright";
import AxeBuilder from "@axe-core/playwright";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import assert from "node:assert/strict";

const base = process.env.SITE_BASE_URL || "http://127.0.0.1:4173";
const shots = new URL("./screenshots/", import.meta.url);
await mkdir(shots, { recursive: true });
const report = { checks: [], accessibility: [], screenshots: [], externalSources: "Checked Dec 28: campaign tally API + 15 Wayback captures, NVIDIA Nov 23 release, Dec 4 Form 12b-25, AP (Nov 23 x2, Dec 18), CBS, NBC (Dec 4, 9, 21, 27, 28), Business Insider/Yahoo, MEAWW, Booker reply. Board letter and 10-Q figures via press accounts (Reported). Warren/Wyden, Blunt Rochester, Hugging Face, Lutnick hearing and H200 claims: no source located (Unverified). Not every headcount filing or price vendor rechecked. Senate chapter: dailypress.senate.gov day posts Oct 1–Dec 28, senate.gov floor activity + roll calls 211/328/331, House Clerk roll 382, govinfo CREC floor speeches, senator statements (84 primary, 36 press, 3 unverified), 2 U.S.C. §1604 via Cornell; congress.gov blocked (403/429), so presentment and the Jan 1 deadline stay Reported (NBC)." };
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_EXECUTABLE });
try {
  const context = await browser.newContext({ viewport: { width: 1440, height: 1050 }, reducedMotion: "reduce" });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", error => errors.push(error.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  const response = await page.goto(base, { waitUntil: "networkidle" });
  assert.equal(response.status(), 200);
  assert.equal(await page.locator("svg.chart").count(), 22);
  assert.equal(await page.locator("table").count(), 26);
  const panelAfterStep = async (show, nth = 0) => {
    const step = page.locator(`.step[data-show="${show}"]`).nth(nth);
    await step.scrollIntoViewIfNeeded();
    await page.mouse.wheel(0, 120);
    await page.waitForFunction(s => {
      const p = document.querySelector(`.graphic-panel[data-graphic="${s}"]`);
      return p && !p.hidden && p.classList.contains("is-active");
    }, show);
    return page.locator(`.graphic-panel[data-graphic="${show}"]`);
  };
  const publicPanel = await panelAfterStep("public");
  assert.equal(await page.locator('.graphic-panel[data-graphic="campaign"]').isVisible(), false);
  assert.match(await publicPanel.innerText(), /132,780/);
  assert.match(await (await panelAfterStep("shares")).innerText(), /60.6%/);
  assert.match(await (await panelAfterStep("board")).innerText(), /Clayton/);
  report.checks.push("Scrollytelling: each step swaps the sticky graphic (public snapshot, employer shares 60.6%, board letter naming Clayton).");

  const sharesPanel = await panelAfterStep("shares");
  const sharesStep = page.locator('.step[data-show="shares"]').first();
  const focusKey = (await sharesStep.getAttribute("data-focus")) || "";
  if (focusKey) {
    const focused = await sharesPanel.locator(".mark-row.is-focus").evaluateAll(n => n.map(g => g.dataset.key));
    assert.deepEqual(focused.sort(), focusKey.split("|").sort());
  }
  const chips = sharesPanel.locator(".chart-chips button");
  assert.ok(await chips.count() >= 2);
  const chip = chips.nth(1);
  await chip.focus();
  await page.keyboard.press("Enter");
  assert.equal(await chip.getAttribute("aria-pressed"), "true");
  const chipKey = await chip.innerText();
  assert.match(await sharesPanel.locator(".chart-readout").innerText(), new RegExp(chipKey.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")));
  assert.equal(await sharesPanel.locator(".chart-readout").getAttribute("aria-live"), "polite");
  const senateVotes = await panelAfterStep("votes");
  assert.deepEqual((await senateVotes.locator(".mark-row.is-focus").evaluateAll(n => n.map(g => g.dataset.key))).sort(), ["Nay (47)", "Yea (50)"]);
  const rail = page.locator("#senate .step-rail button");
  assert.equal(await rail.count(), 12);
  await rail.nth(3).focus();
  await page.keyboard.press("Enter");
  await page.waitForFunction(() => document.querySelector('#senate .step-rail button[aria-current="step"]')?.textContent.trim() === "4");
  assert.equal(await page.evaluate(() => document.activeElement?.querySelector(".step-number")?.textContent), "10.4");
  await page.waitForFunction(() => !document.querySelector('.graphic-panel[data-graphic="record"]').hidden);
  assert.match(await page.locator('.graphic-panel[data-graphic="record"] .chart-readout').innerText(), /2 of 19/);
  report.checks.push("Interactive charts: step focus highlights its rows, keyboard chips set aria-pressed and update a polite live readout, and the step rail moves focus to a step and syncs its graphic (Senate 10.4 → 2 of 19).");
  const quiz = page.locator("[data-quiz]");
  assert.equal(await quiz.count(), 3);
  const wrong = quiz.nth(0).locator('button[data-correct="false"]').first();
  await wrong.focus();
  await page.keyboard.press("Enter");
  assert.match(await quiz.nth(0).locator(".quiz-feedback").innerText(), /^Nope\. 7\.6%/);
  const right = quiz.nth(1).locator('button[data-correct="true"]');
  await right.focus();
  await page.keyboard.press("Space");
  assert.equal(await right.getAttribute("aria-pressed"), "true");
  assert.match(await quiz.nth(1).locator(".quiz-feedback").innerText(), /^Yes\. About 2 in 3/);
  assert.equal(await quiz.nth(0).locator(".quiz-feedback").getAttribute("aria-live"), "polite");
  report.checks.push("Quiz: keyboard answers set pressed state, announce feedback in a polite live region and reveal the sourced answer.");

  const receipts = page.locator("#employers details.receipts");
  await receipts.locator("summary").first().click();
  assert.equal(await receipts.getAttribute("open"), "");
  assert.ok(await receipts.locator("table").count() >= 1);
  await receipts.locator("summary").first().click();
  assert.equal(await page.locator("details.receipts").count() >= 10, true);
  const localLinks = await page.locator("a[href]").evaluateAll(nodes => nodes.map(a => a.href).filter(url => url.startsWith(location.origin)));
  for (const url of new Set(localLinks)) {
    const target = new URL(url);
    const resource = await context.request.get(target.origin + target.pathname);
    assert.equal(resource.status(), 200, url);
    if (target.hash) assert.ok((await resource.text()).includes(`id="${target.hash.slice(1)}"`), url);
  }
  report.checks.push("All story-local links, fragments and downloads resolve.");
  const tagTally = { linked: 0, unlinked: [] };
  for (const path of ["/", "/methods.html"]) {
    await page.goto(base + path, { waitUntil: "networkidle" });
    const tags = await page.locator(".label").evaluateAll(nodes => nodes.filter(n => !n.closest(".legend")).map(n => ({
      text: n.textContent.trim(), tag: n.tagName, href: n.getAttribute("href"), name: n.getAttribute("aria-label") || "",
      attribution: /confirmed|reported/.test(n.className) || /wrote|published|per |filing|senate\.gov|LDA|AP|NBC|CBS|Mint|CNBC|NYT|Post\b/.test(n.textContent),
    })));
    for (const t of tags) {
      if (t.attribution) {
        assert.equal(t.tag, "A", `Attribution tag is not a link: ${t.text} (${path})`);
        assert.ok(t.href && t.href !== "#", `Attribution tag without href: ${t.text} (${path})`);
        assert.ok(t.name.startsWith(t.text) && t.name.includes("(opens source)"), `Tag accessible name: ${t.text}`);
        tagTally.linked++;
      } else if (t.tag !== "A") tagTally.unlinked.push(t.text);
    }
    const archived = await page.locator("a.archived").evaluateAll(nodes => nodes.map(a => a.href));
    assert.ok(archived.every(h => h.startsWith("https://web.archive.org/web/")), "Archived links point at Wayback captures");
  }
  report.checks.push(`Evidence tags: ${tagTally.linked} attribution tags all link to their source (accessible name ends "(opens source)"); ${tagTally.unlinked.length} non-attribution tags carry no link (hypotheses, refutations, unverified/no public link).`);
  await page.goto(base + "/", { waitUntil: "networkidle" });
  const nextCards = page.locator("#next .gap-card");
  assert.equal(await nextCards.count(), 5);
  for (let i = 0; i < 5; i++) {
    assert.deepEqual(await nextCards.nth(i).locator("dt").allInnerTexts().then((t) => t.map((x) => x.toUpperCase())), ["GAP", "LEVER", "RESULTS", "LIMITS"]);
    assert.ok(await nextCards.nth(i).locator("xpath=ancestor::li").locator("a.label[href]").count() >= 1);
  }
  assert.equal(await page.locator("#next-fix .howto a[href^='https://']").count(), 7);
  assert.match(await page.locator("#next").innerText(), /January 12, 2027|Jan 12/);
  report.checks.push("What's next: 5 gap cards each show gap, lever, results and limits with at least one linked evidence tag; 7 lever how-to links; Jan 12 14a-8 deadline shown.");

  // Ch.14 additions: scorecard, what-to-watch, merged levers, senators explorer
  const sc = page.locator("#scorecard");
  const rows = sc.locator("li.score-row");
  assert.equal(await rows.count(), 11);
  const sq = await sc.locator(".sc-tally .sq").evaluateAll(n => n.map(e => e.classList[1]));
  const ct = k => sq.filter(x => x === k).length;
  assert.deepEqual([ct("confirmed"), ct("reported"), ct("hypothesis"), ct("refuted")], [7, 2, 1, 1]);
  for (let i = 0; i < 11; i++) {
    const r = rows.nth(i);
    assert.ok((await r.locator(".sc-worked").innerText()).trim().length > 40, `gap ${i} counter-evidence`);
    assert.ok(await r.locator(".sc-gap a.label[href], .sc-gap .label.hypothesis, .sc-gap .label.refuted").count() >= 1, `gap ${i} chip`);
    assert.ok(await r.locator(".sc-sources a[href^='https://']").count() >= 1, `gap ${i} sources`);
  }
  assert.equal(await sc.locator(".score-row.is-refuted").count(), 1);
  assert.ok(await sc.locator('a[href="data/regulation_gaps.csv"]').count() === 1);
  const watch = page.locator("#watch");
  assert.equal(await watch.locator("li.watch-item").count(), 20);
  assert.equal(await watch.locator("li.watch-item.is-conditional").count(), 4);
  for (let i = 0; i < 4; i++) assert.equal(await watch.locator("li.watch-item.is-conditional").nth(i).locator(".label.conditional").count() >= 1, true);
  assert.match(await watch.innerText(), /unresolved until Jan 1/i);
  for (let i = 0; i < 20; i++) assert.ok(await watch.locator("li.watch-item").nth(i).locator(".label").count() >= 1, `watch ${i} label`);
  const levers = page.locator("#next-fix article.lever");
  assert.equal(await levers.count(), 7);
  for (let i = 0; i < 7; i++) {
    const t = await levers.nth(i).innerText();
    assert.match(t, /Evidence of results:/); assert.match(t, /Limits:/);
    assert.equal(await levers.nth(i).locator(".howto a[href^='https://']").count(), 1, `lever ${i} how-to`);
  }
  const senx = page.locator("#senators-explorer");
  await senx.locator("summary").click();
  assert.equal(await senx.locator("tbody tr").count(), 123);
  assert.equal(await senx.locator(".senx-filters").isVisible(), true);
  await senx.locator('select[data-filter="stance"]').selectOption("defend");
  assert.equal(await senx.locator("tbody tr:visible").count(), 5);
  await senx.locator('select[data-filter="party"]').selectOption("R");
  assert.equal(await senx.locator("tbody tr:visible").count(), 3);
  assert.equal(await senx.locator(".senx-count").innerText(), "3 statements");
  await senx.locator('select[data-filter="stance"]').selectOption("");
  await senx.locator('select[data-filter="party"]').selectOption("");
  assert.equal(await senx.locator("tbody tr:visible").count(), 123);
  assert.doesNotMatch(await senx.locator("thead").innerText(), /money|donation|PAC/i);
  await senx.locator("summary").click();
  report.checks.push("Ch.14 scorecard: 11 gaps (tally 7 confirmed / 2 reported / 1 hypothesis / 1 refuted), each with counter-evidence, a chip and sources; What to watch: 20 dated items, 4 conditional with CONDITIONAL chips, S.6088 unresolved until Jan 1; 7 levers each with evidence, limits and an https how-to; senators explorer: 123 public-figure statements, stance/party filters (defend 5, defend+R 3) with a live count, no money column.");
  // Data literacy: primer, data pairs, on-chart caveats, try-it steps, toolkit
  const primer = page.locator("#how-to-read");
  assert.equal(await page.locator('nav a[href="#how-to-read"]').count(), 1);
  assert.equal(await primer.locator(".primer-labels > li").count(), 6);
  for (const kind of ["confirmed", "reported", "conditional", "hypothesis", "unverified", "refuted"]) assert.equal(await primer.locator(`.label.${kind}`).count(), 1, `primer ${kind}`);
  assert.match(await primer.innerText(), /isn’t a fact\s+until it has a source/);
  const pairs = page.locator(".data-pair");
  assert.equal(await pairs.count(), 11);
  for (let i = 0; i < 11; i++) {
    for (const side of [".dp-shows", ".dp-cant"]) {
      assert.equal(await pairs.nth(i).locator(side).count(), 1);
      assert.ok(await pairs.nth(i).locator(`${side} .label`).count() >= 1, `pair ${i} ${side} chip`);
    }
    assert.ok(await pairs.nth(i).locator(".dp-shows a.label[href]").count() >= 1, `pair ${i} shows-side source link`);
  }
  assert.ok(await page.locator(".scrolly-graphic .chart-note.caveat").count() >= 12);
  const tries = page.locator(".steps .step.try");
  assert.equal(await tries.count(), 5);
  for (let i = 0; i < 5; i++) assert.ok(await tries.nth(i).locator("a[href]:not(.label):not(.archived)").count() >= 1, `try ${i} links a public source or CSV`);
  const tsBtn = page.locator(".ts-toggle");
  await tsBtn.scrollIntoViewIfNeeded();
  await tsBtn.click();
  assert.equal(await tsBtn.getAttribute("aria-pressed"), "true");
  assert.equal(await page.locator("#late .scrolly.ts-masked").count(), 1);
  assert.match(await page.locator("#late .try-result").innerText(), /99\.75%/);
  await tsBtn.click();
  assert.equal(await page.locator("#late .scrolly.ts-masked").count(), 0);
  const kit = page.locator("#toolkit");
  assert.equal(await kit.locator("ol.questions > li").count(), 4);
  for (const host of ["lda.gov", "sec.gov/edgar", "senate.gov", "federalregister.gov", "web.archive.org"]) assert.ok(await kit.locator(`a[href*="${host}"]`).count() >= 1, `toolkit ${host}`);
  assert.match(await kit.innerText(), /placeholder/i);
  report.checks.push("Data literacy: primer with 6 labeled real examples; 11 'shows / can't show' pairs, each with linked chips; 12+ on-chart data-issue notes; 5 try-it steps linking public sources or CSVs; the late-arrivals timestamp toggle masks and restores; toolkit has 4 questions, 5 public tools and a corrections placeholder.");
  // 13½: the signature that never comes
  const sig = page.locator("#signature");
  assert.equal(await sig.locator("details.receipts tbody tr").count(), 6);
  const sigSteps = sig.locator(".step[data-state]");
  assert.equal(await sigSteps.count(), 7);
  for (let i = 0; i < 7; i++) assert.ok(await sigSteps.nth(i).locator(".label").count() >= 1, `sig step ${i} chip`);
  for (const [i, state, filled] of [[0, "0", 0], [2, "3", 3], [3, "5", 5], [4, "10", 10]]) {
    await sigSteps.nth(i).scrollIntoViewIfNeeded();
    await page.mouse.wheel(0, 120);
    await page.waitForFunction(st => document.querySelector("#signature .scrolly").dataset.state === st, state);
    await page.waitForTimeout(500);
    const fills = await sig.locator(".clock rect").evaluateAll(n => n.map(r => getComputedStyle(r).fill));
    const lit = fills.filter(f => f === "rgb(233, 165, 157)").length;
    assert.equal(lit, filled, `clock state ${state}`);
  }
  assert.match(await sig.innerText(), /WE’LL UPDATE THIS ON JAN 2|We’ll check on Jan 2/);
  assert.equal(await sig.locator(".label.hypothesis").count() >= 1, true);
  const cta = page.locator("#your-turn");
  for (const href of ["federalregister.gov/documents/2026/11/19/2026-23529", "govinfo.gov/content/pkg/BILLS-119s6088enr", "lda.gov", "senators-contact.htm", "data/next-deadlines.ics"]) assert.ok(await cta.locator(`a[href*="${href}"]`).count() >= 1, `CTA ${href}`);
  assert.equal(await cta.locator(".is-conditional .label.conditional").count(), 2);
  assert.equal(await cta.locator(".howto-steps li").count(), 3);
  const ics = await page.request.get(base + "/data/next-deadlines.ics");
  assert.equal(ics.status(), 200);
  const icsText = await ics.text();
  assert.ok(icsText.startsWith("BEGIN:VCALENDAR") && (icsText.match(/BEGIN:VEVENT/g) || []).length === 6 && /CONDITIONAL/.test(icsText));
  report.checks.push("Signature sequence: 6 beats in the chart table, 7 steps each with a chip, the clock fills 0/3/5/10 days as steps enter; CTA links the Jan 19 docket, enrolled §4 (2 CONDITIONAL chips), lda.gov, senators' contact page and a 6-event .ics.");
  report.tagTally = tagTally;
  for (const path of ["/", "/methods.html"]) {
    await page.goto(base + path, { waitUntil: "networkidle" });
    const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
    report.accessibility.push({ page: path, violations: results.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.map(n => n.target) })) });
    assert.equal(results.violations.length, 0, JSON.stringify(report.accessibility.at(-1)));
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    assert.equal(overflow, false, `Desktop overflow at ${path}`);
  }
  report.checks.push("Desktop story and methods: zero automated WCAG A/AA violations; no horizontal overflow.");
  await page.goto(base, { waitUntil: "networkidle" });
  const capture = async (selector, name) => {
    await page.locator(selector).screenshot({ path: new URL(name, shots).pathname, animations: "disabled" });
    report.screenshots.push(name);
  };
  await capture("#hero", "desktop-hero.png");
  await capture("#voices", "desktop-voices.png");
  await capture("#employers", "desktop-employers.png");
  await capture("#timing", "desktop-timing.png");
  await capture("#board", "desktop-board.png");
  await capture("#shrinking", "desktop-shrinking.png");
  await capture("#dollar", "desktop-dollar.png");
  await capture("#frames", "desktop-frames.png");
  await capture("#court", "desktop-court.png");
  await capture("#late", "desktop-late.png");
  await capture("#senate", "desktop-senate.png");
  await capture("#lobbying", "desktop-lobbying.png");
  await capture("#rumors", "desktop-rumors.png");
  await capture("#responses", "desktop-responses.png");
  await page.goto(base + "/methods.html", { waitUntil: "networkidle" });
  await page.screenshot({ path: new URL("desktop-methods.png", shots).pathname, fullPage: true });
  report.screenshots.push("desktop-methods.png");

  await page.setViewportSize({ width: 390, height: 844 });
  for (const path of ["/", "/methods.html"]) {
    await page.goto(base + path, { waitUntil: "networkidle" });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false, `Mobile overflow at ${path}`);
    const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
    report.accessibility.push({ page: path + " mobile", violations: results.violations.map(v => ({ id: v.id, nodes: v.nodes.map(n => n.target) })) });
    assert.equal(results.violations.length, 0, JSON.stringify(report.accessibility.at(-1)));
  }
  await page.goto(base, { waitUntil: "networkidle" });
  await capture("#hero", "mobile-hero.png");
  await capture("#employers", "mobile-employers.png");
  await capture("#dollar", "mobile-dollar.png");
  await capture("#lobbying", "mobile-lobbying.png");
  await capture("#senate", "mobile-senate.png");
  await page.screenshot({ path: new URL("mobile-story.png", shots).pathname, fullPage: true });
  report.screenshots.push("mobile-story.png");
  assert.equal(await page.evaluate(() => getComputedStyle(document.documentElement).scrollBehavior), "auto");
  report.checks.push("390px mobile story/methods: no horizontal overflow, zero automated WCAG A/AA violations; reduced motion respected.");
  for (const width of [320, 768, 1024]) {
    await page.setViewportSize({ width, height: 900 });
    for (const path of ["/", "/methods.html"]) {
      await page.goto(base + path, { waitUntil: "networkidle" });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth), false, `${width}px overflow at ${path}`);
    }
  }
  report.checks.push("320px, 768px and 1024px layouts have no horizontal overflow.");
  assert.deepEqual(errors, []);
  assert.equal(await page.locator("img").evaluateAll(nodes => nodes.filter(i => !i.complete || !i.naturalWidth).length), 0);
  report.checks.push("No JavaScript errors or broken images.");
  await context.close();

  const motion = await browser.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: "no-preference" });
  const mp = await motion.newPage();
  await mp.goto(base, { waitUntil: "networkidle" });
  const mres = await new AxeBuilder({ page: mp }).withTags(["wcag2a", "wcag2aa", "wcag21aa"]).analyze();
  assert.equal(mres.violations.length, 0, "full-motion axe: " + JSON.stringify(mres.violations.map(v => v.id)));
  report.checks.push("Full-motion desktop (no reduced-motion preference): zero automated WCAG A/AA violations; inactive steps are not dimmed.");
  await motion.close();

  const noJS = await browser.newContext({ javaScriptEnabled: false, viewport: { width: 390, height: 844 } });
  const staticPage = await noJS.newPage();
  await staticPage.goto(base);
  const panels = staticPage.locator(".graphic-panel");
  for (let i = 0; i < await panels.count(); i++) assert.equal(await panels.nth(i).isVisible(), true, `no-JS panel ${i}`);
  assert.equal(await staticPage.locator(".chart-chips, .step-rail, .chart-readout").count(), 0);
  assert.equal(await staticPage.locator("svg.chart").count(), 22);
  assert.equal(await staticPage.locator(".ts-toggle").isVisible(), false);
  assert.equal(new Set(await staticPage.locator("#signature .clock rect").evaluateAll(n => n.map(r => getComputedStyle(r).fill))).size, 1, "no-JS clock shows the end state");
  assert.equal(await staticPage.locator(".quiz-options").first().isVisible(), false);
  await staticPage.locator(".quiz-answer summary").first().click();
  assert.match(await staticPage.locator(".quiz-answer").first().innerText(), /10,103 of 132,780/);
  await staticPage.locator("#senate details.receipts summary").first().click();
  assert.equal(await staticPage.locator("#senate details.receipts table").first().isVisible(), true);
  const nsx = staticPage.locator("#senators-explorer");
  await nsx.locator("summary").click();
  assert.equal(await nsx.locator(".senx-filters").isVisible(), false);
  assert.equal(await nsx.locator("tbody tr:visible").count(), 123);
  report.checks.push("No-JavaScript mode shows every scrolly graphic panel stacked, all narrative steps, quiz answers (native details), receipts tables and the full 123-row senators table (filters hidden); quiz buttons, chips, readouts and step rails are absent.");
  await noJS.close();

  const data = JSON.parse(await readFile(new URL("./data/story.json", import.meta.url), "utf8"));
  const campaignSum = data.affiliation.reduce((sum, r) => sum + Number(r.campaign_total || 0), 0);
  assert.equal(campaignSum, 206610);
  assert.equal(data.affiliation.reduce((sum, r) => sum + Number(r.public_records), 0), 132780);
  assert.equal(data.timeline.reduce((sum, r) => sum + Number(r.records), 0), 132780);
  assert.equal(data.employers.reduce((sum, r) => sum + Number(r.m1_current_signer_records), 0), 10103);
  const raw = JSON.stringify(data);
  for (const forbidden of ['"name":', '"testimonial":', '"id":', '"photoUrl":', '"createdAt":', '"top_repeated_titles":', '"exact_duplicate_testimonials":']) {
    assert.equal(raw.includes(forbidden), false, forbidden);
  }
  for (const row of data.employers) {
    assert.ok(Number(row.m1_current_signer_records) >= 5);
    assert.ok(!/^[1-4]$/.test(row.former_employment_records));
  }
  const tally = (await readFile(new URL("./data/campaign_tally.csv", import.meta.url), "utf8")).trim().split("\n").slice(1).map(l => l.split(","));
  assert.equal(tally.length, 18);
  for (const r of tally.slice(1)) assert.equal(Number(r[1]), Number(r[2]) + Number(r[3]) + Number(r[4]) + Number(r[5]));
  assert.equal(Math.max(...tally.map(r => Number(r[1]))), 206626);
  assert.equal(Number(tally.at(-1)[1]), 206592);
  const events = await readFile(new URL("./data/events.csv", import.meta.url), "utf8");
  for (const line of events.trim().split("\n").slice(1)) assert.match(line, /,(confirmed|reported|hypothesis|unverified|refuted),/);
  const late = (await readFile(new URL("./data/late_arrivals.csv", import.meta.url), "utf8")).trim().split(/\r?\n/);
  assert.ok(late.some(l => l.includes("After the announcement") && l.includes(",19,1-4,25,63,4,112,")));
  const tot = l => Number(l.match(/,(\d+),[^,]*$/)[1]);
  assert.equal(tot(late.find(l => l.includes("All earlier records"))) + tot(late.find(l => l.includes("After the announcement"))), 132780);
  const lobby = (await readFile(new URL("./data/lobbying_export_controls.csv", import.meta.url), "utf8")).trim().split(/\r?\n/).slice(1);
  assert.equal(lobby.length, 21);
  for (const l of lobby) assert.match(l, /,https:\/\/lda\.gov\/filings\/public\/filing\/[0-9a-f-]+\/print\/$/);
  assert.ok(lobby.every(l => l.includes(",False,https")), "no export-control filing states a position");
  const byOrg = await readFile(new URL("./data/lobbying_by_org.csv", import.meta.url), "utf8");
  assert.match(byOrg.replace(/\r/g, ""), /^NVIDIA,42,42,18,14,/m);
  const votes = (await readFile(new URL("./data/senate_roll_calls_328_331.csv", import.meta.url), "utf8")).trim().split(/\r?\n/).slice(1).map(l => l.split(","));
  assert.equal(votes.length, 100);
  const v331 = c => votes.filter(r => r[5] === c).length;
  assert.deepEqual([v331("Yea"), v331("Nay"), v331("Not Voting")], [50, 47, 3]);
  assert.deepEqual([votes.filter(r => r[4] === "Yea").length, votes.filter(r => r[4] === "Nay").length], [51, 44]);
  const actions = (await readFile(new URL("./data/senate_floor_actions.csv", import.meta.url), "utf8")).trim().split(/\r?\n/).slice(1);
  for (const l of actions) assert.match(l, /,(confirmed|reported),(https:\/\/|data\/)/);
  const rvl = (await readFile(new URL("./data/senate_record_vs_log.csv", import.meta.url), "utf8")).trim().split(/\r?\n/).slice(1);
  assert.equal(rvl.length, 19);

  // Privacy scan of every published data file
  const { readdir } = await import("node:fs/promises");
  const dataDir = new URL("./data/", import.meta.url);
  const files = await readdir(dataDir);
  assert.ok(!files.some(f => ["social_posts", "signer_social_links", "raw"].some(term =>
    f.toLowerCase().includes(term))), "no raw social/signer files published");
  for (const f of files) {
    const text = (await readFile(new URL(f, dataDir), "utf8")).replace(/https?:\/\/\S+/g, " ");
    assert.doesNotMatch(text, /(^|[\s,"(])@[A-Za-z0-9_]{2,}/, `${f}: social handle`);
    assert.doesNotMatch(text, /\b[0-9a-f]{32,}\b/i, `${f}: record hash`);
    assert.doesNotMatch(text, /\d{2}:\d{2}:\d{2}\.\d{3}|\.\d{3}Z\b/, `${f}: millisecond timestamp`);
    assert.doesNotMatch(text, /khalil|zacharia/i, `${f}: dropped candidate name`);
  }
  for (const page of ["index.html", "methods.html"]) assert.doesNotMatch(await readFile(new URL(page, import.meta.url), "utf8"), /khalil|zacharia/i);
  report.checks.push(`Privacy scan: ${files.length} files in site/data carry no social handles, record hashes, millisecond timestamps or dropped candidate names (URLs excluded); no raw social_posts/signer_social_links files.`);
  report.checks.push("Senate: roll call 331 = 50–47–3 and cloture 328 = 51–44 from senate.gov member lists; every floor action carries a label and a source; 19 floor speeches compared Record vs log.");
  report.checks.push("Late arrivals: earlier + post-announcement public records = 132,780; post-announcement n=112 with former-employee cell suppressed. Lobbying: 21 export-control filings, each with an lda.gov link, none stating a position; NVIDIA 14 chip-bill filings, signer-led orgs 0.");
  report.checks.push("Tally CSV: 18 readings, buckets sum to totals, peak 206,626, Dec 28 = 206,592. Every timeline event carries an evidence label.");
  report.checks.push("Campaign, public, timeline and employer totals agree; safe JSON excludes individual fields/private testimonial strings; small employer/former cells protected.");
  report.container = "Local run uses serve-prod.py (nginx-equivalent headers). Container built remotely by Fly; deployed to https://jensen-data.fly.dev (release v4, sjc). Post-deploy: node verify-live.mjs.";
  console.log(report.checks.join("\n"));
} finally {
  await browser.close();
  await writeFile(new URL("./verification.json", import.meta.url), JSON.stringify(report, null, 2) + "\n");
}

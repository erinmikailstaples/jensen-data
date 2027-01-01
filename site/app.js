(() => {
  document.documentElement.classList.add("js");
  document.querySelectorAll("[data-quiz]").forEach((q) => {
    const buttons = [...q.querySelectorAll(".quiz-options button")];
    const feedback = q.querySelector(".quiz-feedback");
    const answer = q.querySelector(".quiz-answer");
    buttons.forEach((b) => b.setAttribute("aria-pressed", "false"));
    buttons.forEach((button) => button.addEventListener("click", () => {
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b === button)));
      const right = button.dataset.correct === "true";
      feedback.textContent = (right ? "Yes. " : "Nope. ") + answer.querySelector("p").textContent.replace(/Confirmed.*$/, "").trim();
      answer.open = true;
    }));
  });
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const NS = "http://www.w3.org/2000/svg";
  const num = (el, attr) => parseFloat(el.getAttribute(attr) || "0");
  const wrapRow = (svg, key, members, readout) => {
    const g = document.createElementNS(NS, "g");
    g.setAttribute("class", "mark-row");
    g.dataset.key = key;
    g.dataset.readout = readout;
    svg.insertBefore(g, members[0]);
    members.forEach((m) => g.appendChild(m));
    return g;
  };
  // Group a static chart's marks into rows so they can be highlighted.
  const buildRows = (svg) => {
    const kids = [...svg.children];
    const reds = kids.filter((k) => k.tagName === "rect" && k.getAttribute("fill") === "#b92d22");
    if (kids.filter((k) => k.tagName === "rect").length > 200 && reds.length) {
      const rest = kids.filter((k) => k.tagName === "rect" && !reds.includes(k));
      return [
        wrapRow(svg, "Forfeited", reds, "Red square: about $189M of unvested equity forfeited."),
        wrapRow(svg, "Rest of the stake", rest, "Dark squares: the rest of a stake reported at about $108B."),
      ];
    }
    const isLabel = (k) => k.tagName === "text" && num(k, "x") <= 10 && k.getAttribute("text-anchor") !== "end";
    if (kids.some((k, i) => isLabel(k) && kids[i + 1]?.tagName === "rect")) {
      const groups = [];
      kids.forEach((k) => {
        if (isLabel(k)) groups.push([k]);
        else if (groups.length && k.tagName !== "line") groups[groups.length - 1].push(k);
      });
      return groups.filter((g) => g.some((k) => k.tagName === "rect")).map((g) => {
        const label = g[0].textContent.trim();
        const values = g.slice(1).filter((k) => k.tagName === "text").map((k) => k.textContent.trim());
        return wrapRow(svg, label, g, g[0].dataset.readout || (values.length ? `${label}: ${values.join(" · ")}` : label));
      });
    }
    const bars = kids.filter((k) => k.tagName === "rect" && num(k, "width") < 80 && num(k, "height") > 0);
    if (bars.length < 3) return [];
    const columns = new Map();
    bars.forEach((b) => {
      const x = num(b, "x");
      if (!columns.has(x)) columns.set(x, { x, w: num(b, "width"), members: [] });
      columns.get(x).members.push(b);
    });
    const cols = [...columns.values()];
    kids.filter((k) => k.tagName === "text").forEach((t) => {
      const tx = num(t, "x");
      const col = cols.find((c) => tx >= c.x && tx <= c.x + c.w);
      if (col) col.members.push(t);
    });
    return cols.filter((c) => c.members.some((m) => m.tagName === "text")).map((c) => {
      const texts = c.members.filter((m) => m.tagName === "text").sort((a, b) => num(b, "y") - num(a, "y"));
      const label = texts[0].textContent.trim();
      const values = texts.slice(1).map((t) => t.textContent.trim());
      const ordered = [...svg.children].filter((k) => c.members.includes(k));
      return wrapRow(svg, label, ordered, values.length ? `${label}: ${values.join(" · ")}` : label);
    });
  };
  const matches = (key, focus) => focus.split("|").some((f) => key === f || key.startsWith(f));
  const charts = new Map();
  document.querySelectorAll(".scrolly .graphic-panel svg.chart").forEach((svg, i) => {
    const rows = buildRows(svg);
    if (!rows.length) return;
    const panel = svg.closest(".graphic-panel");
    const readout = document.createElement("p");
    readout.className = "chart-readout";
    readout.setAttribute("aria-live", "polite");
    readout.textContent = "Hover, tap or pick a bar to read it.";
    const chips = document.createElement("div");
    chips.className = "chart-chips";
    chips.setAttribute("role", "group");
    chips.setAttribute("aria-label", "Highlight part of this chart");
    const state = { svg, rows, readout, chips, pinned: null };
    const paint = (focus, announce) => {
      const on = focus ? rows.filter((r) => matches(r.dataset.key, focus)) : [];
      svg.classList.toggle("has-focus", on.length > 0);
      rows.forEach((r) => r.classList.toggle("is-focus", on.includes(r)));
      chips.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", String(on.some((r) => r.dataset.key === b.dataset.key))));
      if (announce !== false) readout.textContent = !on.length ? "Hover, tap or pick a bar to read it." : on.length > 2 ? `Highlighted: ${on.map((r) => r.dataset.key).join(", ")}. Pick one to read its numbers.` : on.map((r) => r.dataset.readout).join(" / ");
    };
    state.paint = paint;
    rows.forEach((r) => {
      const b = document.createElement("button");
      b.type = "button";
      b.dataset.key = r.dataset.key;
      b.textContent = r.dataset.key;
      b.setAttribute("aria-pressed", "false");
      b.addEventListener("click", () => {
        state.pinned = state.pinned === r.dataset.key ? null : r.dataset.key;
        paint(state.pinned || state.stepFocus);
      });
      chips.appendChild(b);
      r.addEventListener("pointerenter", () => paint(r.dataset.key));
      r.addEventListener("pointerleave", () => paint(state.pinned || state.stepFocus));
      r.addEventListener("click", () => {
        state.pinned = state.pinned === r.dataset.key ? null : r.dataset.key;
        paint(state.pinned || state.stepFocus);
      });
    });
    const title = svg.closest("figure")?.querySelector("figcaption")?.firstChild?.textContent.trim();
    const table = title && [...(panel.closest("section") || document).querySelectorAll("table")].find((t) => t.caption?.textContent.trim() === title);
    if (table) {
      const heads = [...table.querySelectorAll("thead th")].map((th) => th.textContent.trim());
      rows.forEach((r) => {
        const key = r.dataset.key;
        const tr = [...table.querySelectorAll("tbody tr")].find((row) => {
          const first = row.cells[0]?.textContent.trim() || "";
          return first === key || (/^\d{1,2}$/.test(key) && first.endsWith(`-${key.padStart(2, "0")}`));
        });
        if (!tr) return;
        const cells = [...tr.cells].map((c) => c.textContent.trim());
        r.dataset.readout = `${cells[0]}: ` + cells.slice(1).map((c, i) => `${heads[i + 1] || ""} ${c}`.trim()).join(" · ");
      });
    }
    const fig = svg.closest("figure") || panel;
    fig.appendChild(readout);
    if (rows.length <= 14) fig.appendChild(chips);
    charts.set(panel, state);
  });

  const narrow = window.matchMedia("(max-width: 650px)");
  document.querySelectorAll("[data-scrolly]").forEach((scrolly, n) => {
    const panels = [...scrolly.querySelectorAll("[data-graphic]")];
    const steps = [...scrolly.querySelectorAll(".step[data-show]")];
    if (!steps.length) return;
    const graphic = scrolly.querySelector(".scrolly-graphic");
    const rail = document.createElement("nav");
    rail.className = "step-rail";
    const heading = scrolly.closest("section")?.querySelector("h2");
    rail.setAttribute("aria-label", `Steps${heading ? `: ${heading.textContent.trim()}` : ""}`);
    const railButtons = steps.map((step, i) => {
      step.tabIndex = -1;
      const b = document.createElement("button");
      b.type = "button";
      const label = step.querySelector(".step-number")?.textContent.trim() || String(i + 1);
      b.textContent = String(i + 1);
      b.setAttribute("aria-label", `Go to step ${label}`);
      b.addEventListener("click", () => {
        step.scrollIntoView({ block: "center", behavior: reduceMotion.matches ? "auto" : "smooth" });
        step.focus({ preventScroll: true });
        show(step);
      });
      rail.appendChild(b);
      return b;
    });
    graphic.appendChild(rail);
    const progress = document.createElement("div");
    progress.className = "step-progress";
    progress.setAttribute("aria-hidden", "true");
    const bar = document.createElement("span");
    progress.appendChild(bar);
    graphic.appendChild(progress);
    const show = (step) => {
      if (!panels.some((p) => p.dataset.graphic === step.dataset.show)) throw new Error(`Unknown graphic: ${step.dataset.show}`);
      steps.forEach((s, i) => {
        s.classList.toggle("is-active", s === step);
        railButtons[i].toggleAttribute("aria-current", s === step);
        if (s === step) railButtons[i].setAttribute("aria-current", "step");
      });
      panels.forEach((p) => {
        const on = p.dataset.graphic === step.dataset.show;
        p.hidden = !on;
        p.classList.toggle("is-active", on);
        const chart = charts.get(p);
        if (chart && on) {
          chart.stepFocus = step.dataset.focus || null;
          chart.pinned = null;
          chart.paint(chart.stepFocus);
        }
      });
      scrolly.dataset.active = step.dataset.show;
      scrolly.dataset.state = step.dataset.state || "";
      bar.style.transform = `scaleX(${(steps.indexOf(step) + 1) / steps.length})`;
    };
    show(steps[0]);
    steps.forEach((s) => s.addEventListener("focusin", () => show(s)));
    if ("IntersectionObserver" in window) {
      const observer = new IntersectionObserver((entries) => {
        entries.filter((e) => e.isIntersecting).forEach((e) => show(e.target));
      }, { rootMargin: narrow.matches ? "-60% 0px -22% 0px" : "-40% 0px -40% 0px", threshold: 0 });
      steps.forEach((s) => observer.observe(s));
    }
  });
})();

(() => {
  document.querySelectorAll(".ts-toggle").forEach((btn) => {
    const scrolly = btn.closest(".scrolly");
    const result = btn.parentElement.querySelector(".try-result");
    const off = result ? result.textContent : "";
    btn.hidden = false;
    btn.addEventListener("click", () => {
      const on = btn.getAttribute("aria-pressed") !== "true";
      btn.setAttribute("aria-pressed", String(on));
      btn.textContent = on ? "Show unverified timestamps" : "Hide unverified timestamps";
      scrolly.classList.toggle("ts-masked", on);
      if (result) result.textContent = on ? "Hidden. What's left: the archived tallies, 99.75% of the peak before Nov 23. The daily and hourly splits are gone." : off;
    });
  });
})();

(function () {
  var box = document.getElementById("senators-explorer");
  if (!box) return;
  var wrap = box.querySelector(".senx-filters"), count = box.querySelector(".senx-count");
  var rows = Array.prototype.slice.call(box.querySelectorAll("tbody tr"));
  var sels = Array.prototype.slice.call(box.querySelectorAll("select[data-filter]"));
  wrap.hidden = false;
  function apply() {
    var n = 0;
    rows.forEach(function (r) {
      var ok = sels.every(function (s) { return !s.value || r.dataset[s.dataset.filter] === s.value; });
      r.hidden = !ok; if (ok) n++;
    });
    count.textContent = n + (n === 1 ? " statement" : " statements");
  }
  sels.forEach(function (s) { s.addEventListener("change", apply); });
})();

/* MFG-CP-03: Operations Overview Dashboard (W8D2 · S3-T36)
   Uses ES6+ destructuring, filter/map/reduce/find/sort, and ?. / ??
   to summarize all four core tables: lot, production_order, serial, genealogy_link. */

const THEME_KEY = "mfg_cp03_theme";
const DONUT_CIRC = 339.29;

/* ---------- Theme Toggle ---------- */

const applyTheme = (mode) => {
  const clean = mode === "light" ? "light" : "dark";
  document.documentElement.setAttribute("data-theme", clean);
  document.documentElement.setAttribute("data-bs-theme", clean);
  localStorage.setItem(THEME_KEY, clean);

  const btn = document.getElementById("themeToggleBtn");
  if (btn) {
    const isDark = clean === "dark";
    btn.textContent = isDark ? "Light Mode" : "Dark Mode";
    btn.setAttribute("aria-pressed", String(isDark));
  }
};

/* ---------- Formatting & Array Helpers ---------- */

const countByKey = (rows, key) =>
  rows.reduce((acc, row) => {
    const bucket = String(row?.[key] ?? "unknown").toLowerCase();
    acc[bucket] = (acc[bucket] ?? 0) + 1;
    return acc;
  }, {});

const fmtQty = (qty, unit) => {
  const n = Number(qty);
  const txt = Number.isFinite(n)
    ? Number.isInteger(n)
      ? String(n)
      : n.toFixed(3)
    : String(qty ?? "-");
  return unit ? `${txt} ${unit}` : txt;
};

const renderBreakdownChips = (containerId, entries) => {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = "";

  entries.forEach(({ label, count, tone }) => {
    const chip = document.createElement("span");
    chip.className = `dist-chip chip-${tone}`;
    chip.textContent = `${label}: ${count}`;
    el.appendChild(chip);
  });
};

const setLegend = (id, count, total) => {
  const pct = total > 0 ? Math.round((count / total) * 100) : 0;
  document.getElementById(id).textContent = `${count} (${pct}%)`;
};

/* ---------- Render 4-Table Cards (S3-T36) ---------- */

const renderFourTableCards = ({ lots, orders, serials, links, linksIsFallback }) => {
  // 1. lot table
  const lotCounts = countByKey(lots, "status");
  const lotDirect = lotCounts.available ?? 0;
  const lotReleased = lotCounts.released ?? 0;
  const lotHold = lotCounts.hold ?? 0;
  const lotConsumed = lotCounts.consumed ?? 0;
  const lotDepleted = lotCounts.depleted ?? 0;

  document.getElementById("tblLotTotal").textContent = String(lots.length);
  document.getElementById("tblLotSub").textContent = `${lotDirect + lotReleased} usable stock · ${lotHold} on hold`;
  renderBreakdownChips("tblLotChips", [
    { label: "available", count: lotDirect, tone: "ok" },
    { label: "released", count: lotReleased, tone: "info" },
    { label: "hold", count: lotHold, tone: "err" },
    { label: "consumed", count: lotConsumed, tone: "warn" },
    { label: "depleted", count: lotDepleted, tone: "neutral" },
  ]);

  // 2. production_order table
  const poCounts = countByKey(orders, "status");
  const poPlanned = poCounts.planned ?? 0;
  const poInProg = poCounts.in_progress ?? 0;
  const poDone = poCounts.completed ?? 0;
  const totalPlannedUnits = orders.reduce((sum, o) => sum + (Number(o?.qty_planned) || 0), 0);

  document.getElementById("tblPoTotal").textContent = String(orders.length);
  document.getElementById("tblPoSub").textContent = `${Number.isInteger(totalPlannedUnits) ? totalPlannedUnits : totalPlannedUnits.toFixed(1)} planned units`;
  renderBreakdownChips("tblPoChips", [
    { label: "planned", count: poPlanned, tone: "info" },
    { label: "in_progress", count: poInProg, tone: "warn" },
    { label: "completed", count: poDone, tone: "ok" },
  ]);

  // 3. serial table
  const serCounts = countByKey(serials, "status");
  const serInStock = serCounts.in_stock ?? 0;
  const serProduced = serCounts.produced ?? 0;
  const serShipped = serCounts.shipped ?? 0;
  const serRecalled = serCounts.recalled ?? 0;
  const serScrapped = serCounts.scrapped ?? 0;

  document.getElementById("tblSerTotal").textContent = String(serials.length);
  document.getElementById("tblSerSub").textContent = `${serInStock + serProduced} on-site · ${serShipped} shipped`;
  renderBreakdownChips("tblSerChips", [
    { label: "in_stock", count: serInStock, tone: "ok" },
    { label: "produced", count: serProduced, tone: "info" },
    { label: "shipped", count: serShipped, tone: "teal" },
    { label: "recalled", count: serRecalled, tone: "err" },
    { label: "scrapped", count: serScrapped, tone: "neutral" },
  ]);

  // 4. genealogy_link table
  const linkCounts = countByKey(links, "link_type");
  const lkConsume = linkCounts.consume ?? 0;
  const lkSplit = linkCounts.split ?? 0;
  const lkMerge = linkCounts.merge ?? 0;
  const lkPack = linkCounts.pack ?? 0;
  const lkShip = linkCounts.ship ?? 0;
  const lkCorrection = linkCounts.correction ?? 0;

  document.getElementById("tblLinkTotal").textContent = linksIsFallback ? `~${links.length}` : String(links.length);
  document.getElementById("tblLinkSub").textContent = linksIsFallback
    ? "Consume links only — restart Flask for full /trace/links count"
    : "Append-only edges across all operations (R-04)";
  renderBreakdownChips("tblLinkChips", [
    { label: "consume", count: lkConsume, tone: "warn" },
    { label: "split", count: lkSplit, tone: "info" },
    { label: "merge", count: lkMerge, tone: "purple" },
    { label: "pack", count: lkPack, tone: "teal" },
    { label: "ship", count: lkShip, tone: "ok" },
    ...(lkCorrection > 0 ? [{ label: "correction", count: lkCorrection, tone: "err" }] : []),
  ]);
};

/* ---------- Render Donut Gauge & Recent Lots ---------- */

const renderDonutAndRecentLots = (lots) => {
  const counts = countByKey(lots, "status");
  const avail = counts.available ?? 0;
  const rel = counts.released ?? 0;
  const hold = counts.hold ?? 0;
  const closed = (counts.depleted ?? 0) + (counts.consumed ?? 0);
  const total = lots.length;
  const ready = avail + rel;
  const readyPct = total > 0 ? Math.round((ready / total) * 100) : 0;

  document.getElementById("ovReadyPct").textContent = `${readyPct}%`;
  const nowTxt = new Date().toLocaleTimeString("en-IN", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
  document.getElementById("ovLastSync").textContent = `Last synced at ${nowTxt} IST`;

  setLegend("legAvail", avail, total);
  setLegend("legRel", rel, total);
  setLegend("legHold", hold, total);
  setLegend("legClosed", closed, total);

  const segments = [
    { el: "segAvail", bar: "barAvail", n: avail },
    { el: "segRel", bar: "barRel", n: rel },
    { el: "segHold", bar: "barHold", n: hold },
    { el: "segClosed", bar: "barClosed", n: closed },
  ];

  let offset = 0;
  segments.forEach(({ el, bar, n }) => {
    const len = total > 0 ? (n / total) * DONUT_CIRC : 0;
    const pct = total > 0 ? (n / total) * 100 : 0;
    const circle = document.getElementById(el);
    circle.setAttribute("stroke-dasharray", `${len.toFixed(2)} ${DONUT_CIRC}`);
    circle.setAttribute("stroke-dashoffset", (-offset).toFixed(2));
    document.getElementById(bar).style.width = `${pct.toFixed(2)}%`;
    offset += len;
  });

  // Recent lots table (top 6 by received_at descending)
  const tbody = document.getElementById("recentLotsBody");
  tbody.innerHTML = "";

  if (total === 0) {
    tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted-custom py-4">No lots recorded yet.</td></tr>';
    return;
  }

  const recent = [...lots]
    .sort((a, b) => (Date.parse(b?.received_at ?? "") || 0) - (Date.parse(a?.received_at ?? "") || 0))
    .slice(0, 6);

  recent.forEach(({ lot_id, item_id, quantity, unit, supplier_id, status }) => {
    const tr = document.createElement("tr");

    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell";
    tdId.textContent = lot_id ?? "-";

    const tdItem = document.createElement("td");
    tdItem.textContent = item_id ?? "-";

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    tdQty.textContent = fmtQty(quantity, unit);

    const tdSup = document.createElement("td");
    tdSup.textContent = supplier_id ?? "-";

    const tdSt = document.createElement("td");
    const stack = document.createElement("div");
    stack.className = "status-stack";
    const s = String(status ?? "unknown").toLowerCase();
    const badge = document.createElement("span");
    if (s === "released") {
      badge.className = "status-badge status-available";
      badge.textContent = "available";
    } else {
      const ok = ["available", "hold", "consumed", "depleted"].includes(s);
      badge.className = `status-badge ${ok ? `status-${s}` : "text-bg-secondary"}`;
      badge.textContent = s;
    }
    stack.appendChild(badge);
    if (s === "released") {
      const sub = document.createElement("span");
      sub.className = "status-sublabel";
      sub.textContent = "released";
      stack.appendChild(sub);
    }
    tdSt.appendChild(stack);

    tr.append(tdId, tdItem, tdQty, tdSup, tdSt);
    tbody.appendChild(tr);
  });
};

/* ---------- Main Fetch Orchestration ---------- */

const refreshOverview = async () => {
  const pill = document.getElementById("apiHealthBadge");
  const btn = document.getElementById("refreshOverviewBtn");
  btn.disabled = true;

  const [healthRes, lotsRes, posRes, serRes, linksRes] = await Promise.all([
    apiRequest("/health"),
    apiRequest("/lots"),
    apiRequest("/production-orders"),
    apiRequest("/serials"),
    apiRequest("/trace/links"),
  ]);
  btn.disabled = false;

  if (healthRes.ok) {
    pill.className = "api-pill is-online";
    pill.textContent = "API Online · :5000";
  } else {
    pill.className = "api-pill is-offline";
    pill.textContent = "API Offline";
  }

  if (!lotsRes.ok) {
    document.getElementById("ovLastSync").textContent = "Start Flask API on :5000";
    document.getElementById("recentLotsBody").innerHTML =
      '<tr><td colspan="5" class="text-center text-danger py-4">Could not reach Flask API (:5000).</td></tr>';
    return;
  }

  const lots = Array.isArray(lotsRes.data?.lots) ? lotsRes.data.lots : [];
  const orders = Array.isArray(posRes.data?.production_orders) ? posRes.data.production_orders : [];
  const serials = Array.isArray(serRes.data?.serials) ? serRes.data.serials : [];

  // Fallback to consumed_by_po links if Flask hasn't restarted with /trace/links yet
  let links = [];
  let linksIsFallback = false;
  if (linksRes.ok && Array.isArray(linksRes.data?.genealogy_links)) {
    links = linksRes.data.genealogy_links;
  } else {
    linksIsFallback = true;
    const byPo = posRes.data?.consumed_by_po ?? {};
    links = Object.values(byPo).flat();
  }

  renderFourTableCards({ lots, orders, serials, links, linksIsFallback });
  renderDonutAndRecentLots(lots);
};

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  document.getElementById("themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  document.getElementById("refreshOverviewBtn").addEventListener("click", refreshOverview);
  refreshOverview();
});
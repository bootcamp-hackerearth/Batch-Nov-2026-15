/* MFG-CP-03: Backward Trace UI (S3-T27)
   Connects to:
     GET /api/v1/trace/backward/{target_id}
     GET /api/v1/lots (quick picker + unit lookup)
     GET /api/v1/serials (quick picker)
   Also provides shared formatting/UI helpers reused by trace-forward.js. */

const THEME_KEY = "mfg_cp03_theme";

let cachedLots = [];
let cachedSerials = [];
let currentPayload = null;
let toastHideTimer = null;

/* ---------- Theme Sync ---------- */

function applyTheme(mode) {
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
}

/* ---------- Alerts & Toast ---------- */

function showStatus(message, type = "info") {
  const el = document.getElementById("statusAlert");
  el.className = `alert alert-${type}`;
  el.textContent = message;
}

function clearStatus() {
  const el = document.getElementById("statusAlert");
  el.className = "alert d-none";
  el.textContent = "";
}

function hideSuccessToast() {
  const toastEl = document.getElementById("successToast");
  if (!toastEl) return;
  if (toastHideTimer) {
    clearTimeout(toastHideTimer);
    toastHideTimer = null;
  }
  toastEl.classList.remove("is-visible");
  toastEl.setAttribute("aria-hidden", "true");
}

function showSuccessToast(title, subtitle = "") {
  const toastEl = document.getElementById("successToast");
  if (!toastEl) return;
  if (toastHideTimer) {
    clearTimeout(toastHideTimer);
    toastHideTimer = null;
  }
  document.getElementById("successToastTitle").textContent = title;
  document.getElementById("successToastSub").textContent = subtitle;

  toastEl.classList.remove("is-visible");
  void toastEl.offsetWidth;
  toastEl.setAttribute("aria-hidden", "false");
  toastEl.classList.add("is-visible");
  toastHideTimer = setTimeout(hideSuccessToast, 2500);
}

function extractApiError(data, status) {
  if (data && typeof data === "object") {
    const rule = typeof data.rule === "string" && data.rule.trim() ? `[${data.rule}] ` : "";
    if (typeof data.message === "string" && data.message.trim()) return `${rule}${data.message}`;
    if (typeof data.error === "string" && data.error.trim()) return `${rule}${data.error}`;
  }
  return `Request failed with HTTP ${status}.`;
}

/* ---------- Formatting Helpers ---------- */

function debounce(fn, delayMs = 300) {
  let timerId = null;
  return (...args) => {
    clearTimeout(timerId);
    timerId = setTimeout(() => fn(...args), delayMs);
  };
}

function formatNum(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return String(value ?? "-");
  return Number.isInteger(n) ? String(n) : n.toFixed(3);
}

function formatQtyWithUnit(qty, unit) {
  return unit ? `${formatNum(qty)} ${unit}` : formatNum(qty);
}

function formatDateTimeIST(iso) {
  if (!iso) return "—";
  const raw = String(iso).trim();
  const normalized = /[zZ]|[+\-]\d\d:\d\d$/.test(raw) ? raw : `${raw}Z`;
  const dt = new Date(normalized);
  if (Number.isNaN(dt.getTime())) return raw;
  return dt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function unitForLot(lotId) {
  const found = cachedLots.find((l) => l.lot_id === lotId);
  return found?.unit || "";
}

function makeStatusBadgeElement(statusStr, isLot = false) {
  const clean = String(statusStr || "unknown").toLowerCase();
  if (isLot && clean === "released") {
    const wrap = document.createElement("div");
    wrap.className = "status-stack";
    const badge = document.createElement("span");
    badge.className = "status-badge status-available";
    badge.textContent = "available";
    const sub = document.createElement("span");
    sub.className = "status-sublabel";
    sub.textContent = "released";
    wrap.append(badge, sub);
    return wrap;
  }

  const allowed = new Set([
    "available", "hold", "consumed", "depleted",
    "planned", "in_progress", "completed",
    "produced", "in_stock", "shipped", "recalled", "scrapped",
  ]);
  const badge = document.createElement("span");
  badge.className = `status-badge ${allowed.has(clean) ? `status-${clean}` : "text-bg-secondary"}`;
  badge.textContent = clean.replace("_", " ");
  return badge;
}

function emptyRow(colSpan, text) {
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = colSpan;
  td.className = "text-center text-muted-custom py-4";
  td.textContent = text;
  tr.appendChild(td);
  return tr;
}

/* ---------- Quick Pickers ---------- */

async function loadPickers() {
  const [lotRes, serRes] = await Promise.all([
    apiRequest("/lots"),
    apiRequest("/serials"),
  ]);

  if (lotRes.ok) cachedLots = Array.isArray(lotRes.data?.lots) ? lotRes.data.lots : [];
  if (serRes.ok) cachedSerials = Array.isArray(serRes.data?.serials) ? serRes.data.serials : [];

  const datalist = document.getElementById("targetSuggestions");
  datalist.innerHTML = "";

  const serSel = document.getElementById("quickSerialSelect");
  serSel.innerHTML = '<option value="">— Serials —</option>';
  for (const s of cachedSerials) {
    const opt = document.createElement("option");
    opt.value = s.serial_no;
    opt.textContent = `${s.serial_no} (${s.item_id})`;
    serSel.appendChild(opt);

    const dl = document.createElement("option");
    dl.value = s.serial_no;
    dl.label = `Serial · ${s.item_id}`;
    datalist.appendChild(dl);
  }

  const lotSel = document.getElementById("quickLotSelect");
  lotSel.innerHTML = '<option value="">— Lots —</option>';
  for (const l of cachedLots) {
    const opt = document.createElement("option");
    opt.value = l.lot_id;
    opt.textContent = `${l.lot_id} (${formatQtyWithUnit(l.quantity, l.unit)})`;
    lotSel.appendChild(opt);

    const dl = document.createElement("option");
    dl.value = l.lot_id;
    dl.label = `Lot · ${l.item_id}`;
    datalist.appendChild(dl);
  }
}

/* ---------- Render Results ---------- */

function renderTargetSummary(data) {
  const card = document.getElementById("targetSummaryCard");
  card.innerHTML = "";

  const topRow = document.createElement("div");
  topRow.className = "d-flex flex-column flex-lg-row justify-content-between align-items-lg-center gap-3";

  const left = document.createElement("div");
  const ey = document.createElement("div");
  ey.className = "d-flex flex-wrap align-items-center gap-2 mb-2";
  const typeBadge = document.createElement("span");
  typeBadge.className = "link-pill " + (data.target_type === "serial" ? "link-pack" : "link-split");
  typeBadge.textContent = data.target_type === "serial" ? "Finished Serial" : "Material Lot";
  const idLabel = document.createElement("span");
  idLabel.className = "page-title-eyebrow";
  idLabel.textContent = "Backward Trace Target";
  ey.append(typeBadge, idLabel);

  const heading = document.createElement("h2");
  heading.className = "h3 fw-bold mono mb-1 text-break";
  heading.textContent = data.target_id || "-";

  const meta = document.createElement("div");
  meta.className = "text-secondary-custom small";
  const t = data.target || {};
  if (data.target_type === "serial") {
    meta.textContent = `Item: ${t.item_id || "-"} · PO: ${t.po_id || "-"} · Direct Lot: ${t.lot_id || "None"} · Produced: ${formatDateTimeIST(t.produced_at)}`;
  } else {
    meta.textContent = `Item: ${t.item_id || "-"} · Lot No: ${t.lot_number || "-"} · Supplier: ${t.supplier_id || "-"} · Qty: ${formatQtyWithUnit(t.quantity, t.unit)} · Received: ${formatDateTimeIST(t.received_at)}`;
  }

  left.append(ey, heading, meta);

  const right = document.createElement("div");
  right.className = "flex-shrink-0";
  right.appendChild(makeStatusBadgeElement(t.status, data.target_type === "lot"));

  topRow.append(left, right);
  card.appendChild(topRow);
}

function renderFlowStrip(data) {
  const strip = document.getElementById("traceFlowStrip");
  strip.innerHTML = "";

  const roots = Array.isArray(data.root_raw_lots) ? data.root_raw_lots : [];
  const upstream = Array.isArray(data.upstream_lots) ? data.upstream_lots : [];
  const pos = Array.isArray(data.production_orders) ? data.production_orders : [];
  const rootSet = new Set(roots.map((r) => r.lot_id));
  const midLots = upstream.filter((l) => !rootSet.has(l.lot_id) && l.lot_id !== data.target_id);

  const buildNode = (title, items, cls = "") => {
    const node = document.createElement("div");
    node.className = `chain-node ${cls}`;
    const hdr = document.createElement("div");
    hdr.className = "page-title-eyebrow mb-2";
    hdr.textContent = title;
    node.appendChild(hdr);

    if (items.length === 0) {
      const none = document.createElement("div");
      none.className = "small text-muted-custom";
      none.textContent = "None in path";
      node.appendChild(none);
    } else {
      const wrap = document.createElement("div");
      wrap.className = "d-flex flex-wrap gap-1";
      items.forEach((txt) => {
        const chip = document.createElement("span");
        chip.className = "module-state-plan";
        chip.style.textTransform = "none";
        chip.textContent = txt;
        wrap.appendChild(chip);
      });
      node.appendChild(wrap);
    }
    return node;
  };

  const makeArrow = () => {
    const arr = document.createElement("div");
    arr.className = "chain-arrow";
    arr.setAttribute("aria-hidden", "true");
    arr.textContent = "→";
    return arr;
  };

  strip.appendChild(
    buildNode(
      "Origin / Root Raw Lots",
      roots.map((r) => `${r.lot_id} (${r.supplier_id || "?"})`),
      "is-root"
    )
  );
  if (midLots.length > 0) {
    strip.appendChild(makeArrow());
    strip.appendChild(
      buildNode(
        "Intermediate Lots",
        midLots.map((m) => m.lot_id)
      )
    );
  }
  if (pos.length > 0) {
    strip.appendChild(makeArrow());
    strip.appendChild(
      buildNode(
        "Production Orders",
        pos.map((p) => `${p.po_id} (${p.item_id})`)
      )
    );
  }
  strip.appendChild(makeArrow());
  strip.appendChild(
    buildNode(
      data.target_type === "serial" ? "Target Serial" : "Target Lot",
      [data.target_id || "-"],
      "is-target"
    )
  );
}

function renderRootAndUpstreamTables(data) {
  const roots = Array.isArray(data.root_raw_lots) ? data.root_raw_lots : [];
  const upstream = Array.isArray(data.upstream_lots) ? data.upstream_lots : [];
  const rootSet = new Set(roots.map((r) => r.lot_id));

  document.getElementById("rootLotsCount").textContent = String(roots.length);
  const rootBody = document.getElementById("rootLotsBody");
  rootBody.innerHTML = "";
  if (roots.length === 0) {
    rootBody.appendChild(emptyRow(5, "No root raw material lots found."));
  } else {
    for (const lot of roots) {
      const tr = document.createElement("tr");
      const tdId = document.createElement("td");
      tdId.className = "lot-id-cell";
      tdId.textContent = lot.lot_id || "-";

      const tdItem = document.createElement("td");
      tdItem.textContent = lot.item_id || "-";

      const tdSup = document.createElement("td");
      tdSup.textContent = lot.supplier_id || "-";
      if (lot.supplier_lot_no) {
        const sub = document.createElement("div");
        sub.className = "supplier-ref";
        sub.textContent = `Ref: ${lot.supplier_lot_no}`;
        tdSup.appendChild(sub);
      }

      const tdQty = document.createElement("td");
      tdQty.className = "text-end mono fw-bold";
      tdQty.textContent = formatQtyWithUnit(lot.quantity, lot.unit);

      const tdSt = document.createElement("td");
      tdSt.appendChild(makeStatusBadgeElement(lot.status, true));

      tr.append(tdId, tdItem, tdSup, tdQty, tdSt);
      rootBody.appendChild(tr);
    }
  }

  document.getElementById("upstreamLotsCount").textContent = String(upstream.length);
  const upBody = document.getElementById("upstreamLotsBody");
  upBody.innerHTML = "";
  if (upstream.length === 0) {
    upBody.appendChild(emptyRow(6, "No upstream lots linked to this target."));
  } else {
    for (const lot of upstream) {
      const tr = document.createElement("tr");
      const tdId = document.createElement("td");
      tdId.className = "lot-id-cell";
      tdId.textContent = lot.lot_id || "-";
      if (rootSet.has(lot.lot_id)) {
        const tag = document.createElement("span");
        tag.className = "root-tag ms-2";
        tag.textContent = "root";
        tdId.appendChild(tag);
      }

      const tdItem = document.createElement("td");
      tdItem.textContent = lot.item_id || "-";

      const tdNo = document.createElement("td");
      tdNo.className = "mono";
      tdNo.textContent = lot.lot_number || "-";

      const tdQty = document.createElement("td");
      tdQty.className = "text-end mono fw-bold";
      tdQty.textContent = formatQtyWithUnit(lot.quantity, lot.unit);

      const tdRec = document.createElement("td");
      tdRec.className = "mono small text-muted-custom";
      tdRec.textContent = formatDateTimeIST(lot.received_at);

      const tdSt = document.createElement("td");
      tdSt.appendChild(makeStatusBadgeElement(lot.status, true));

      tr.append(tdId, tdItem, tdNo, tdQty, tdRec, tdSt);
      upBody.appendChild(tr);
    }
  }
}

function renderPoTable(data) {
  const pos = Array.isArray(data.production_orders) ? data.production_orders : [];
  document.getElementById("poTraceCount").textContent = String(pos.length);
  const tbody = document.getElementById("poTraceBody");
  tbody.innerHTML = "";

  if (pos.length === 0) {
    tbody.appendChild(emptyRow(6, "No production orders in this backward trace."));
    return;
  }

  for (const po of pos) {
    const tr = document.createElement("tr");
    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell";
    tdId.textContent = po.po_id || "-";

    const tdItem = document.createElement("td");
    tdItem.textContent = po.item_id || "-";

    const tdPlan = document.createElement("td");
    tdPlan.className = "text-end mono fw-bold";
    tdPlan.textContent = formatNum(po.qty_planned);

    const tdGood = document.createElement("td");
    tdGood.className = "text-end mono";
    tdGood.textContent = formatNum(po.qty_good);

    const tdStart = document.createElement("td");
    tdStart.className = "mono small text-muted-custom";
    tdStart.textContent = formatDateTimeIST(po.started_at);

    const tdSt = document.createElement("td");
    tdSt.appendChild(makeStatusBadgeElement(po.status, false));

    tr.append(tdId, tdItem, tdPlan, tdGood, tdStart, tdSt);
    tbody.appendChild(tr);
  }
}

function renderLinksTable() {
  const allLinks = Array.isArray(currentPayload?.genealogy_links) ? currentPayload.genealogy_links : [];
  const query = (document.getElementById("linksFilterInput").value || "").trim().toLowerCase();
  const typeFilter = document.getElementById("linksTypeFilter").value;

  const shown = allLinks.filter((lk) => {
    const lt = String(lk.link_type || "").toLowerCase();
    if (typeFilter !== "all" && lt !== typeFilter) return false;
    if (!query) return true;
    return [lk.parent_lot_id, lk.child_lot_id, lk.po_id, lk.serial_no, lk.reason, lt]
      .filter(Boolean)
      .join(" ")
      .toLowerCase()
      .includes(query);
  });

  document.getElementById("linksTraceCount").textContent =
    shown.length === allLinks.length ? String(allLinks.length) : `${shown.length} / ${allLinks.length}`;

  const tbody = document.getElementById("linksTraceBody");
  tbody.innerHTML = "";

  if (allLinks.length === 0) {
    tbody.appendChild(emptyRow(9, "No genealogy links found upstream of this target."));
    return;
  }
  if (shown.length === 0) {
    tbody.appendChild(emptyRow(9, "No links match the current filter."));
    return;
  }

  for (const lk of shown) {
    const tr = document.createElement("tr");

    const tdType = document.createElement("td");
    const lt = String(lk.link_type || "").toLowerCase();
    const allowed = new Set(["consume", "split", "merge", "pack", "ship", "correction"]);
    const pill = document.createElement("span");
    pill.className = `link-pill ${allowed.has(lt) ? `link-${lt}` : "text-bg-secondary"}`;
    pill.textContent = lt || "-";
    tdType.appendChild(pill);

    const tdPar = document.createElement("td");
    tdPar.className = lk.parent_lot_id ? "mono fw-bold" : "small text-muted-custom";
    tdPar.textContent = lk.parent_lot_id || "—";

    const tdChild = document.createElement("td");
    tdChild.className = lk.child_lot_id ? "mono" : "small text-muted-custom";
    tdChild.textContent = lk.child_lot_id || "—";

    const tdPo = document.createElement("td");
    tdPo.className = lk.po_id ? "mono" : "small text-muted-custom";
    tdPo.textContent = lk.po_id || "—";

    const tdOp = document.createElement("td");
    tdOp.className = "text-center mono";
    tdOp.textContent = lk.operation_seq != null ? String(lk.operation_seq) : "—";

    const tdSer = document.createElement("td");
    tdSer.className = lk.serial_no ? "mono" : "small text-muted-custom";
    tdSer.textContent = lk.serial_no || "—";

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    const u = lk.parent_lot_id ? unitForLot(lk.parent_lot_id) : "";
    tdQty.textContent = formatQtyWithUnit(lk.qty, u);

    const tdReason = document.createElement("td");
    tdReason.className = "small";
    tdReason.textContent = lk.reason || "—";

    const tdTime = document.createElement("td");
    tdTime.className = "mono small text-muted-custom";
    tdTime.textContent = formatDateTimeIST(lk.created_at);

    tr.append(tdType, tdPar, tdChild, tdPo, tdOp, tdSer, tdQty, tdReason, tdTime);
    tbody.appendChild(tr);
  }
}

/* ---------- Execute Backward Trace ---------- */

async function runBackwardTrace(rawTargetId) {
  clearStatus();
  const targetId = String(rawTargetId || "").trim();
  const resultsEl = document.getElementById("traceResultsSection");
  if (!targetId) {
    showStatus("Enter or pick a Lot ID or Serial Number to run Backward Trace.", "danger");
    document.getElementById("targetIdInput").focus();
    return;
  }

  const btn = document.getElementById("runBackwardBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest(`/trace/backward/${encodeURIComponent(targetId)}`);
    if (!res.ok) {
      resultsEl.classList.add("d-none");
      currentPayload = null;
      showStatus(`${res.status ? `Error (${res.status}): ` : ""}${extractApiError(res.data, res.status)}`, "danger");
      return;
    }

    currentPayload = res.data;
    document.getElementById("statRootLots").textContent = String((res.data.root_raw_lots || []).length);
    document.getElementById("statUpstreamLots").textContent = String((res.data.upstream_lots || []).length);
    document.getElementById("statPos").textContent = String((res.data.production_orders || []).length);
    document.getElementById("statLinks").textContent = String((res.data.genealogy_links || []).length);

    document.getElementById("linksFilterInput").value = "";
    document.getElementById("linksTypeFilter").value = "all";

    renderTargetSummary(res.data);
    renderFlowStrip(res.data);
    renderRootAndUpstreamTables(res.data);
    renderPoTable(res.data);
    renderLinksTable();
    document.getElementById("rawJsonPre").textContent = JSON.stringify(res.data, null, 2);

    resultsEl.classList.remove("d-none");
    showStatus(
      `Backward trace complete for ${res.data.target_id} (${res.data.target_type}): ` +
      `${(res.data.root_raw_lots || []).length} root lot(s), ${(res.data.genealogy_links || []).length} link(s).`,
      "success"
    );
    showSuccessToast("Trace Complete", `${res.data.target_id} · ${(res.data.genealogy_links || []).length} links`);
  } finally {
    btn.disabled = false;
  }
}

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", async () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  document.getElementById("themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  document.getElementById("quickSerialSelect").addEventListener("change", (ev) => {
    if (!ev.target.value) return;
    document.getElementById("targetIdInput").value = ev.target.value;
    document.getElementById("quickLotSelect").value = "";
  });

  document.getElementById("quickLotSelect").addEventListener("change", (ev) => {
    if (!ev.target.value) return;
    document.getElementById("targetIdInput").value = ev.target.value;
    document.getElementById("quickSerialSelect").value = "";
  });

  document.getElementById("backwardForm").addEventListener("submit", (ev) => {
    ev.preventDefault();
    runBackwardTrace(document.getElementById("targetIdInput").value);
  });

  document.getElementById("clearTraceBtn").addEventListener("click", () => {
    clearStatus();
    document.getElementById("targetIdInput").value = "";
    document.getElementById("quickSerialSelect").value = "";
    document.getElementById("quickLotSelect").value = "";
    document.getElementById("traceResultsSection").classList.add("d-none");
    currentPayload = null;
  });

  document.getElementById("linksFilterInput").addEventListener("input", debounce(renderLinksTable, 300));
  document.getElementById("linksTypeFilter").addEventListener("change", renderLinksTable);

  document.getElementById("copyJsonBtn").addEventListener("click", async () => {
    if (!currentPayload) return;
    try {
      await navigator.clipboard.writeText(JSON.stringify(currentPayload, null, 2));
      showSuccessToast("Copied JSON", currentPayload.target_id || "");
    } catch {
      showStatus("Could not access clipboard — expand JSON and copy manually.", "warning");
    }
  });

  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  await loadPickers();

  const urlTarget = new URLSearchParams(window.location.search).get("target");
  if (urlTarget) {
    document.getElementById("targetIdInput").value = urlTarget;
    runBackwardTrace(urlTarget);
  }
});
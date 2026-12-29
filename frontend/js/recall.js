/* MFG-CP-03: Recall Scope Evidence UI (MOD-05 · W8D1)
   Connects to:
     GET /api/v1/recall-scope/{lot_id}
     GET /api/v1/lots (quick lot picker + unit lookup) */

const THEME_KEY = "mfg_cp03_theme";

let cachedLots = [];
let currentRecall = null;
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
  if (!lotId) return "";
  const fromImpacted = (currentRecall?.impacted_lots || []).find((l) => l.lot_id === lotId);
  if (fromImpacted?.unit) return fromImpacted.unit;
  const fromCache = cachedLots.find((l) => l.lot_id === lotId);
  return fromCache?.unit || "";
}

function classifyLotRisk(lot) {
  const st = String(lot.status || "").toLowerCase();
  const qty = Number(lot.quantity) || 0;
  if (st === "hold") return "hold";
  if (st === "consumed" || st === "depleted" || qty <= 0) return "closed";
  return "at_risk";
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

/* ---------- Picker Loading ---------- */

async function loadLotPicker() {
  const res = await apiRequest("/lots");
  if (!res.ok) return;
  cachedLots = Array.isArray(res.data?.lots) ? res.data.lots : [];

  const sel = document.getElementById("recallLotSelect");
  const dl = document.getElementById("recallLotSuggestions");
  sel.innerHTML = '<option value="">— Lots —</option>';
  dl.innerHTML = "";

  for (const lot of cachedLots) {
    const opt = document.createElement("option");
    opt.value = lot.lot_id;
    opt.textContent = `${lot.lot_id} (${formatQtyWithUnit(lot.quantity, lot.unit)}) [${lot.status}]`;
    sel.appendChild(opt);

    const dOpt = document.createElement("option");
    dOpt.value = lot.lot_id;
    dOpt.label = `Lot · ${lot.item_id} [${lot.status}]`;
    dl.appendChild(dOpt);
  }
}

/* ---------- Render Sections ---------- */

function renderExposureBanner(data) {
  const banner = document.getElementById("exposureBanner");
  const lots = Array.isArray(data.impacted_lots) ? data.impacted_lots : [];
  const ships = Array.isArray(data.impacted_shipments) ? data.impacted_shipments : [];
  const customers = Array.isArray(data.impacted_customers) ? data.impacted_customers : [];
  const atRiskLots = lots.filter((l) => classifyLotRisk(l) === "at_risk");

  if (ships.length > 0 || atRiskLots.length > 0) {
    banner.className = "exposure-banner is-exposed mb-4";
    const parts = [];
    if (ships.length > 0) {
      parts.push(
        `External exposure detected: ${ships.length} shipment(s) reached ${customers.length} customer(s) (${customers.join(", ")}).`
      );
    }
    if (atRiskLots.length > 0) {
      parts.push(
        `${atRiskLots.length} on-site lot(s) remain unheld (${atRiskLots.map((l) => l.lot_id).join(", ")}) — place on QA hold immediately.`
      );
    }
    banner.innerHTML = "";
    const strong = document.createElement("strong");
    strong.textContent = "Action Required — ";
    banner.append(strong, document.createTextNode(parts.join(" ")));
  } else {
    banner.className = "exposure-banner is-safe mb-4";
    banner.innerHTML = "";
    const strong = document.createElement("strong");
    strong.textContent = "Contained — ";
    banner.append(
      strong,
      document.createTextNode(
        "No external customer shipments or unheld on-site stock remain for this recall branch."
      )
    );
  }
}

function renderSourceCard(data) {
  const card = document.getElementById("recallSourceCard");
  card.innerHTML = "";
  const src = data.source_lot || {};

  const row = document.createElement("div");
  row.className = "d-flex flex-column flex-lg-row justify-content-between align-items-lg-center gap-3";

  const left = document.createElement("div");
  const ey = document.createElement("div");
  ey.className = "d-flex flex-wrap align-items-center gap-2 mb-2";
  const pill = document.createElement("span");
  pill.className = "risk-badge risk-action";
  pill.textContent = "Suspect Source Lot";
  const lbl = document.createElement("span");
  lbl.className = "page-title-eyebrow";
  lbl.textContent = `Report generated: ${new Date().toLocaleString("en-IN", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" })} IST`;
  ey.append(pill, lbl);

  const title = document.createElement("h2");
  title.className = "h3 fw-bold mono mb-1 text-break";
  title.textContent = src.lot_id || "-";

  const meta = document.createElement("div");
  meta.className = "text-secondary-custom small";
  meta.textContent =
    `Item: ${src.item_id || "-"} · Lot No: ${src.lot_number || "-"} · ` +
    `Supplier: ${src.supplier_id || "-"} · Qty: ${formatQtyWithUnit(src.quantity, src.unit)} · ` +
    `Received: ${formatDateTimeIST(src.received_at)}`;

  left.append(ey, title, meta);

  const right = document.createElement("div");
  right.className = "d-flex flex-wrap align-items-center gap-2 flex-shrink-0 no-print";
  right.appendChild(makeStatusBadgeElement(src.status, true));
  if (src.lot_id) {
    const fwdBtn = document.createElement("a");
    fwdBtn.className = "btn btn-mes-ghost btn-sm";
    fwdBtn.href = `trace.html?mode=forward&lot=${encodeURIComponent(src.lot_id)}`;
    fwdBtn.textContent = "Open Forward Trace →";
    right.appendChild(fwdBtn);
  }

  row.append(left, right);
  card.appendChild(row);
}

function renderKpis(data) {
  const lots = Array.isArray(data.impacted_lots) ? data.impacted_lots : [];
  const pos = Array.isArray(data.impacted_production_orders) ? data.impacted_production_orders : [];
  const serials = Array.isArray(data.impacted_serials) ? data.impacted_serials : [];
  const ships = Array.isArray(data.impacted_shipments) ? data.impacted_shipments : [];
  const customers = Array.isArray(data.impacted_customers) ? data.impacted_customers : [];

  const atRiskCount = lots.filter((l) => classifyLotRisk(l) === "at_risk").length;
  const holdCount = lots.filter((l) => classifyLotRisk(l) === "hold").length;

  const activeUnits = Array.from(
    new Set(
      lots
        .filter((l) => classifyLotRisk(l) !== "closed")
        .map((l) => (l.unit || "").trim())
        .filter(Boolean)
    )
  );
  const remLabel =
    activeUnits.length === 1
      ? `${formatNum(data.remaining_stock_qty)} ${activeUnits[0]}`
      : formatNum(data.remaining_stock_qty);
  const remSub =
    activeUnits.length > 1
      ? `Mixed units (${activeUnits.join(", ")}) — excludes closed`
      : "Excludes consumed / depleted";

  document.getElementById("rcStatLots").textContent = String(lots.length);
  document.getElementById("rcStatLotsSub").textContent = `${atRiskCount} at risk · ${holdCount} on hold`;
  document.getElementById("rcStatRemaining").textContent = remLabel;
  document.getElementById("rcStatRemainingSub").textContent = remSub;
  document.getElementById("rcStatOrders").textContent = `${pos.length} / ${serials.length}`;
  document.getElementById("rcStatSerialsSub").textContent = `${pos.length} PO${pos.length === 1 ? "" : "s"} · ${serials.length} serial${serials.length === 1 ? "" : "s"}`;
  document.getElementById("rcStatShips").textContent = String(ships.length);
  document.getElementById("rcStatCustomersSub").textContent = `${customers.length} customer${customers.length === 1 ? "" : "s"} affected`;
}

function renderCustomers(data) {
  const customers = Array.isArray(data.impacted_customers) ? data.impacted_customers : [];
  document.getElementById("customersCount").textContent = String(customers.length);
  const wrap = document.getElementById("customersList");
  wrap.innerHTML = "";

  if (customers.length === 0) {
    const ok = document.createElement("span");
    ok.className = "small text-muted-custom";
    ok.textContent = "No external customers received stock from this lot branch.";
    wrap.appendChild(ok);
    return;
  }

  for (const cust of customers) {
    const pill = document.createElement("span");
    pill.className = "customer-pill";
    pill.textContent = cust;
    wrap.appendChild(pill);
  }
}

function renderImpactedLots() {
  const allImpacted = Array.isArray(currentRecall?.impacted_lots) ? currentRecall.impacted_lots : [];
  const filter = document.getElementById("rcLotsFilterSelect").value;
  const shown = allImpacted.filter((lot) => filter === "all" || classifyLotRisk(lot) === filter);

  document.getElementById("rcLotsCount").textContent =
    shown.length === allImpacted.length ? String(allImpacted.length) : `${shown.length} / ${allImpacted.length}`;

  const tbody = document.getElementById("rcLotsBody");
  tbody.innerHTML = "";
  if (allImpacted.length === 0) {
    tbody.appendChild(emptyRow(6, "No impacted lots returned."));
    return;
  }
  if (shown.length === 0) {
    tbody.appendChild(emptyRow(6, "No impacted lots match the selected filter."));
    return;
  }

  for (const lot of shown) {
    const tr = document.createElement("tr");
    const risk = classifyLotRisk(lot);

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

    const tdRisk = document.createElement("td");
    const badge = document.createElement("span");
    if (risk === "at_risk") {
      badge.className = "risk-badge risk-action";
      badge.textContent = "At Risk · Hold";
    } else if (risk === "hold") {
      badge.className = "risk-badge risk-contained";
      badge.textContent = "Quarantined";
    } else {
      badge.className = "risk-badge risk-closed";
      badge.textContent = "Closed / Zero";
    }
    tdRisk.appendChild(badge);

    tr.append(tdId, tdItem, tdSup, tdQty, tdSt, tdRisk);
    tbody.appendChild(tr);
  }
}

function renderOrdersAndSerials(data) {
  const pos = Array.isArray(data.impacted_production_orders) ? data.impacted_production_orders : [];
  document.getElementById("rcPosCount").textContent = String(pos.length);
  const poBody = document.getElementById("rcPosBody");
  poBody.innerHTML = "";
  if (pos.length === 0) {
    poBody.appendChild(emptyRow(5, "No production orders impacted."));
  } else {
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

      const tdStart = document.createElement("td");
      tdStart.className = "mono small text-muted-custom";
      tdStart.textContent = formatDateTimeIST(po.started_at);

      const tdSt = document.createElement("td");
      tdSt.appendChild(makeStatusBadgeElement(po.status, false));

      tr.append(tdId, tdItem, tdPlan, tdStart, tdSt);
      poBody.appendChild(tr);
    }
  }

  const serials = Array.isArray(data.impacted_serials) ? data.impacted_serials : [];
  document.getElementById("rcSerialsCount").textContent = String(serials.length);
  const serBody = document.getElementById("rcSerialsBody");
  serBody.innerHTML = "";
  if (serials.length === 0) {
    serBody.appendChild(emptyRow(5, "No finished serials impacted."));
  } else {
    for (const s of serials) {
      const tr = document.createElement("tr");
      const tdSer = document.createElement("td");
      tdSer.className = "lot-id-cell text-break";
      tdSer.textContent = s.serial_no || "-";

      const tdItem = document.createElement("td");
      tdItem.textContent = s.item_id || "-";

      const tdPo = document.createElement("td");
      tdPo.className = "mono";
      tdPo.textContent = s.po_id || "—";

      const tdLot = document.createElement("td");
      tdLot.className = s.lot_id ? "mono" : "small text-muted-custom";
      tdLot.textContent = s.lot_id || "—";

      const tdSt = document.createElement("td");
      tdSt.appendChild(makeStatusBadgeElement(s.status, false));

      tr.append(tdSer, tdItem, tdPo, tdLot, tdSt);
      serBody.appendChild(tr);
    }
  }
}

function renderShipments(data) {
  const ships = Array.isArray(data.impacted_shipments) ? data.impacted_shipments : [];
  document.getElementById("rcShipsCount").textContent = String(ships.length);
  const tbody = document.getElementById("rcShipsBody");
  tbody.innerHTML = "";

  if (ships.length === 0) {
    tbody.appendChild(emptyRow(4, "No customer shipments impacted (contained before dispatch)."));
    return;
  }

  for (const sh of ships) {
    const tr = document.createElement("tr");
    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell";
    tdId.textContent = sh.ship_id || "-";

    const tdCust = document.createElement("td");
    const cPill = document.createElement("span");
    cPill.className = "customer-pill";
    cPill.textContent = sh.customer_id || "-";
    tdCust.appendChild(cPill);

    const tdDate = document.createElement("td");
    tdDate.className = "mono small text-muted-custom";
    tdDate.textContent = formatDateTimeIST(sh.ship_date);

    // recall.py returns impacted_lines (not lines)
    const tdLines = document.createElement("td");
    const lines = Array.isArray(sh.impacted_lines) ? sh.impacted_lines : [];
    if (lines.length === 0) {
      tdLines.textContent = "—";
    } else {
      const wrap = document.createElement("div");
      wrap.className = "d-flex flex-wrap gap-1";
      for (const ln of lines) {
        const badge = document.createElement("span");
        if (ln.serial_no) {
          badge.className = "line-kind-serial";
          badge.textContent = `Serial: ${ln.serial_no} (1 unit)`;
        } else {
          badge.className = "line-kind-lot";
          badge.textContent = `Lot: ${ln.lot_id || "?"} (${formatQtyWithUnit(ln.qty, unitForLot(ln.lot_id))})`;
        }
        wrap.appendChild(badge);
      }
      tdLines.appendChild(wrap);
    }

    tr.append(tdId, tdCust, tdDate, tdLines);
    tbody.appendChild(tr);
  }
}

/* ---------- Exports (JSON & Audit TXT) ---------- */

function buildAuditTextReport(data) {
  const src = data.source_lot || {};
  const lots = data.impacted_lots || [];
  const pos = data.impacted_production_orders || [];
  const serials = data.impacted_serials || [];
  const ships = data.impacted_shipments || [];
  const customers = data.impacted_customers || [];
  const atRisk = lots.filter((l) => classifyLotRisk(l) === "at_risk");

  const lines = [
    "MFG-CP-03 — RECALL SCOPE EVIDENCE REPORT",
    "========================================",
    `Generated (IST): ${new Date().toLocaleString("en-IN")}`,
    `Source Lot ID:   ${src.lot_id || "-"}`,
    `Item / Lot No:   ${src.item_id || "-"} / ${src.lot_number || "-"}`,
    `Supplier / Ref:  ${src.supplier_id || "-"} / ${src.supplier_lot_no || "-"}`,
    `Current Status:  ${src.status || "-"}`,
    `Remaining Stock: ${formatNum(data.remaining_stock_qty)} (excludes consumed/depleted)`,
    "",
    `SUMMARY`,
    `- Impacted Lots:              ${lots.length} (${atRisk.length} at risk / unheld)`,
    `- Impacted Production Orders: ${pos.length}`,
    `- Impacted Finished Serials:  ${serials.length}`,
    `- Impacted Shipments:         ${ships.length}`,
    `- Affected Customers:         ${customers.length ? customers.join(", ") : "None"}`,
    "",
    "IMPACTED LOTS",
  ];
  lots.forEach((l) => {
    lines.push(`  - ${l.lot_id} | ${l.item_id} | ${formatQtyWithUnit(l.quantity, l.unit)} | status=${l.status} | flag=${classifyLotRisk(l)}`);
  });
  lines.push("", "IMPACTED PRODUCTION ORDERS");
  if (pos.length === 0) lines.push("  (none)");
  pos.forEach((p) => {
    lines.push(`  - ${p.po_id} | item=${p.item_id} | planned=${formatNum(p.qty_planned)} | status=${p.status}`);
  });
  lines.push("", "IMPACTED SERIALS");
  if (serials.length === 0) lines.push("  (none)");
  serials.forEach((s) => {
    lines.push(`  - ${s.serial_no} | po=${s.po_id} | lot=${s.lot_id || "none"} | status=${s.status}`);
  });
  lines.push("", "IMPACTED SHIPMENTS (R-06)");
  if (ships.length === 0) lines.push("  (none)");
  ships.forEach((sh) => {
    lines.push(`  - ${sh.ship_id} | customer=${sh.customer_id} | date=${formatDateTimeIST(sh.ship_date)}`);
    (sh.impacted_lines || []).forEach((ln) => {
      const desc = ln.serial_no ? `serial=${ln.serial_no}` : `lot=${ln.lot_id}`;
      lines.push(`      * ${desc} | qty=${formatNum(ln.qty)}`);
    });
  });
  return lines.join("\n") + "\n";
}

function triggerDownload(filename, textContent, mimeType) {
  const blob = new Blob([textContent], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/* ---------- Execute Recall Scope Query ---------- */

async function runRecallScope(rawLotId) {
  clearStatus();
  const lotId = String(rawLotId || "").trim();
  const resultsEl = document.getElementById("recallResultsSection");

  if (!lotId) {
    showStatus("Enter or pick a suspect Lot ID to calculate recall scope.", "danger");
    document.getElementById("recallLotInput").focus();
    return;
  }

  const btn = document.getElementById("runRecallBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest(`/recall-scope/${encodeURIComponent(lotId)}`);
    if (!res.ok) {
      resultsEl.classList.add("d-none");
      currentRecall = null;
      showStatus(`${res.status ? `Error (${res.status}): ` : ""}${extractApiError(res.data, res.status)}`, "danger");
      return;
    }

    currentRecall = res.data;
    document.getElementById("rcLotsFilterSelect").value = "all";

    renderExposureBanner(res.data);
    renderSourceCard(res.data);
    renderKpis(res.data);
    renderCustomers(res.data);
    renderImpactedLots();
    renderOrdersAndSerials(res.data);
    renderShipments(res.data);
    document.getElementById("rcRawJsonPre").textContent = JSON.stringify(res.data, null, 2);

    resultsEl.classList.remove("d-none");
    const shipsCount = (res.data.impacted_shipments || []).length;
    const custCount = (res.data.impacted_customers || []).length;
    showStatus(
      `Recall scope ready for ${lotId}: ${(res.data.impacted_lots || []).length} lot(s), ` +
      `${shipsCount} shipment(s), ${custCount} customer(s).`,
      shipsCount > 0 ? "warning" : "success"
    );
    showSuccessToast("Recall Scope Ready", `${lotId} · ${custCount} customer(s)`);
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

  document.getElementById("recallLotSelect").addEventListener("change", (ev) => {
    if (ev.target.value) document.getElementById("recallLotInput").value = ev.target.value;
  });

  document.getElementById("recallForm").addEventListener("submit", (ev) => {
    ev.preventDefault();
    runRecallScope(document.getElementById("recallLotInput").value);
  });

  document.getElementById("clearRecallBtn").addEventListener("click", () => {
    clearStatus();
    document.getElementById("recallLotInput").value = "";
    document.getElementById("recallLotSelect").value = "";
    document.getElementById("recallResultsSection").classList.add("d-none");
    currentRecall = null;
  });

  document.getElementById("rcLotsFilterSelect").addEventListener("change", renderImpactedLots);

  document.getElementById("copyRecallJsonBtn").addEventListener("click", async () => {
    if (!currentRecall) return;
    try {
      await navigator.clipboard.writeText(JSON.stringify(currentRecall, null, 2));
      showSuccessToast("Copied JSON", currentRecall.source_lot?.lot_id || "");
    } catch {
      showStatus("Could not access clipboard — expand JSON and copy manually.", "warning");
    }
  });

  document.getElementById("downloadJsonBtn").addEventListener("click", () => {
    if (!currentRecall) return;
    const id = (currentRecall.source_lot?.lot_id || "recall").replace(/[^A-Za-z0-9_-]/g, "_");
    triggerDownload(`recall_scope_${id}.json`, JSON.stringify(currentRecall, null, 2), "application/json");
    showSuccessToast("JSON Downloaded", `recall_scope_${id}.json`);
  });

  document.getElementById("downloadTxtBtn").addEventListener("click", () => {
    if (!currentRecall) return;
    const id = (currentRecall.source_lot?.lot_id || "recall").replace(/[^A-Za-z0-9_-]/g, "_");
    triggerDownload(`recall_report_${id}.txt`, buildAuditTextReport(currentRecall), "text/plain;charset=utf-8");
    showSuccessToast("Audit TXT Downloaded", `recall_report_${id}.txt`);
  });

  document.getElementById("printReportBtn").addEventListener("click", () => {
    window.print();
  });

  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  await loadLotPicker();

  const params = new URLSearchParams(window.location.search);
  const presetLot = params.get("lot") || params.get("target");
  if (presetLot) {
    document.getElementById("recallLotInput").value = presetLot;
    runRecallScope(presetLot);
  }
});
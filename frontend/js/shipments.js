/* MFG-CP-03: Customer Shipments UI (S3-T24)
   Connects to:
     GET  /api/v1/shipments
     GET  /api/v1/shipments/{ship_id} (View Lines modal)
     POST /api/v1/shipments (mixed serial_no and lot_id lines, R-02/R-01 checks)
     GET  /api/v1/serials
     GET  /api/v1/lots */

const MIN_QTY = 1;
const MAX_QTY = 999999999;
const THEME_KEY = "mfg_cp03_theme";

let allShipments = [];
let allSerials = [];
let allLots = [];
let sessionShipLinks = [];
let shipLineCounter = 0;
let suppressResetClear = false;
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

/* ---------- Alerts & Checkmark Toast ---------- */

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

/* ---------- Numeric & Date Helpers ---------- */

function parseWholePositiveInt(raw) {
  const trimmed = String(raw ?? "").trim();
  if (!/^\d+$/.test(trimmed)) return null;
  const num = Number(trimmed);
  if (!Number.isSafeInteger(num) || num < MIN_QTY || num > MAX_QTY) return null;
  return num;
}

function attachWholeNumberGuards(input, onAfterChange, onInvalidPaste) {
  const allowedKeys = new Set([
    "Backspace", "Delete", "Tab", "Escape", "Enter",
    "ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown",
    "Home", "End",
  ]);

  input.addEventListener("keydown", (event) => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    if (allowedKeys.has(event.key)) return;
    if (/^[0-9]$/.test(event.key)) return;
    event.preventDefault();
  });

  input.addEventListener("paste", (event) => {
    const pasted = (event.clipboardData || window.clipboardData).getData("text");
    if (parseWholePositiveInt(pasted) === null) {
      event.preventDefault();
      if (typeof onInvalidPaste === "function") {
        onInvalidPaste("Only whole numbers starting from 1 are allowed.");
      }
    }
  });

  input.addEventListener("input", () => {
    const val = input.value.trim();
    if (val === "") {
      input.setCustomValidity("");
    } else if (parseWholePositiveInt(val) === null) {
      input.setCustomValidity("Enter a whole number between 1 and 999,999,999.");
    } else {
      input.setCustomValidity("");
    }
    if (typeof onAfterChange === "function") onAfterChange();
  });
}

function formatNum(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return String(value ?? "-");
  return Number.isInteger(n) ? String(n) : n.toFixed(3);
}

function parseUtcIso(iso) {
  if (!iso) return null;
  const raw = String(iso).trim();
  const normalized = /[zZ]|[+\-]\d\d:\d\d$/.test(raw) ? raw : `${raw}Z`;
  const dt = new Date(normalized);
  return Number.isNaN(dt.getTime()) ? null : dt;
}

function formatDateTimeIST(iso) {
  const dt = parseUtcIso(iso);
  if (!dt) return iso ? String(iso) : "—";
  return dt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function isSameIstDay(dateObj, refObj) {
  const fmt = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  });
  return fmt.format(dateObj) === fmt.format(refObj);
}

function findLot(lotId) {
  return allLots.find((l) => l.lot_id === lotId) || null;
}

function findSerial(serialNo) {
  return allSerials.find((s) => s.serial_no === serialNo) || null;
}

/* ---------- Line Builder (Serial or Lot) ---------- */

function fillTargetOptions(selectEl, kind) {
  selectEl.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = kind === "serial" ? "— Select finished serial —" : "— Select raw/split lot —";
  selectEl.appendChild(placeholder);

  if (kind === "serial") {
    const ready = [];
    const heldLinked = [];
    const blocked = [];

    for (const s of allSerials) {
      const st = String(s.status || "").toLowerCase();
      const linkedLot = s.lot_id ? findLot(s.lot_id) : null;
      if (st === "shipped" || st === "recalled" || st === "scrapped") blocked.push(s);
      else if (linkedLot && String(linkedLot.status).toLowerCase() === "hold") heldLinked.push(s);
      else ready.push(s);
    }

    const fmt = (s) => `${s.serial_no} — ${s.item_id}${s.lot_id ? ` · lot ${s.lot_id}` : ""} [${s.status}]`;

    if (ready.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "Ready to Ship (in_stock / produced)";
      ready.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.serial_no;
        opt.textContent = fmt(s);
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
    if (heldLinked.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "Linked Lot on Hold (Blocked by R-02 — selectable to test 409)";
      heldLinked.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.serial_no;
        opt.textContent = fmt(s);
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
    if (blocked.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "Unavailable (shipped / recalled / scrapped)";
      blocked.forEach((s) => {
        const opt = document.createElement("option");
        opt.value = s.serial_no;
        opt.textContent = fmt(s);
        opt.disabled = true;
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
  } else {
    const usable = [];
    const held = [];
    const closed = [];

    for (const lot of allLots) {
      const st = String(lot.status || "").toLowerCase();
      const qty = Number(lot.quantity) || 0;
      if ((st === "available" || st === "released") && qty > 0) usable.push(lot);
      else if (st === "hold") held.push(lot);
      else closed.push(lot);
    }

    const fmt = (l) => {
      const st = String(l.status || "").toLowerCase();
      const stTxt = st === "released" ? "available · released" : st;
      return `${l.lot_id} — ${l.item_id} · ${formatNum(l.quantity)} ${l.unit || ""} [${stTxt}]`;
    };

    if (usable.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "Usable Lots (Available / Released)";
      usable.forEach((l) => {
        const opt = document.createElement("option");
        opt.value = l.lot_id;
        opt.textContent = fmt(l);
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
    if (held.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "On Hold (Blocked by R-02 — selectable to test 409)";
      held.forEach((l) => {
        const opt = document.createElement("option");
        opt.value = l.lot_id;
        opt.textContent = fmt(l);
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
    if (closed.length > 0) {
      const og = document.createElement("optgroup");
      og.label = "Unavailable (Consumed / Depleted)";
      closed.forEach((l) => {
        const opt = document.createElement("option");
        opt.value = l.lot_id;
        opt.textContent = fmt(l);
        opt.disabled = true;
        og.appendChild(opt);
      });
      selectEl.appendChild(og);
    }
  }
}

function updateShipLineLabels() {
  const cards = document.querySelectorAll("#shipLinesContainer .ship-line-card");
  cards.forEach((card, idx) => {
    card.querySelector(".ship-line-title").textContent = `Line ${idx + 1}`;
    card.querySelector(".remove-ship-line-btn").disabled = cards.length <= 1;
  });
}

function updateShipSummary() {
  const box = document.getElementById("shipSummaryBox");
  const cards = document.querySelectorAll("#shipLinesContainer .ship-line-card");
  const seenSerials = new Set();
  const lotSums = new Map();
  const warnings = [];
  const parts = [];

  cards.forEach((card, idx) => {
    const kind = card.querySelector(".ship-kind-select").value;
    const targetVal = card.querySelector(".ship-target-select").value;
    const qtyRaw = card.querySelector(".ship-qty-input").value;

    if (!targetVal) return;

    if (kind === "serial") {
      const ser = findSerial(targetVal);
      if (seenSerials.has(targetVal)) {
        warnings.push(`Line ${idx + 1}: Duplicate serial '${targetVal}' (API returns 409).`);
      }
      seenSerials.add(targetVal);
      if (ser && ser.lot_id) {
        const linkedLot = findLot(ser.lot_id);
        if (linkedLot && String(linkedLot.status).toLowerCase() === "hold") {
          warnings.push(`Line ${idx + 1}: Serial '${targetVal}' belongs to held lot '${ser.lot_id}' (API returns 409 / R-02).`);
        }
      }
      parts.push(`Serial ${targetVal} (1 unit)`);
    } else {
      const lot = findLot(targetVal);
      const qty = parseWholePositiveInt(qtyRaw);
      if (lot && String(lot.status).toLowerCase() === "hold") {
        warnings.push(`Line ${idx + 1}: Lot '${targetVal}' is ON HOLD (API returns 409 / R-02).`);
      }
      if (qty !== null) {
        lotSums.set(targetVal, (lotSums.get(targetVal) || 0) + qty);
        parts.push(`${qty}${lot?.unit ? ` ${lot.unit}` : ""} from ${targetVal}`);
      }
    }
  });

  lotSums.forEach((sum, lotId) => {
    const lot = findLot(lotId);
    if (lot && sum > Number(lot.quantity)) {
      warnings.push(`Total requested for '${lotId}' (${sum}) exceeds available stock (${formatNum(lot.quantity)}) — R-01.`);
    }
  });

  if (warnings.length > 0) {
    box.className = "ship-summary-box has-warning mb-3";
    box.textContent = warnings.join(" ");
  } else if (parts.length > 0) {
    box.className = "ship-summary-box mb-3";
    box.textContent = `Ready to dispatch: ${parts.join(" + ")}`;
  } else {
    box.className = "ship-summary-box mb-3";
    box.textContent = "Add a finished serial or raw lot line to dispatch.";
  }
}

function addShipLine(defaultKind = "serial") {
  shipLineCounter += 1;
  const suffix = shipLineCounter;
  const container = document.getElementById("shipLinesContainer");

  const card = document.createElement("div");
  card.className = "ship-line-card";

  const head = document.createElement("div");
  head.className = "d-flex justify-content-between align-items-center mb-2";
  const title = document.createElement("span");
  title.className = "ship-line-title mono small fw-bold";
  const rmBtn = document.createElement("button");
  rmBtn.type = "button";
  rmBtn.className = "remove-ship-line-btn btn btn-mes-ghost btn-sm py-0 px-2";
  rmBtn.textContent = "Remove";
  rmBtn.addEventListener("click", () => {
    if (container.querySelectorAll(".ship-line-card").length <= 1) return;
    card.remove();
    updateShipLineLabels();
    updateShipSummary();
  });
  head.append(title, rmBtn);

  const row = document.createElement("div");
  row.className = "row g-2 align-items-end";

  // Type selector
  const colKind = document.createElement("div");
  colKind.className = "col-12 col-md-3";
  const kindLbl = document.createElement("label");
  kindLbl.className = "form-label";
  kindLbl.htmlFor = `shipKind_${suffix}`;
  kindLbl.textContent = "Line Type *";
  const kindSel = document.createElement("select");
  kindSel.className = "form-select ship-kind-select";
  kindSel.id = `shipKind_${suffix}`;
  kindSel.innerHTML = '<option value="serial">Finished Serial</option><option value="lot">Raw / Split Lot</option>';
  kindSel.value = defaultKind;
  colKind.append(kindLbl, kindSel);

  // Target selector
  const colTarget = document.createElement("div");
  colTarget.className = "col-12 col-md-6";
  const targetLbl = document.createElement("label");
  targetLbl.className = "form-label";
  targetLbl.htmlFor = `shipTarget_${suffix}`;
  targetLbl.textContent = defaultKind === "serial" ? "Serial Number *" : "Source Lot *";
  const targetSel = document.createElement("select");
  targetSel.className = "form-select ship-target-select";
  targetSel.id = `shipTarget_${suffix}`;
  targetSel.required = true;
  fillTargetOptions(targetSel, defaultKind);
  colTarget.append(targetLbl, targetSel);

  // Quantity input
  const colQty = document.createElement("div");
  colQty.className = "col-12 col-md-3";
  const qtyLbl = document.createElement("label");
  qtyLbl.className = "form-label";
  qtyLbl.htmlFor = `shipQty_${suffix}`;
  qtyLbl.textContent = defaultKind === "serial" ? "Qty (fixed)" : "Qty *";
  const qtyInp = document.createElement("input");
  qtyInp.type = "number";
  qtyInp.className = "form-control mono ship-qty-input";
  qtyInp.id = `shipQty_${suffix}`;
  qtyInp.min = String(MIN_QTY);
  qtyInp.max = String(MAX_QTY);
  qtyInp.step = "1";
  qtyInp.inputMode = "numeric";
  if (defaultKind === "serial") {
    qtyInp.value = "1";
    qtyInp.disabled = true;
    qtyInp.required = false;
  } else {
    qtyInp.placeholder = "e.g. 10";
    qtyInp.required = true;
  }
  attachWholeNumberGuards(qtyInp, () => {
    clearStatus();
    updateShipSummary();
  }, (msg) => showStatus(msg, "danger"));
  colQty.append(qtyLbl, qtyInp);

  kindSel.addEventListener("change", () => {
    const kind = kindSel.value;
    targetLbl.textContent = kind === "serial" ? "Serial Number *" : "Source Lot *";
    fillTargetOptions(targetSel, kind);
    if (kind === "serial") {
      qtyLbl.textContent = "Qty (fixed)";
      qtyInp.value = "1";
      qtyInp.disabled = true;
      qtyInp.required = false;
      qtyInp.setCustomValidity("");
    } else {
      qtyLbl.textContent = "Qty *";
      qtyInp.value = "";
      qtyInp.disabled = false;
      qtyInp.required = true;
      qtyInp.placeholder = "e.g. 10";
    }
    clearStatus();
    updateShipSummary();
  });

  targetSel.addEventListener("change", () => {
    clearStatus();
    updateShipSummary();
  });

  row.append(colKind, colTarget, colQty);
  card.append(head, row);
  container.appendChild(card);

  updateShipLineLabels();
  updateShipSummary();
}

function resetShipLines() {
  const container = document.getElementById("shipLinesContainer");
  container.innerHTML = "";
  shipLineCounter = 0;
  const preferSerial = allSerials.some((s) => s.status === "in_stock" || s.status === "produced");
  addShipLine(preferSerial ? "serial" : "lot");
}

/* ---------- KPI Summary, Filter & Sort ---------- */

function updateSummaryCards() {
  const customers = new Set();
  const now = new Date();
  let todayCount = 0;

  for (const sh of allShipments) {
    if (sh.customer_id) customers.add(String(sh.customer_id).toLowerCase());
    const dt = parseUtcIso(sh.ship_date);
    if (dt && isSameIstDay(dt, now)) todayCount += 1;
  }

  document.getElementById("statShipTotal").textContent = String(allShipments.length);
  document.getElementById("statShipCustomers").textContent = String(customers.size);
  document.getElementById("statShipToday").textContent = String(todayCount);
  document.getElementById("statShipLinks").textContent = String(sessionShipLinks.length);
}

function getFilteredSortedShipments() {
  const query = (document.getElementById("shipSearchInput").value || "").trim().toLowerCase();
  const sortMode = document.getElementById("shipSortOrder").value;

  const filtered = allShipments.filter((sh) => {
    if (!query) return true;
    return [sh.ship_id, sh.customer_id].filter(Boolean).join(" ").toLowerCase().includes(query);
  });

  const ts = (sh) => {
    const dt = parseUtcIso(sh.ship_date);
    return dt ? dt.getTime() : 0;
  };

  filtered.sort((a, b) => {
    switch (sortMode) {
      case "oldest":
        return ts(a) - ts(b) || String(a.ship_id).localeCompare(String(b.ship_id));
      case "ship_asc":
        return String(a.ship_id).localeCompare(String(b.ship_id));
      case "ship_desc":
        return String(b.ship_id).localeCompare(String(a.ship_id));
      case "customer_asc":
        return String(a.customer_id).localeCompare(String(b.customer_id)) || ts(b) - ts(a);
      case "newest":
      default:
        return ts(b) - ts(a) || String(b.ship_id).localeCompare(String(a.ship_id));
    }
  });

  return filtered;
}

/* ---------- Table & Lines Modal Rendering ---------- */

function renderMessageRow(text, isError = false) {
  const tbody = document.getElementById("shipTableBody");
  tbody.innerHTML = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 5;
  td.className = isError ? "text-center text-danger py-5" : "text-center text-muted-custom py-5";
  td.textContent = text;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderShipmentsTable(highlightShipId = "") {
  const tbody = document.getElementById("shipTableBody");
  const countBadge = document.getElementById("shipCount");

  updateSummaryCards();
  const shown = getFilteredSortedShipments();

  countBadge.textContent =
    shown.length === allShipments.length ? String(allShipments.length) : `${shown.length} / ${allShipments.length}`;

  tbody.innerHTML = "";

  if (allShipments.length === 0) {
    renderMessageRow("No shipments recorded yet. Use Dispatch New Shipment above to create one.");
    return;
  }
  if (shown.length === 0) {
    renderMessageRow("No shipments match your search query.");
    return;
  }

  for (const sh of shown) {
    const tr = document.createElement("tr");
    tr.dataset.shipId = sh.ship_id || "";
    if (highlightShipId && sh.ship_id === highlightShipId) {
      tr.classList.add("row-flash");
    }

    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell text-break";
    tdId.textContent = sh.ship_id || "-";

    const tdCust = document.createElement("td");
    tdCust.textContent = sh.customer_id || "-";

    const tdDate = document.createElement("td");
    tdDate.className = "mono small text-muted-custom";
    tdDate.textContent = formatDateTimeIST(sh.ship_date);

    const tdStatus = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = "status-badge status-shipped";
    badge.textContent = "shipped";
    tdStatus.appendChild(badge);

    const tdActions = document.createElement("td");
    tdActions.className = "actions-col";
    const viewBtn = document.createElement("button");
    viewBtn.type = "button";
    viewBtn.className = "btn-act btn-act-view";
    viewBtn.textContent = "View Lines";
    viewBtn.setAttribute("aria-label", `View shipment lines for ${sh.ship_id}`);
    viewBtn.addEventListener("click", () => openViewLinesModal(sh));
    tdActions.appendChild(viewBtn);

    tr.append(tdId, tdCust, tdDate, tdStatus, tdActions);
    tbody.appendChild(tr);
  }
}

function renderRecentShipLinks() {
  const section = document.getElementById("recentShipLinksSection");
  const tbody = document.getElementById("recentShipLinksBody");
  const badge = document.getElementById("recentShipLinksCount");

  updateSummaryCards();
  if (sessionShipLinks.length === 0) {
    section.classList.add("d-none");
    return;
  }

  section.classList.remove("d-none");
  badge.textContent = String(sessionShipLinks.length);
  tbody.innerHTML = "";

  for (const link of sessionShipLinks) {
    const tr = document.createElement("tr");

    const tdSer = document.createElement("td");
    tdSer.className = link.serial_no ? "lot-id-cell" : "small text-muted-custom";
    tdSer.textContent = link.serial_no || "—";

    const tdLot = document.createElement("td");
    tdLot.className = link.parent_lot_id ? "mono" : "small text-muted-custom";
    tdLot.textContent = link.parent_lot_id || "—";

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    tdQty.textContent = formatNum(link.qty);

    const tdReason = document.createElement("td");
    tdReason.className = "small";
    tdReason.textContent = link.reason || "-";

    const tdId = document.createElement("td");
    tdId.className = "mono small text-muted-custom";
    tdId.textContent = link.link_id || "-";

    tr.append(tdSer, tdLot, tdQty, tdReason, tdId);
    tbody.appendChild(tr);
  }
}

async function openViewLinesModal(shipment) {
  const metaEl = document.getElementById("shipLinesMeta");
  const alertEl = document.getElementById("shipLinesModalAlert");
  const tbody = document.getElementById("shipLinesModalBody");

  document.getElementById("shipLinesModalLabel").textContent = `Shipment Lines · ${shipment.ship_id}`;
  metaEl.textContent = `Customer: ${shipment.customer_id} · Dispatched: ${formatDateTimeIST(shipment.ship_date)}`;
  alertEl.className = "alert alert-danger d-none py-2 small";
  alertEl.textContent = "";
  tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted-custom py-4">Loading lines...</td></tr>';

  bootstrap.Modal.getOrCreateInstance(document.getElementById("shipLinesModal")).show();

  const res = await apiRequest(`/shipments/${encodeURIComponent(shipment.ship_id)}`);
  if (!res.ok) {
    alertEl.className = "alert alert-danger py-2 small";
    alertEl.textContent = extractApiError(res.data, res.status);
    tbody.innerHTML = "";
    return;
  }

  const lines = Array.isArray(res.data?.lines) ? res.data.lines : [];
  tbody.innerHTML = "";
  if (lines.length === 0) {
    tbody.innerHTML = '<tr><td colspan="5" class="text-center text-muted-custom py-4">No lines recorded for this shipment.</td></tr>';
    return;
  }

  for (const ln of lines) {
    const tr = document.createElement("tr");

    const tdLine = document.createElement("td");
    tdLine.className = "mono";
    tdLine.textContent = String(ln.line_id ?? "-");

    const tdType = document.createElement("td");
    const kindBadge = document.createElement("span");
    const isSerial = Boolean(ln.serial_no);
    kindBadge.className = isSerial ? "line-kind-serial" : "line-kind-lot";
    kindBadge.textContent = isSerial ? "serial" : "lot";
    tdType.appendChild(kindBadge);

    const tdSer = document.createElement("td");
    tdSer.className = ln.serial_no ? "lot-id-cell" : "small text-muted-custom";
    tdSer.textContent = ln.serial_no || "—";

    const tdLot = document.createElement("td");
    tdLot.className = ln.lot_id ? "mono" : "small text-muted-custom";
    tdLot.textContent = ln.lot_id || "—";

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    const lotObj = ln.lot_id ? findLot(ln.lot_id) : null;
    tdQty.textContent = ln.serial_no ? "1 unit" : `${formatNum(ln.qty)}${lotObj?.unit ? ` ${lotObj.unit}` : ""}`;

    tr.append(tdLine, tdType, tdSer, tdLot, tdQty);
    tbody.appendChild(tr);
  }
}

/* ---------- Data Loading & Submit ---------- */

async function loadAllData(highlightShipId = "", rebuildLines = false) {
  const refreshBtn = document.getElementById("refreshShipBtn");
  refreshBtn.disabled = true;

  const [shipRes, serRes, lotRes] = await Promise.all([
    apiRequest("/shipments"),
    apiRequest("/serials"),
    apiRequest("/lots"),
  ]);
  refreshBtn.disabled = false;

  if (serRes.ok) allSerials = Array.isArray(serRes.data?.serials) ? serRes.data.serials : [];
  if (lotRes.ok) allLots = Array.isArray(lotRes.data?.lots) ? lotRes.data.lots : [];

  if (rebuildLines) {
    resetShipLines();
  } else {
    document.querySelectorAll("#shipLinesContainer .ship-line-card").forEach((card) => {
      const kind = card.querySelector(".ship-kind-select").value;
      const sel = card.querySelector(".ship-target-select");
      const prev = sel.value;
      fillTargetOptions(sel, kind);
      if (prev && Array.from(sel.options).some((o) => o.value === prev && !o.disabled)) {
        sel.value = prev;
      }
    });
    updateShipSummary();
  }

  if (!shipRes.ok) {
    const msg = extractApiError(shipRes.data, shipRes.status);
    renderMessageRow(msg, true);
    showStatus(msg, "danger");
    return;
  }

  allShipments = Array.isArray(shipRes.data?.shipments) ? shipRes.data.shipments : [];
  renderShipmentsTable(highlightShipId);
}

async function handleCreateShipment(event) {
  event.preventDefault();
  clearStatus();

  if (!document.getElementById("confirmShipCheck").checked) {
    showStatus("Tick the confirmation checkbox before dispatching.", "danger");
    return;
  }

  const form = event.currentTarget;
  const customerId = document.getElementById("customerId").value.trim();
  const shipId = document.getElementById("shipId").value.trim();

  if (!customerId || customerId.length < 2) {
    showStatus("Please enter a valid Customer ID (at least 2 characters).", "danger");
    document.getElementById("customerId").focus();
    return;
  }

  const cards = document.querySelectorAll("#shipLinesContainer .ship-line-card");
  if (cards.length === 0) {
    showStatus("Add at least one dispatch line.", "danger");
    return;
  }

  const lines = [];
  for (let i = 0; i < cards.length; i += 1) {
    const kind = cards[i].querySelector(".ship-kind-select").value;
    const targetSel = cards[i].querySelector(".ship-target-select");
    const qtyInp = cards[i].querySelector(".ship-qty-input");
    const target = targetSel.value.trim();

    if (!target) {
      showStatus(`Line ${i + 1}: Please select a ${kind === "serial" ? "serial number" : "lot"}.`, "danger");
      targetSel.focus();
      return;
    }

    if (kind === "serial") {
      lines.push({ serial_no: target });
    } else {
      const qty = parseWholePositiveInt(qtyInp.value);
      if (qty === null) {
        qtyInp.setCustomValidity("Enter a whole number starting from 1.");
        form.reportValidity();
        showStatus(`Line ${i + 1}: Quantity must be a whole number starting from 1.`, "danger");
        return;
      }
      qtyInp.setCustomValidity("");
      lines.push({ lot_id: target, qty });
    }
  }

  const payload = { customer_id: customerId, lines };
  if (shipId) payload.ship_id = shipId;

  const btn = document.getElementById("createShipBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest("/shipments", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      showStatus(`${res.status ? `Error (${res.status}): ` : ""}${extractApiError(res.data, res.status)}`, "danger");
      btn.disabled = !document.getElementById("confirmShipCheck").checked;
      return;
    }

    const createdId = res.data?.shipment?.ship_id || shipId || "";
    const links = Array.isArray(res.data?.genealogy_links) ? res.data.genealogy_links : [];
    sessionShipLinks = [...links, ...sessionShipLinks].slice(0, 20);
    renderRecentShipLinks();

    suppressResetClear = true;
    form.reset();
    suppressResetClear = false;
    document.getElementById("confirmShipCheck").checked = false;
    btn.disabled = true;

    showStatus(`Shipment dispatched: ${createdId} to ${customerId} (${lines.length} line(s), ${links.length} genealogy link(s)).`, "success");
    showSuccessToast("Shipment Dispatched", `${createdId} -> ${customerId}`);
    await loadAllData(createdId, true);
  } catch (err) {
    showStatus(`Shipment request failed: ${err.message || err}`, "danger");
    btn.disabled = !document.getElementById("confirmShipCheck").checked;
  }
}

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  document.getElementById("themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  document.getElementById("addShipLineBtn").addEventListener("click", () => addShipLine("lot"));

  document.getElementById("confirmShipCheck").addEventListener("change", (ev) => {
    document.getElementById("createShipBtn").disabled = !ev.target.checked;
  });

  const form = document.getElementById("createShipForm");
  form.addEventListener("submit", handleCreateShipment);
  form.addEventListener("reset", () => {
    document.getElementById("confirmShipCheck").checked = false;
    document.getElementById("createShipBtn").disabled = true;
    setTimeout(() => resetShipLines(), 0);
    if (!suppressResetClear) clearStatus();
  });

  document.getElementById("refreshShipBtn").addEventListener("click", () => {
    clearStatus();
    loadAllData("", false);
  });

  document.getElementById("shipSearchInput").addEventListener("input", () => renderShipmentsTable());
  document.getElementById("shipSortOrder").addEventListener("change", () => renderShipmentsTable());
  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  loadAllData("", true);
});
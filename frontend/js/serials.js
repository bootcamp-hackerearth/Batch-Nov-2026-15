/* MFG-CP-03: Finished Serials Registration UI (S3-T21)
   Connects to:
     GET  /api/v1/serials
     POST /api/v1/serials (R-08 format/mod-10, R-02 hold check, PO item match, pack link)
     GET  /api/v1/production-orders
     GET  /api/v1/lots */

const THEME_KEY = "mfg_cp03_theme";
const SERIAL_REGEX = /^([A-Z0-9]+)-(\d{8})-(\d{6})-(\d)$/;

let allSerials = [];
let allOrders = [];
let allLots = [];
let sessionPackLinks = [];
let pendingSuggestedDigit = null;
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

/* ---------- Alerts, Check-Digit Suggestion & Toast ---------- */

function hideSuggestedDigit() {
  pendingSuggestedDigit = null;
  document.getElementById("suggestedDigitWrap").classList.add("d-none");
}

function showSuggestedDigit(digit) {
  pendingSuggestedDigit = digit;
  const btn = document.getElementById("applySuggestedDigitBtn");
  btn.textContent = `Use Expected Check Digit (${digit}) in Serial No`;
  document.getElementById("suggestedDigitWrap").classList.remove("d-none");
}

function showStatus(message, type = "info") {
  const alertEl = document.getElementById("statusAlert");
  alertEl.className = `alert alert-${type}`;
  alertEl.textContent = message;
}

function clearStatus() {
  const alertEl = document.getElementById("statusAlert");
  alertEl.className = "alert d-none";
  alertEl.textContent = "";
  hideSuggestedDigit();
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

/* ---------- Formatting & Serial Builder Helpers ---------- */

function formatNum(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return String(value ?? "-");
  return Number.isInteger(n) ? String(n) : n.toFixed(3);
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

function todayYYYYMMDD() {
  const d = new Date();
  const y = String(d.getFullYear());
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${y}${m}${day}`;
}

function calculateCheckDigitR08(prefixText) {
  let total = 0;
  for (const ch of String(prefixText || "")) {
    if (ch >= "0" && ch <= "9") total += Number(ch);
  }
  return String(total % 10);
}

function isValidCalendarYYYYMMDD(dateStr) {
  if (!/^\d{8}$/.test(dateStr)) return false;
  const y = Number(dateStr.slice(0, 4));
  const m = Number(dateStr.slice(4, 6));
  const day = Number(dateStr.slice(6, 8));
  const dt = new Date(Date.UTC(y, m - 1, day));
  return dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === day;
}

function sanitizeProductCode(raw) {
  return String(raw || "").replace(/[^A-Za-z0-9]/g, "").toUpperCase().slice(0, 30);
}

function suggestNextSequence(productCode, dateStr) {
  const prefix = `${productCode}-${dateStr}-`;
  let maxSeq = 0;
  for (const s of allSerials) {
    const sno = String(s.serial_no || "").toUpperCase();
    if (!sno.startsWith(prefix)) continue;
    const parts = sno.split("-");
    if (parts.length === 4 && /^\d{6}$/.test(parts[2])) {
      const n = Number(parts[2]);
      if (n > maxSeq) maxSeq = n;
    }
  }
  return String(maxSeq + 1).padStart(6, "0");
}

function fillSerialFromBuilder() {
  clearStatus();
  const prodEl = document.getElementById("builderProduct");
  const dateEl = document.getElementById("builderDate");
  const seqEl = document.getElementById("builderSeq");
  const checkEl = document.getElementById("builderCheck");

  const product = sanitizeProductCode(prodEl.value);
  const dateStr = dateEl.value.trim() || todayYYYYMMDD();
  let seqRaw = seqEl.value.trim().replace(/\D/g, "");
  const checkRaw = checkEl.value.trim();

  if (!product) {
    showStatus("Enter a Product Code (letters/numbers only) before filling Serial No.", "danger");
    prodEl.focus();
    return;
  }
  if (!isValidCalendarYYYYMMDD(dateStr)) {
    showStatus(`Invalid calendar date '${dateStr}'. Use YYYYMMDD (e.g. ${todayYYYYMMDD()}).`, "danger");
    dateEl.focus();
    return;
  }
  if (!seqRaw) {
    seqRaw = suggestNextSequence(product, dateStr);
  }
  const seqPadded = seqRaw.padStart(6, "0").slice(-6);
  const basePrefix = `${product}-${dateStr}-${seqPadded}`;
  const checkDigit = calculateCheckDigitR08(basePrefix);

  prodEl.value = product;
  dateEl.value = dateStr;
  seqEl.value = seqPadded;
  checkEl.value = checkDigit;

  document.getElementById("serialNo").value = `${product}-${dateStr}-${seqPadded}-${checkDigit}`;
  document.getElementById("serialNo").focus();
}

function validateSerialFormatClient(serialNo) {
  const m = SERIAL_REGEX.exec(serialNo);
  if (!m) {
    return "Serial must match PRODUCT-YYYYMMDD-NNNNNN-C (uppercase letters/digits only before first hyphen, 8-digit date, 6-digit sequence, 1 check digit).";
  }
  if (!isValidCalendarYYYYMMDD(m[2])) {
    return `Invalid calendar date '${m[2]}' inside serial number.`;
  }
  return "";
}

/* ---------- Dropdown Population ---------- */

function populatePoSelect() {
  const sel = document.getElementById("serialPoId");
  const prev = sel.value;
  sel.innerHTML = "";

  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = allOrders.length > 0 ? "— Select Production Order —" : "No production orders found";
  sel.appendChild(placeholder);

  for (const po of allOrders) {
    const opt = document.createElement("option");
    opt.value = po.po_id;
    opt.textContent = `${po.po_id} — Item: ${po.item_id} [${po.status}]`;
    opt.dataset.itemId = po.item_id || "";
    sel.appendChild(opt);
  }

  if (prev && allOrders.some((o) => o.po_id === prev)) {
    sel.value = prev;
  }
}

function populateLotSelect() {
  const sel = document.getElementById("serialLotId");
  const prev = sel.value;
  sel.innerHTML = "";

  const noneOpt = document.createElement("option");
  noneOpt.value = "";
  noneOpt.textContent = "— None (PO-level serial only) —";
  sel.appendChild(noneOpt);

  const usable = [];
  const held = [];
  const other = [];

  for (const lot of allLots) {
    const s = String(lot.status || "").toLowerCase();
    if (s === "available" || s === "released") usable.push(lot);
    else if (s === "hold") held.push(lot);
    else other.push(lot);
  }

  const label = (lot) =>
    `${lot.lot_id} — ${lot.item_id} · ${formatNum(lot.quantity)} ${lot.unit || ""} [${lot.status}]`;

  if (usable.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "Usable Lots (Available / Released)";
    usable.forEach((lot) => {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = label(lot);
      og.appendChild(opt);
    });
    sel.appendChild(og);
  }

  if (held.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "On Hold (Blocked by R-02 — selectable to test error)";
    held.forEach((lot) => {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = label(lot);
      og.appendChild(opt);
    });
    sel.appendChild(og);
  }

  if (other.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "Consumed / Depleted Lots";
    other.forEach((lot) => {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = label(lot);
      og.appendChild(opt);
    });
    sel.appendChild(og);
  }

  if (prev && allLots.some((l) => l.lot_id === prev)) {
    sel.value = prev;
  }
}

function handlePoChange() {
  clearStatus();
  const sel = document.getElementById("serialPoId");
  const itemInput = document.getElementById("serialItemId");
  const hint = document.getElementById("serialItemHint");
  const prodEl = document.getElementById("builderProduct");
  const seqEl = document.getElementById("builderSeq");
  const dateEl = document.getElementById("builderDate");

  const chosen = allOrders.find((o) => o.po_id === sel.value);
  if (!chosen) {
    hint.textContent = "Must match the selected PO's item_id.";
    return;
  }

  itemInput.value = chosen.item_id || "";
  hint.textContent = `Auto-filled from ${chosen.po_id} (${chosen.item_id}).`;

  const code = sanitizeProductCode(chosen.item_id);
  if (code) {
    prodEl.value = code;
    const dStr = dateEl.value.trim() || todayYYYYMMDD();
    dateEl.value = dStr;
    if (isValidCalendarYYYYMMDD(dStr)) {
      seqEl.value = suggestNextSequence(code, dStr);
    }
  }
}

/* ---------- KPI Summary, Filter & Sort ---------- */

function updateSummaryCards(serials) {
  let inStock = 0;
  let produced = 0;
  let shipped = 0;
  let recalled = 0;
  let scrapped = 0;

  for (const s of serials) {
    const st = String(s.status || "").toLowerCase();
    if (st === "in_stock") inStock += 1;
    else if (st === "produced") produced += 1;
    else if (st === "shipped") shipped += 1;
    else if (st === "recalled") recalled += 1;
    else if (st === "scrapped") scrapped += 1;
  }

  document.getElementById("statSerTotal").textContent = String(serials.length);
  document.getElementById("statSerInStock").textContent = String(inStock);
  document.getElementById("statSerProduced").textContent = `${produced} produced (awaiting stock)`;
  document.getElementById("statSerShipped").textContent = String(shipped);
  document.getElementById("statSerOther").textContent = String(recalled + scrapped);
  document.getElementById("statSerOtherSub").textContent = `${recalled} recalled · ${scrapped} scrapped`;
}

function getFilteredSortedSerials() {
  const query = (document.getElementById("serialSearchInput").value || "").trim().toLowerCase();
  const statusFilter = document.getElementById("serialStatusFilter").value;
  const sortMode = document.getElementById("serialSortOrder").value;

  const filtered = allSerials.filter((s) => {
    const st = String(s.status || "").toLowerCase();
    if (statusFilter !== "all" && st !== statusFilter) return false;
    if (!query) return true;
    return [s.serial_no, s.item_id, s.po_id, s.lot_id, st]
      .filter(Boolean)
      .join(" ")
      .toLowerCase()
      .includes(query);
  });

  const ts = (s) => {
    const raw = String(s.produced_at || "").trim();
    if (!raw) return 0;
    const norm = /[zZ]|[+\-]\d\d:\d\d$/.test(raw) ? raw : `${raw}Z`;
    const p = Date.parse(norm);
    return Number.isNaN(p) ? 0 : p;
  };
  const rank = { recalled: 1, in_stock: 2, produced: 3, shipped: 4, scrapped: 5 };

  filtered.sort((a, b) => {
    switch (sortMode) {
      case "oldest":
        return ts(a) - ts(b) || String(a.serial_no).localeCompare(String(b.serial_no));
      case "serial_asc":
        return String(a.serial_no).localeCompare(String(b.serial_no));
      case "serial_desc":
        return String(b.serial_no).localeCompare(String(a.serial_no));
      case "po_asc":
        return String(a.po_id).localeCompare(String(b.po_id)) || String(a.serial_no).localeCompare(String(b.serial_no));
      case "status":
        return (rank[String(a.status).toLowerCase()] || 99) - (rank[String(b.status).toLowerCase()] || 99) || ts(b) - ts(a);
      case "newest":
      default:
        return ts(b) - ts(a) || String(b.serial_no).localeCompare(String(a.serial_no));
    }
  });

  return filtered;
}

/* ---------- Table Rendering ---------- */

function renderMessageRow(text, isError = false) {
  const tbody = document.getElementById("serialTableBody");
  tbody.innerHTML = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 6;
  td.className = isError ? "text-center text-danger py-5" : "text-center text-muted-custom py-5";
  td.textContent = text;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderSerialsTable(highlightSerial = "") {
  const tbody = document.getElementById("serialTableBody");
  const countBadge = document.getElementById("serialCount");

  updateSummaryCards(allSerials);
  const shown = getFilteredSortedSerials();

  countBadge.textContent =
    shown.length === allSerials.length ? String(allSerials.length) : `${shown.length} / ${allSerials.length}`;

  tbody.innerHTML = "";

  if (allSerials.length === 0) {
    renderMessageRow("No serials registered yet. Use Register Finished Serial above to add your first unit.");
    return;
  }
  if (shown.length === 0) {
    renderMessageRow("No serials match the current search or status filter.");
    return;
  }

  for (const s of shown) {
    const tr = document.createElement("tr");
    tr.dataset.serialNo = s.serial_no || "";
    if (highlightSerial && s.serial_no === highlightSerial) {
      tr.classList.add("row-flash");
    }

    const tdSerial = document.createElement("td");
    tdSerial.className = "lot-id-cell text-break";
    tdSerial.textContent = s.serial_no || "-";

    const tdItem = document.createElement("td");
    tdItem.textContent = s.item_id || "-";

    const tdPo = document.createElement("td");
    tdPo.className = "mono";
    tdPo.textContent = s.po_id || "-";

    const tdLot = document.createElement("td");
    tdLot.className = s.lot_id ? "mono" : "small text-muted-custom";
    tdLot.textContent = s.lot_id || "—";

    const tdProduced = document.createElement("td");
    tdProduced.className = "mono small text-muted-custom";
    tdProduced.textContent = formatDateTimeIST(s.produced_at);

    const tdStatus = document.createElement("td");
    const st = String(s.status || "in_stock").toLowerCase();
    const allowed = new Set(["produced", "in_stock", "shipped", "recalled", "scrapped"]);
    const badge = document.createElement("span");
    badge.className = `status-badge ${allowed.has(st) ? `status-${st}` : "text-bg-secondary"}`;
    badge.textContent = st.replace("_", " ");
    tdStatus.appendChild(badge);

    tr.append(tdSerial, tdItem, tdPo, tdLot, tdProduced, tdStatus);
    tbody.appendChild(tr);
  }
}

function renderRecentPackLinks() {
  const section = document.getElementById("recentPackSection");
  const tbody = document.getElementById("recentPackBody");
  const badge = document.getElementById("recentPackCount");

  if (sessionPackLinks.length === 0) {
    section.classList.add("d-none");
    return;
  }

  section.classList.remove("d-none");
  badge.textContent = String(sessionPackLinks.length);
  tbody.innerHTML = "";

  for (const link of sessionPackLinks) {
    const tr = document.createElement("tr");

    const tdSer = document.createElement("td");
    tdSer.className = "lot-id-cell";
    tdSer.textContent = link.serial_no || "-";

    const tdPo = document.createElement("td");
    tdPo.className = "mono";
    tdPo.textContent = link.po_id || "-";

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

    tr.append(tdSer, tdPo, tdLot, tdQty, tdReason, tdId);
    tbody.appendChild(tr);
  }
}

/* ---------- Data Loading ---------- */

async function loadAllData(highlightSerial = "") {
  const refreshBtn = document.getElementById("refreshSerialsBtn");
  refreshBtn.disabled = true;

  const [serRes, poRes, lotRes] = await Promise.all([
    apiRequest("/serials"),
    apiRequest("/production-orders"),
    apiRequest("/lots"),
  ]);
  refreshBtn.disabled = false;

  if (poRes.ok) {
    allOrders = Array.isArray(poRes.data?.production_orders) ? poRes.data.production_orders : [];
    populatePoSelect();
  }
  if (lotRes.ok) {
    allLots = Array.isArray(lotRes.data?.lots) ? lotRes.data.lots : [];
    populateLotSelect();
  }

  if (!serRes.ok) {
    const msg = extractApiError(serRes.data, serRes.status);
    renderMessageRow(msg, true);
    showStatus(msg, "danger");
    return;
  }

  allSerials = Array.isArray(serRes.data?.serials) ? serRes.data.serials : [];
  renderSerialsTable(highlightSerial);
}

/* ---------- Register Serial Submit ---------- */

async function handleCreateSerial(event) {
  event.preventDefault();
  clearStatus();

  const form = event.currentTarget;
  const serialInput = document.getElementById("serialNo");
  const serialNo = serialInput.value.trim().toUpperCase();
  const poId = document.getElementById("serialPoId").value.trim();
  const itemId = document.getElementById("serialItemId").value.trim();
  const lotId = document.getElementById("serialLotId").value.trim();
  const status = document.getElementById("serialStatus").value;

  serialInput.value = serialNo;

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const fmtError = validateSerialFormatClient(serialNo);
  if (fmtError) {
    showStatus(`[R-08] ${fmtError}`, "danger");
    serialInput.focus();
    return;
  }

  const payload = { serial_no: serialNo, item_id: itemId, po_id: poId, status };
  if (lotId) payload.lot_id = lotId;

  const btn = document.getElementById("createSerialBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest("/serials", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const msg = extractApiError(res.data, res.status);
      showStatus(`${res.status ? `Error (${res.status}): ` : ""}${msg}`, "danger");

      const expMatch = /expected\s+'(\d)'/i.exec(msg);
      if (expMatch) {
        showSuggestedDigit(expMatch[1]);
      }
      return;
    }

    const createdSerial = res.data?.serial?.serial_no || serialNo;
    if (res.data?.genealogy_link) {
      sessionPackLinks = [res.data.genealogy_link, ...sessionPackLinks].slice(0, 20);
      renderRecentPackLinks();
    }

    suppressResetClear = true;
    form.reset();
    suppressResetClear = false;
    document.getElementById("serialStatus").value = "in_stock";
    document.getElementById("builderDate").value = todayYYYYMMDD();
    document.getElementById("builderCheck").value = "0";
    document.getElementById("serialItemHint").textContent = "Must match the selected PO's item_id.";

    showStatus(`Serial registered: ${createdSerial} (pack genealogy link created for PO ${poId}).`, "success");
    showSuccessToast("Serial Registered", createdSerial);
    await loadAllData(createdSerial);
  } finally {
    btn.disabled = false;
  }
}

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");
  document.getElementById("builderDate").value = todayYYYYMMDD();

  document.getElementById("themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  document.getElementById("serialPoId").addEventListener("change", handlePoChange);
  document.getElementById("buildSerialBtn").addEventListener("click", fillSerialFromBuilder);

  document.getElementById("applySuggestedDigitBtn").addEventListener("click", () => {
    if (pendingSuggestedDigit === null) return;
    const serialInput = document.getElementById("serialNo");
    const cur = serialInput.value.trim().toUpperCase();
    if (SERIAL_REGEX.test(cur)) {
      serialInput.value = cur.slice(0, -1) + pendingSuggestedDigit;
    }
    document.getElementById("builderCheck").value = pendingSuggestedDigit;
    hideSuggestedDigit();
    showStatus(`Updated check digit to '${pendingSuggestedDigit}'. Click Register Serial to submit.`, "info");
    document.getElementById("createSerialBtn").focus();
  });

  const form = document.getElementById("createSerialForm");
  form.addEventListener("submit", handleCreateSerial);
  form.addEventListener("reset", () => {
    document.getElementById("builderDate").value = todayYYYYMMDD();
    document.getElementById("builderCheck").value = "0";
    document.getElementById("serialItemHint").textContent = "Must match the selected PO's item_id.";
    if (!suppressResetClear) clearStatus();
  });

  document.getElementById("refreshSerialsBtn").addEventListener("click", () => {
    clearStatus();
    loadAllData();
  });

  document.getElementById("serialSearchInput").addEventListener("input", () => renderSerialsTable());
  document.getElementById("serialStatusFilter").addEventListener("change", () => renderSerialsTable());
  document.getElementById("serialSortOrder").addEventListener("change", () => renderSerialsTable());

  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  loadAllData();
});
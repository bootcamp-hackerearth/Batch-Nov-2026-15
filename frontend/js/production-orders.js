/* MFG-CP-03: Production Orders & Consume Action (S3-T18)
   Connects to:
     GET  /api/v1/production-orders
     POST /api/v1/production-orders
     POST /api/v1/production-orders/{po_id}/consume
     GET  /api/v1/lots (live lot selector inside Consume modal) */

const MIN_QTY = 1;
const MAX_QTY = 999999999;
const THEME_KEY = "mfg_cp03_theme";

let allOrders = [];
let consumedByPo = {};
let availableLots = [];
let sessionLinks = [];
let consumeLineCounter = 0;
let suppressResetClear = false;
let toastHideTimer = null;

const consumeState = {
  poId: "",
  itemId: "",
  status: "",
};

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
  const alertEl = document.getElementById("statusAlert");
  alertEl.className = `alert alert-${type}`;
  alertEl.textContent = message;
}

function clearStatus() {
  const alertEl = document.getElementById("statusAlert");
  alertEl.className = "alert d-none";
  alertEl.textContent = "";
}

function showModalError(message) {
  const el = document.getElementById("consumeModalAlert");
  el.className = "alert alert-danger py-2 small";
  el.textContent = message;
}

function clearModalError() {
  const el = document.getElementById("consumeModalAlert");
  el.className = "alert alert-danger d-none py-2 small";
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

/* ---------- Numeric & Formatting Helpers ---------- */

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

function formatDateTime(iso) {
  if (!iso) return "—";
  const raw = String(iso).trim();
  const normalized = /[zZ]|[+\-]\d\d:\d\d$/.test(raw) ? raw : `${raw}Z`;
  const dt = new Date(normalized);
  if (Number.isNaN(dt.getTime())) return String(iso);
  return dt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function summarizeByUnit(links) {
  if (!Array.isArray(links) || links.length === 0) return "None";
  const totals = new Map();
  for (const link of links) {
    const unit = (link.unit || "").trim();
    const qty = Number(link.qty) || 0;
    totals.set(unit, (totals.get(unit) || 0) + qty);
  }
  return Array.from(totals.entries())
    .map(([unit, sum]) => (unit ? `${formatNum(sum)} ${unit}` : formatNum(sum)))
    .join(" + ");
}

function findLotById(lotId) {
  return availableLots.find((l) => l.lot_id === lotId) || null;
}

/* ---------- KPI Summary, Filter & Sort ---------- */

function updateSummaryCards(orders) {
  let planned = 0;
  let inProgress = 0;
  let completed = 0;

  for (const po of orders) {
    const s = String(po.status || "").toLowerCase();
    if (s === "planned") planned += 1;
    else if (s === "in_progress") inProgress += 1;
    else if (s === "completed") completed += 1;
  }

  document.getElementById("statPoTotal").textContent = String(orders.length);
  document.getElementById("statPoPlanned").textContent = String(planned);
  document.getElementById("statPoInProgress").textContent = String(inProgress);
  document.getElementById("statPoCompleted").textContent = String(completed);
}

function getFilteredSortedOrders() {
  const query = (document.getElementById("poSearchInput").value || "").trim().toLowerCase();
  const statusFilter = document.getElementById("poStatusFilter").value;
  const sortMode = document.getElementById("poSortOrder").value;

  const filtered = allOrders.filter((po) => {
    const s = String(po.status || "").toLowerCase();
    if (statusFilter !== "all" && s !== statusFilter) return false;
    if (!query) return true;
    return [po.po_id, po.item_id, s].filter(Boolean).join(" ").toLowerCase().includes(query);
  });

  const statusRank = { in_progress: 1, planned: 2, completed: 3 };
  const ts = (po) => {
    const p = Date.parse(po.started_at || po.finished_at || "");
    return Number.isNaN(p) ? 0 : p;
  };

  filtered.sort((a, b) => {
    switch (sortMode) {
      case "id_asc":
        return String(a.po_id).localeCompare(String(b.po_id));
      case "id_desc":
        return String(b.po_id).localeCompare(String(a.po_id));
      case "qty_desc":
        return (Number(b.qty_planned) || 0) - (Number(a.qty_planned) || 0);
      case "status": {
        const ra = statusRank[String(a.status || "").toLowerCase()] || 99;
        const rb = statusRank[String(b.status || "").toLowerCase()] || 99;
        return ra - rb || String(a.po_id).localeCompare(String(b.po_id));
      }
      case "started_desc":
      default:
        return ts(b) - ts(a) || String(b.po_id).localeCompare(String(a.po_id));
    }
  });

  return filtered;
}

/* ---------- Table Rendering ---------- */

function renderMessageRow(text, isError = false) {
  const tbody = document.getElementById("poTableBody");
  tbody.innerHTML = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 8;
  td.className = isError ? "text-center text-danger py-5" : "text-center text-muted-custom py-5";
  td.textContent = text;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderOrdersTable(highlightPoId = "") {
  const tbody = document.getElementById("poTableBody");
  const countBadge = document.getElementById("poCount");

  updateSummaryCards(allOrders);
  const shown = getFilteredSortedOrders();

  countBadge.textContent =
    shown.length === allOrders.length ? String(allOrders.length) : `${shown.length} / ${allOrders.length}`;

  tbody.innerHTML = "";

  if (allOrders.length === 0) {
    renderMessageRow("No production orders yet. Use Create Production Order above to add one.");
    return;
  }
  if (shown.length === 0) {
    renderMessageRow("No production orders match your search or status filter.");
    return;
  }

  for (const po of shown) {
    const tr = document.createElement("tr");
    tr.dataset.poId = po.po_id || "";
    if (highlightPoId && po.po_id === highlightPoId) {
      tr.classList.add("row-flash");
    }

    const statusClean = String(po.status || "planned").toLowerCase();
    const canConsume = statusClean !== "completed";

    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell text-break";
    tdId.textContent = po.po_id || "-";
    tr.appendChild(tdId);

    const tdItem = document.createElement("td");
    tdItem.textContent = po.item_id || "-";
    tr.appendChild(tdItem);

    const tdPlanned = document.createElement("td");
    tdPlanned.className = "text-end mono fw-bold";
    tdPlanned.textContent = formatNum(po.qty_planned);
    tr.appendChild(tdPlanned);

    const tdGood = document.createElement("td");
    tdGood.className = "text-end mono";
    tdGood.textContent = formatNum(po.qty_good);
    tr.appendChild(tdGood);

    const tdStarted = document.createElement("td");
    tdStarted.className = "mono small text-muted-custom";
    tdStarted.textContent = formatDateTime(po.started_at);
    tr.appendChild(tdStarted);

    const tdStatus = document.createElement("td");
    const badge = document.createElement("span");
    const allowed = new Set(["planned", "in_progress", "completed"]);
    badge.className = `status-badge ${allowed.has(statusClean) ? `status-${statusClean}` : "text-bg-secondary"}`;
    badge.textContent = statusClean.replace("_", " ");
    tdStatus.appendChild(badge);
    tr.appendChild(tdStatus);

    const tdConsumed = document.createElement("td");
    const poLinks = Array.isArray(consumedByPo[po.po_id]) ? consumedByPo[po.po_id] : [];
    if (poLinks.length === 0) {
      const empty = document.createElement("span");
      empty.className = "small text-muted-custom";
      empty.textContent = "None yet";
      tdConsumed.appendChild(empty);
    } else {
      const wrap = document.createElement("div");
      wrap.className = "d-flex flex-wrap gap-1";
      for (const link of poLinks) {
        const chip = document.createElement("span");
        chip.className = "module-state-plan";
        chip.style.textTransform = "none";
        const unitPart = link.unit ? ` ${link.unit}` : "";
        const seqPart = link.operation_seq != null ? ` · Op ${link.operation_seq}` : "";
        chip.textContent = `${link.parent_lot_id || "?"} · ${formatNum(link.qty)}${unitPart}${seqPart}`;
        chip.title = link.reason || `Link ${link.link_id || ""}`;
        wrap.appendChild(chip);
      }
      const totalEl = document.createElement("div");
      totalEl.className = "mono small text-muted-custom mt-1";
      totalEl.textContent = `Total input: ${summarizeByUnit(poLinks)} (${poLinks.length} pull${poLinks.length === 1 ? "" : "s"})`;
      tdConsumed.append(wrap, totalEl);
    }
    tr.appendChild(tdConsumed);

    const tdActions = document.createElement("td");
    tdActions.className = "actions-col";
    const consumeBtn = document.createElement("button");
    consumeBtn.type = "button";
    consumeBtn.className = "btn-act btn-act-consume";
    consumeBtn.textContent = "Consume Lots";
    consumeBtn.setAttribute("aria-label", `Consume lots into production order ${po.po_id}`);
    consumeBtn.disabled = !canConsume;
    if (canConsume) {
      consumeBtn.addEventListener("click", () => openConsumeModal(po));
    } else {
      consumeBtn.title = "Completed orders cannot consume additional lots.";
    }
    tdActions.appendChild(consumeBtn);
    tr.appendChild(tdActions);

    tbody.appendChild(tr);
  }
}

function renderRecentLinks() {
  const section = document.getElementById("recentLinksSection");
  const tbody = document.getElementById("recentLinksBody");
  const badge = document.getElementById("recentLinksCount");

  if (sessionLinks.length === 0) {
    section.classList.add("d-none");
    return;
  }

  section.classList.remove("d-none");
  badge.textContent = String(sessionLinks.length);
  tbody.innerHTML = "";

  for (const link of sessionLinks) {
    const tr = document.createElement("tr");

    const tdPo = document.createElement("td");
    tdPo.className = "lot-id-cell";
    tdPo.textContent = link.po_id || "-";

    const tdLot = document.createElement("td");
    tdLot.className = "mono fw-bold";
    tdLot.textContent = link.parent_lot_id || "-";

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    tdQty.textContent = formatNum(link.qty);

    const tdSeq = document.createElement("td");
    tdSeq.className = "text-center mono";
    tdSeq.textContent = link.operation_seq != null ? String(link.operation_seq) : "—";

    const tdReason = document.createElement("td");
    tdReason.className = "small";
    tdReason.textContent = link.reason || "-";

    const tdLinkId = document.createElement("td");
    tdLinkId.className = "mono small text-muted-custom";
    tdLinkId.textContent = link.link_id || "-";

    tr.append(tdPo, tdLot, tdQty, tdSeq, tdReason, tdLinkId);
    tbody.appendChild(tr);
  }
}

/* ---------- Data Loading ---------- */

async function loadOrders(highlightPoId = "") {
  const refreshBtn = document.getElementById("refreshPoBtn");
  refreshBtn.disabled = true;

  const res = await apiRequest("/production-orders");
  refreshBtn.disabled = false;

  if (!res.ok) {
    const msg = extractApiError(res.data, res.status);
    renderMessageRow(msg, true);
    showStatus(msg, "danger");
    return;
  }

  allOrders = Array.isArray(res.data?.production_orders) ? res.data.production_orders : [];
  consumedByPo = (res.data && typeof res.data.consumed_by_po === "object" && res.data.consumed_by_po) ? res.data.consumed_by_po : {};
  renderOrdersTable(highlightPoId);
}

async function fetchFreshLots() {
  const res = await apiRequest("/lots");
  if (!res.ok) return false;
  availableLots = Array.isArray(res.data?.lots) ? res.data.lots : [];
  return true;
}

/* ---------- Create Production Order ---------- */

async function handleCreatePo(event) {
  event.preventDefault();
  clearStatus();

  const form = event.currentTarget;
  const qtyInput = document.getElementById("poQtyPlanned");
  const qtyPlanned = parseWholePositiveInt(qtyInput.value);

  if (qtyPlanned === null) {
    qtyInput.setCustomValidity("Enter a whole number between 1 and 999,999,999.");
    form.reportValidity();
    showStatus("Planned quantity must be a whole number starting from 1.", "danger");
    return;
  }
  qtyInput.setCustomValidity("");

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const poIdInput = document.getElementById("poId").value.trim();
  const payload = {
    item_id: document.getElementById("poItemId").value.trim(),
    qty_planned: qtyPlanned,
    status: document.getElementById("poStatus").value,
  };
  if (poIdInput) payload.po_id = poIdInput;

  const btn = document.getElementById("createPoBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest("/production-orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showStatus(prefix + extractApiError(res.data, res.status), "danger");
      return;
    }

    const createdId = res.data?.po_id || poIdInput || "";
    suppressResetClear = true;
    form.reset();
    suppressResetClear = false;
    qtyInput.setCustomValidity("");
    document.getElementById("poStatus").value = "planned";

    showStatus(`Production order created: ${createdId} (Item: ${payload.item_id}, Planned: ${qtyPlanned})`, "success");
    showSuccessToast("Order Created", `${createdId} · ${qtyPlanned}`);
    await loadOrders(createdId);
  } finally {
    btn.disabled = false;
  }
}

/* ---------- Consume Lots Modal ---------- */

function buildLotSelectOptions(selectEl) {
  selectEl.innerHTML = "";
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = "— Select lot —";
  selectEl.appendChild(placeholder);

  const usable = [];
  const held = [];
  const closed = [];

  for (const lot of availableLots) {
    const s = String(lot.status || "").toLowerCase();
    const qty = Number(lot.quantity) || 0;
    if ((s === "available" || s === "released") && qty > 0) usable.push(lot);
    else if (s === "hold") held.push(lot);
    else closed.push(lot);
  }

  const fmtLabel = (lot) => {
    const s = String(lot.status || "").toLowerCase();
    const stTag = s === "released" ? "available · released" : s;
    return `${lot.lot_id} — ${lot.item_id} · ${formatNum(lot.quantity)} ${lot.unit || ""} [${stTag}]`;
  };

  if (usable.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "Usable Lots (Available / Released)";
    for (const lot of usable) {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = fmtLabel(lot);
      og.appendChild(opt);
    }
    selectEl.appendChild(og);
  }

  if (held.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "On Hold (Blocked by R-02 — selectable to test error)";
    for (const lot of held) {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = fmtLabel(lot);
      og.appendChild(opt);
    }
    selectEl.appendChild(og);
  }

  if (closed.length > 0) {
    const og = document.createElement("optgroup");
    og.label = "Unavailable (Consumed / Depleted)";
    for (const lot of closed) {
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      opt.textContent = fmtLabel(lot);
      opt.disabled = true;
      og.appendChild(opt);
    }
    selectEl.appendChild(og);
  }
}

function updateConsumeLineLabels() {
  const rows = document.querySelectorAll("#consumeLinesContainer .consume-line-card");
  rows.forEach((row, idx) => {
    row.querySelector(".line-title").textContent = `Line ${idx + 1}`;
    const rmBtn = row.querySelector(".remove-line-btn");
    rmBtn.disabled = rows.length <= 1;
  });
}

function updateConsumeSummary() {
  const box = document.getElementById("consumeSummaryBox");
  const rows = document.querySelectorAll("#consumeLinesContainer .consume-line-card");
  const totalsByLot = new Map();
  const warnings = [];
  const summaryParts = [];

  rows.forEach((row, idx) => {
    const lotId = row.querySelector(".consume-lot-select").value;
    const qtyRaw = row.querySelector(".consume-qty-input").value;
    const seqRaw = row.querySelector(".consume-seq-input").value.trim();
    const qty = parseWholePositiveInt(qtyRaw);
    const lot = lotId ? findLotById(lotId) : null;

    if (lot && lot.status === "hold") {
      warnings.push(`Line ${idx + 1}: Lot '${lotId}' is ON HOLD (API will return 409 / R-02).`);
    }
    if (lotId && qty !== null) {
      totalsByLot.set(lotId, (totalsByLot.get(lotId) || 0) + qty);
      const unitTxt = lot?.unit ? ` ${lot.unit}` : "";
      const seqTxt = seqRaw ? ` (Op #${seqRaw})` : "";
      summaryParts.push(`${qty}${unitTxt} from ${lotId}${seqTxt}`);
    }
  });

  totalsByLot.forEach((reqSum, lotId) => {
    const lot = findLotById(lotId);
    if (lot && reqSum > Number(lot.quantity)) {
      warnings.push(`Total for '${lotId}' (${reqSum}) exceeds available stock (${formatNum(lot.quantity)}).`);
    }
  });

  if (warnings.length > 0) {
    box.className = "consume-summary-box has-warning mb-3";
    box.textContent = warnings.join(" ");
  } else if (summaryParts.length > 0) {
    box.className = "consume-summary-box mb-3";
    box.textContent = `Ready to consume into ${consumeState.poId}: ${summaryParts.join(" + ")}`;
  } else {
    box.className = "consume-summary-box mb-3";
    box.textContent = "Select a lot and enter a whole-number quantity (>= 1).";
  }
}

function addConsumeLine() {
  consumeLineCounter += 1;
  const suffix = consumeLineCounter;
  const container = document.getElementById("consumeLinesContainer");

  const card = document.createElement("div");
  card.className = "consume-line-card";

  const head = document.createElement("div");
  head.className = "d-flex justify-content-between align-items-center mb-2";
  const title = document.createElement("span");
  title.className = "line-title mono small fw-bold";
  const rmBtn = document.createElement("button");
  rmBtn.type = "button";
  rmBtn.className = "remove-line-btn btn btn-mes-ghost btn-sm py-0 px-2";
  rmBtn.textContent = "Remove";
  rmBtn.addEventListener("click", () => {
    if (container.querySelectorAll(".consume-line-card").length <= 1) return;
    card.remove();
    updateConsumeLineLabels();
    updateConsumeSummary();
  });
  head.append(title, rmBtn);

  const row = document.createElement("div");
  row.className = "row g-2 align-items-end";

  // Lot selector
  const colLot = document.createElement("div");
  colLot.className = "col-12 col-md-6";
  const lotLbl = document.createElement("label");
  lotLbl.className = "form-label";
  lotLbl.htmlFor = `consumeLot_${suffix}`;
  lotLbl.textContent = "Source Lot *";
  const lotSel = document.createElement("select");
  lotSel.className = "form-select consume-lot-select";
  lotSel.id = `consumeLot_${suffix}`;
  lotSel.required = true;
  buildLotSelectOptions(lotSel);
  lotSel.addEventListener("change", () => {
    clearModalError();
    updateConsumeSummary();
  });
  colLot.append(lotLbl, lotSel);

  // Quantity input
  const colQty = document.createElement("div");
  colQty.className = "col-6 col-md-3";
  const qtyLbl = document.createElement("label");
  qtyLbl.className = "form-label";
  qtyLbl.htmlFor = `consumeQty_${suffix}`;
  qtyLbl.textContent = "Qty *";
  const qtyInp = document.createElement("input");
  qtyInp.type = "number";
  qtyInp.className = "form-control mono consume-qty-input";
  qtyInp.id = `consumeQty_${suffix}`;
  qtyInp.required = true;
  qtyInp.min = String(MIN_QTY);
  qtyInp.max = String(MAX_QTY);
  qtyInp.step = "1";
  qtyInp.inputMode = "numeric";
  qtyInp.placeholder = "e.g. 10";
  attachWholeNumberGuards(
    qtyInp,
    () => {
      clearModalError();
      updateConsumeSummary();
    },
    (msg) => showModalError(msg)
  );
  colQty.append(qtyLbl, qtyInp);

  // Optional Operation Seq
  const colSeq = document.createElement("div");
  colSeq.className = "col-6 col-md-3";
  const seqLbl = document.createElement("label");
  seqLbl.className = "form-label";
  seqLbl.htmlFor = `consumeSeq_${suffix}`;
  seqLbl.textContent = "Op Seq (opt.)";
  const seqInp = document.createElement("input");
  seqInp.type = "number";
  seqInp.className = "form-control mono consume-seq-input";
  seqInp.id = `consumeSeq_${suffix}`;
  seqInp.min = "1";
  seqInp.max = "999999";
  seqInp.step = "1";
  seqInp.inputMode = "numeric";
  seqInp.placeholder = "e.g. 1";
  attachWholeNumberGuards(
    seqInp,
    () => {
      clearModalError();
      updateConsumeSummary();
    },
    (msg) => showModalError(msg)
  );
  colSeq.append(seqLbl, seqInp);

  row.append(colLot, colQty, colSeq);
  card.append(head, row);
  container.appendChild(card);

  updateConsumeLineLabels();
  updateConsumeSummary();
}

async function openConsumeModal(po) {
  clearStatus();
  clearModalError();

  consumeState.poId = po.po_id;
  consumeState.itemId = po.item_id;
  consumeState.status = po.status;

  document.getElementById("consumePoId").value = po.po_id;
  const prevLinks = Array.isArray(consumedByPo[po.po_id]) ? consumedByPo[po.po_id] : [];
  document.getElementById("consumePoInfo").textContent =
    `Order: ${po.po_id} · Item: ${po.item_id} · Planned output: ${formatNum(po.qty_planned)} · Already consumed: ${summarizeByUnit(prevLinks)} [${po.status}]`;

  const check = document.getElementById("confirmConsumeCheck");
  check.checked = false;
  document.getElementById("confirmConsumeBtn").disabled = true;

  const loaded = await fetchFreshLots();
  const container = document.getElementById("consumeLinesContainer");
  container.innerHTML = "";
  consumeLineCounter = 0;

  if (!loaded) {
    showModalError("Could not load lots from GET /api/v1/lots. Confirm Flask is running on :5000.");
  }
  addConsumeLine();

  bootstrap.Modal.getOrCreateInstance(document.getElementById("consumeModal")).show();
}

async function handleConsumeSubmit(event) {
  event.preventDefault();
  clearModalError();

  if (!document.getElementById("confirmConsumeCheck").checked) {
    showModalError("Tick the confirmation checkbox before submitting.");
    return;
  }

  const form = event.currentTarget;
  const rows = document.querySelectorAll("#consumeLinesContainer .consume-line-card");
  if (rows.length === 0) {
    showModalError("Add at least one lot line to consume.");
    return;
  }

  const consumptions = [];
  for (let i = 0; i < rows.length; i += 1) {
    const lotSel = rows[i].querySelector(".consume-lot-select");
    const qtyInp = rows[i].querySelector(".consume-qty-input");
    const seqInp = rows[i].querySelector(".consume-seq-input");

    const lotId = lotSel.value.trim();
    const qty = parseWholePositiveInt(qtyInp.value);
    const seqRaw = seqInp.value.trim();

    if (!lotId) {
      showModalError(`Line ${i + 1}: Please select a source lot.`);
      lotSel.focus();
      return;
    }
    if (qty === null) {
      qtyInp.setCustomValidity("Enter a whole number starting from 1.");
      form.reportValidity();
      showModalError(`Line ${i + 1}: Quantity must be a whole number starting from 1.`);
      return;
    }
    qtyInp.setCustomValidity("");

    const entry = { lot_id: lotId, qty };
    if (seqRaw !== "") {
      const seq = parseWholePositiveInt(seqRaw);
      if (seq === null) {
        seqInp.setCustomValidity("Operation sequence must be a positive whole number.");
        form.reportValidity();
        showModalError(`Line ${i + 1}: Operation sequence must be a positive integer.`);
        return;
      }
      seqInp.setCustomValidity("");
      entry.operation_seq = seq;
    }
    consumptions.push(entry);
  }

  const poId = consumeState.poId;
  const btn = document.getElementById("confirmConsumeBtn");
  btn.disabled = true;

  try {
    const res = await apiRequest(`/production-orders/${encodeURIComponent(poId)}/consume`, {
      method: "POST",
      body: JSON.stringify({ consumptions }),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showModalError(prefix + extractApiError(res.data, res.status));
      btn.disabled = false;
      return;
    }

    bootstrap.Modal.getOrCreateInstance(document.getElementById("consumeModal")).hide();

    const newLinks = Array.isArray(res.data?.genealogy_links) ? res.data.genealogy_links : [];
    const updatedPo = res.data?.production_order;
    sessionLinks = [...newLinks, ...sessionLinks].slice(0, 20);
    renderRecentLinks();

    const lotSummary = consumptions.map((c) => `${c.qty} from ${c.lot_id}`).join(", ");
    const poStatusText = updatedPo?.status ? ` · Status: ${updatedPo.status}` : "";
    showStatus(`Consumed ${lotSummary} into ${poId}${poStatusText} (${newLinks.length} genealogy link(s) created).`, "success");
    showSuccessToast("Lots Consumed", `${poId} · ${newLinks.length} link(s)`);
    await loadOrders(poId);
  } catch (err) {
    showModalError(`Consume request failed: ${err.message || err}`);
    btn.disabled = false;
  }
}

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  document.getElementById("themeToggleBtn").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  });

  const createForm = document.getElementById("createPoForm");
  const qtyInput = document.getElementById("poQtyPlanned");
  attachWholeNumberGuards(qtyInput, clearStatus, (msg) => showStatus(msg, "danger"));
  createForm.addEventListener("submit", handleCreatePo);
  createForm.addEventListener("reset", () => {
    qtyInput.setCustomValidity("");
    if (!suppressResetClear) clearStatus();
  });

  document.getElementById("refreshPoBtn").addEventListener("click", () => {
    clearStatus();
    loadOrders();
  });

  document.getElementById("poSearchInput").addEventListener("input", () => renderOrdersTable());
  document.getElementById("poStatusFilter").addEventListener("change", () => renderOrdersTable());
  document.getElementById("poSortOrder").addEventListener("change", () => renderOrdersTable());

  document.getElementById("addConsumeLineBtn").addEventListener("click", addConsumeLine);
  document.getElementById("confirmConsumeCheck").addEventListener("change", (ev) => {
    document.getElementById("confirmConsumeBtn").disabled = !ev.target.checked;
  });
  document.getElementById("consumeForm").addEventListener("submit", handleConsumeSubmit);

  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  loadOrders();
});
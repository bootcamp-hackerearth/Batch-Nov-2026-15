const API_BASE = "http://127.0.0.1:5000/api/v1";

const refreshBtn = document.getElementById("refresh-btn");
const tableAlert = document.getElementById("table-alert");
const tbody = document.getElementById("po-tbody");

const statTotalEl = document.getElementById("po-stat-total");
const statOpenEl = document.getElementById("po-stat-open");
const statFinishedEl = document.getElementById("po-stat-finished");
const statLotsEl = document.getElementById("po-stat-lots");

const consumeModalEl = document.getElementById("consume-modal");
const consumePoIdEl = document.getElementById("consume-po-id");
const consumePoItemEl = document.getElementById("consume-po-item");
const consumePoStatusEl = document.getElementById("consume-po-status");
const consumeAlert = document.getElementById("consume-alert");
const consumeStepInput = document.getElementById("consume-step-input");
const consumeLotSelect = document.getElementById("consume-lot-select");
const consumeReloadLotsBtn = document.getElementById("consume-reload-lots-btn");
const consumeLotInfo = document.getElementById("consume-lot-info");
const consumeQtyInput = document.getElementById("consume-qty");
const consumeQtyStatus = document.getElementById("consume-qty-status");
const consumeOpSeqInput = document.getElementById("consume-op-seq");
const consumeReviewBtn = document.getElementById("consume-review-btn");
const consumeStepConfirm = document.getElementById("consume-step-confirm");
const consumeConfirmHeading = document.getElementById("consume-confirm-heading");
const consumeConfirmWarning = document.getElementById("consume-confirm-warning");
const consumeConfirmList = document.getElementById("consume-confirm-list");
const consumeBackBtn = document.getElementById("consume-back-btn");
const consumeConfirmBtn = document.getElementById("consume-confirm-btn");

const consumeModal =
  typeof bootstrap !== "undefined" && bootstrap.Modal
    ? new bootstrap.Modal(consumeModalEl)
    : null;

const lotsById = new Map();
let cachedOrders = [];
let activePo = null;
let activeTrigger = null;
let pendingConsume = null;
let pendingAlertFocus = false;
let latestLotFetchId = 0;

function showAlert(el, type, message, moveFocus = false) {
  const isError = type === "danger" || type === "warning";
  el.setAttribute("role", isError ? "alert" : "status");
  el.setAttribute("aria-live", isError ? "assertive" : "polite");
  el.className = `alert mfg-alert alert-${type}`;
  el.textContent = message;
  if (moveFocus) {
    el.focus();
  }
}

function hideAlert(el) {
  el.setAttribute("role", "status");
  el.setAttribute("aria-live", "polite");
  el.className = "alert mfg-alert is-hidden";
  el.textContent = "";
}

function toMilli(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return NaN;
  return Math.round(num * 1000);
}

function formatMilli(milli) {
  if (!Number.isFinite(milli)) return "-";
  return (milli / 1000).toFixed(3);
}

function hasAtMostThreeDecimals(raw) {
  return /^\d+(?:\.\d{1,3})?$/.test(String(raw ?? "").trim());
}

function isPositiveIntegerString(raw) {
  const trimmed = String(raw ?? "").trim();
  if (!/^\d+$/.test(trimmed)) return false;
  const parsed = Number(trimmed);
  return Number.isSafeInteger(parsed) && parsed >= 1;
}

function canConsumeLot(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const qtyMilli = toMilli(lot?.quantity);
  return (status === "available" || status === "released") && Number.isFinite(qtyMilli) && qtyMilli > 0;
}

function shortUuid(value) {
  const s = String(value ?? "");
  return s.length > 13 ? `${s.slice(0, 8)}...${s.slice(-4)}` : s;
}

function formatDate(value) {
  if (!value) return "-";
  const d = new Date(value);
  return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleString();
}

function appendCell(row, text, className = "") {
  const td = document.createElement("td");
  if (className) td.className = className;
  td.textContent = text;
  row.appendChild(td);
}

function appendSummaryRow(listEl, labelText, valueText) {
  const li = document.createElement("li");
  li.className = "list-group-item d-flex justify-content-between gap-3";
  const nameSpan = document.createElement("span");
  nameSpan.className = "mfg-muted";
  nameSpan.textContent = labelText;
  const valSpan = document.createElement("strong");
  valSpan.className = "text-end text-break";
  valSpan.textContent = valueText;
  li.appendChild(nameSpan);
  li.appendChild(valSpan);
  listEl.appendChild(li);
}

async function parseJsonSafe(response) {
  const text = await response.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return { error: text };
  }
}

function extractErrorMessage(data, status) {
  if (data && (data.error || data.message || data.detail)) {
    return data.error || data.message || data.detail;
  }
  if (status === 409) return "Conflict: lot is on hold or already consumed (R-02).";
  if (status === 422) return "Validation error: check lot, quantity, and operation sequence.";
  if (status === 404) return "Record not found: refresh the page and try again.";
  return `Request failed with HTTP ${status}.`;
}

function updateSummaryStats() {
  const total = cachedOrders.length;
  const finished = cachedOrders.filter((po) => Boolean(po.finished_at)).length;
  const open = total - finished;
  let eligibleLots = 0;
  for (const lot of lotsById.values()) {
    if (canConsumeLot(lot)) eligibleLots += 1;
  }

  statTotalEl.textContent = String(total);
  statOpenEl.textContent = String(open);
  statFinishedEl.textContent = String(finished);
  statLotsEl.textContent = String(eligibleLots);
}

function renderEmptyRow(message) {
  tbody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 8;
  td.className = "text-center mfg-muted py-3";
  td.textContent = message;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderOrders(orders) {
  cachedOrders = orders;
  updateSummaryStats();

  if (!orders.length) {
    renderEmptyRow("No production orders found in mfg_traceability.");
    return;
  }

  tbody.textContent = "";
  for (const po of orders) {
    const tr = document.createElement("tr");
    const isFinished = Boolean(po.finished_at);

    appendCell(tr, po.po_id ?? "-", "fw-semibold font-monospace small");
    appendCell(tr, po.item_id ?? "-");
    appendCell(tr, formatMilli(toMilli(po.qty_planned)), "text-end");
    appendCell(tr, formatMilli(toMilli(po.qty_good)), "text-end");
    appendCell(tr, formatDate(po.started_at));
    appendCell(tr, formatDate(po.finished_at));

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = `badge ${isFinished ? "mfg-badge-finished" : "mfg-badge-open"}`;
    badge.textContent = isFinished ? "finished" : "open";
    statusTd.appendChild(badge);
    tr.appendChild(statusTd);

    const actionTd = document.createElement("td");
    const consumeBtn = document.createElement("button");
    consumeBtn.type = "button";
    consumeBtn.className = "btn btn-sm mfg-btn-consume";
    consumeBtn.textContent = "Consume";
    consumeBtn.setAttribute(
      "aria-label",
      `Consume material lot into production order ${po.po_id}${isFinished ? " (marked finished)" : ""}`
    );
    consumeBtn.addEventListener("click", () => openConsumeModal(po, consumeBtn));
    actionTd.appendChild(consumeBtn);
    tr.appendChild(actionTd);

    tbody.appendChild(tr);
  }
}

function getSelectedLot() {
  const id = consumeLotSelect.value;
  return id ? lotsById.get(id) || null : null;
}

function updateSelectedLotInfo() {
  const lot = getSelectedLot();
  if (!lot) {
    consumeLotInfo.textContent = "";
    consumeQtyInput.removeAttribute("max");
    updateConsumeQtyStatus();
    return;
  }

  const availMilli = toMilli(lot.quantity);
  const unit = lot.unit || "";
  consumeQtyInput.max = (availMilli / 1000).toFixed(3);
  consumeLotInfo.textContent =
    `Item: ${lot.item_id} · Available: ${formatMilli(availMilli)} ${unit} · Status: ${lot.status} · UUID: ${lot.lot_id}`;
  updateConsumeQtyStatus();
}

function updateConsumeQtyStatus() {
  const lot = getSelectedLot();
  const raw = consumeQtyInput.value.trim();

  if (!lot) {
    consumeQtyStatus.className = "small fw-semibold mfg-muted mt-1";
    consumeQtyStatus.textContent = "";
    return;
  }

  if (!raw) {
    consumeQtyStatus.className = "small fw-semibold mfg-muted mt-1";
    consumeQtyStatus.textContent = `Max consumable: ${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
    return;
  }

  if (!hasAtMostThreeDecimals(raw)) {
    consumeQtyStatus.className = "small fw-semibold mfg-text-err mt-1";
    consumeQtyStatus.textContent = "Enter a positive number with at most 3 decimal places.";
    return;
  }

  const qtyMilli = toMilli(raw);
  const availMilli = toMilli(lot.quantity);
  const unit = lot.unit || "";

  if (!Number.isFinite(qtyMilli) || qtyMilli <= 0) {
    consumeQtyStatus.className = "small fw-semibold mfg-text-err mt-1";
    consumeQtyStatus.textContent = "Consumption quantity must be greater than 0.";
    return;
  }

  if (qtyMilli > availMilli) {
    const overMilli = qtyMilli - availMilli;
    consumeQtyStatus.className = "small fw-semibold mfg-text-err mt-1";
    consumeQtyStatus.textContent =
      `Exceeds available ${formatMilli(availMilli)} ${unit} by ${formatMilli(overMilli)} ${unit} (R-01).`;
    return;
  }

  const remainingMilli = availMilli - qtyMilli;
  if (remainingMilli === 0) {
    consumeQtyStatus.className = "small fw-semibold mfg-text-ok mt-1";
    consumeQtyStatus.textContent =
      `Remaining after consume: 0.000 ${unit} (lot status will become "consumed").`;
  } else {
    consumeQtyStatus.className = "small fw-semibold mfg-text-ok mt-1";
    consumeQtyStatus.textContent =
      `Remaining after consume: ${formatMilli(remainingMilli)} ${unit}`.trim();
  }
}

function populateLotSelect(lots, preserveValue = "") {
  consumeLotSelect.textContent = "";

  if (!lots.length) {
    const emptyOpt = document.createElement("option");
    emptyOpt.value = "";
    emptyOpt.textContent = "No lots found in database";
    consumeLotSelect.appendChild(emptyOpt);
    consumeLotSelect.disabled = true;
    consumeReviewBtn.disabled = true;
    updateSelectedLotInfo();
    return;
  }

  const eligible = lots.filter(canConsumeLot);
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = eligible.length
    ? "-- Select an eligible lot --"
    : "No eligible lots available (all held or consumed)";
  consumeLotSelect.appendChild(placeholder);

  for (const lot of lots) {
    const opt = document.createElement("option");
    const isOk = canConsumeLot(lot);
    const qtyText = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
    const labelBase = `${lot.lot_number || lot.lot_id} (${lot.item_id}) — ${qtyText} — ${lot.status} [${shortUuid(lot.lot_id)}]`;

    opt.value = lot.lot_id;
    if (isOk) {
      opt.textContent = labelBase;
    } else {
      opt.disabled = true;
      const reason = String(lot.status || "").toLowerCase() === "hold" ? "blocked R-02" : "unavailable";
      opt.textContent = `${labelBase} (${reason})`;
    }
    consumeLotSelect.appendChild(opt);
  }

  consumeLotSelect.disabled = eligible.length === 0;
  consumeReviewBtn.disabled = eligible.length === 0;

  if (preserveValue && eligible.some((l) => l.lot_id === preserveValue)) {
    consumeLotSelect.value = preserveValue;
  } else {
    consumeLotSelect.value = "";
  }
  updateSelectedLotInfo();
}

async function loadOrders({ clearAlert = true } = {}) {
  if (clearAlert) {
    hideAlert(tableAlert);
  }
  try {
    const response = await fetch(`${API_BASE}/production-orders`);
    const data = await parseJsonSafe(response);
    if (!response.ok) {
      throw new Error(extractErrorMessage(data, response.status));
    }
    const orders = Array.isArray(data) ? data : (data?.production_orders ?? []);
    renderOrders(orders);
    return { ok: true };
  } catch (err) {
    cachedOrders = [];
    updateSummaryStats();
    renderEmptyRow("Could not load production orders.");
    if (clearAlert) {
      showAlert(
        tableAlert,
        "warning",
        `Failed to fetch production orders from ${API_BASE}/production-orders: ${err.message}. Confirm the Flask API server is running.`
      );
    }
    return { ok: false, error: err.message };
  }
}

async function loadLots({ updateModalSelect = false, preserveSelectedId = "" } = {}) {
  const fetchId = ++latestLotFetchId;
  if (updateModalSelect) {
    consumeLotSelect.disabled = true;
    consumeReviewBtn.disabled = true;
    consumeLotSelect.textContent = "";
    const loadingOpt = document.createElement("option");
    loadingOpt.value = "";
    loadingOpt.textContent = "Loading lots...";
    consumeLotSelect.appendChild(loadingOpt);
    consumeLotInfo.textContent = "";
  }

  try {
    const response = await fetch(`${API_BASE}/lots`);
    const data = await parseJsonSafe(response);
    if (!response.ok) {
      throw new Error(extractErrorMessage(data, response.status));
    }
    if (fetchId !== latestLotFetchId) {
      return { ok: false, stale: true };
    }
    const lots = Array.isArray(data) ? data : (data?.lots ?? []);
    lotsById.clear();
    for (const lot of lots) {
      if (lot && lot.lot_id) {
        lotsById.set(lot.lot_id, lot);
      }
    }
    updateSummaryStats();
    if (updateModalSelect) {
      populateLotSelect(lots, preserveSelectedId);
    }
    return { ok: true, lots };
  } catch (err) {
    if (fetchId !== latestLotFetchId) {
      return { ok: false, stale: true };
    }
    lotsById.clear();
    statLotsEl.textContent = "-";
    if (updateModalSelect) {
      consumeLotSelect.textContent = "";
      const errOpt = document.createElement("option");
      errOpt.value = "";
      errOpt.textContent = "Could not load lots";
      consumeLotSelect.appendChild(errOpt);
      consumeLotSelect.disabled = true;
      consumeReviewBtn.disabled = true;
      showAlert(
        consumeAlert,
        "warning",
        `Could not load lots from ${API_BASE}/lots: ${err.message}. Click Reload lots to retry.`
      );
    }
    return { ok: false, error: err.message };
  }
}

async function refreshAll({ clearAlert = true } = {}) {
  if (clearAlert) {
    hideAlert(tableAlert);
  }
  const [ordersResult, lotsResult] = await Promise.all([
    loadOrders({ clearAlert: false }),
    loadLots({ updateModalSelect: false }),
  ]);

  if (clearAlert && (!ordersResult.ok || !lotsResult.ok)) {
    const parts = [];
    if (!ordersResult.ok) parts.push(`production orders (${ordersResult.error})`);
    if (!lotsResult.ok && !lotsResult.stale) parts.push(`lots (${lotsResult.error})`);
    if (parts.length) {
      showAlert(
        tableAlert,
        "warning",
        `Failed to fetch ${parts.join(" and ")} from ${API_BASE}. Confirm the Flask API server is running.`
      );
    }
  }
  return { ordersResult, lotsResult };
}

function showConsumeStep(step) {
  if (step === "confirm") {
    consumeStepInput.classList.add("d-none");
    consumeStepConfirm.classList.remove("d-none");
    consumeConfirmHeading.focus();
  } else {
    consumeStepConfirm.classList.add("d-none");
    consumeStepInput.classList.remove("d-none");
  }
}

async function openConsumeModal(po, triggerBtn) {
  if (!consumeModal) {
    showAlert(
      tableAlert,
      "danger",
      "Bootstrap Modal library failed to load. Check your internet connection or reload the page.",
      true
    );
    return;
  }

  activePo = po;
  activeTrigger = triggerBtn;
  pendingConsume = null;
  pendingAlertFocus = false;

  const isFinished = Boolean(po.finished_at);
  hideAlert(consumeAlert);
  consumePoIdEl.textContent = po.po_id ?? "-";
  consumePoItemEl.textContent = po.item_id ?? "-";
  consumePoStatusEl.className = `badge ${isFinished ? "mfg-badge-finished" : "mfg-badge-open"}`;
  consumePoStatusEl.textContent = isFinished ? "finished" : "open";

  consumeQtyInput.value = "";
  consumeOpSeqInput.value = "";
  consumeQtyStatus.textContent = "";
  showConsumeStep("input");
  consumeModal.show();

  await loadLots({ updateModalSelect: true });
  if (!consumeLotSelect.disabled && activePo === po) {
    consumeLotSelect.focus();
  }
}

function validateConsumeInputs() {
  const lot = getSelectedLot();
  if (!lot) {
    return { error: "Select an eligible material lot to consume." };
  }
  if (!canConsumeLot(lot)) {
    return { error: `Lot ${lot.lot_number || lot.lot_id} cannot be consumed (status: ${lot.status}).` };
  }

  const qtyRaw = consumeQtyInput.value.trim();
  if (!qtyRaw) {
    return { error: "Consume quantity is required." };
  }
  if (!hasAtMostThreeDecimals(qtyRaw)) {
    return { error: "Consume quantity must be a positive number with at most 3 decimal places." };
  }
  const qtyMilli = toMilli(qtyRaw);
  const availMilli = toMilli(lot.quantity);
  if (!Number.isFinite(qtyMilli) || qtyMilli <= 0) {
    return { error: "Consume quantity must be greater than 0." };
  }
  if (qtyMilli > availMilli) {
    return {
      error: `Consume quantity (${formatMilli(qtyMilli)} ${lot.unit || ""}) exceeds available lot quantity (${formatMilli(availMilli)} ${lot.unit || ""}).`,
    };
  }

  const opRaw = consumeOpSeqInput.value.trim();
  let operationSeq = null;
  if (opRaw !== "") {
    if (!isPositiveIntegerString(opRaw)) {
      return { error: "Operation sequence must be a positive whole integer (e.g., 10, 20) or left blank." };
    }
    operationSeq = Number(opRaw);
  }

  return {
    lot,
    qtyMilli,
    remainingMilli: availMilli - qtyMilli,
    qty: qtyMilli / 1000,
    operationSeq,
  };
}

consumeLotSelect.addEventListener("change", () => {
  hideAlert(consumeAlert);
  updateSelectedLotInfo();
});

consumeQtyInput.addEventListener("input", updateConsumeQtyStatus);

consumeReloadLotsBtn.addEventListener("click", async () => {
  hideAlert(consumeAlert);
  const prevId = consumeLotSelect.value;
  await loadLots({ updateModalSelect: true, preserveSelectedId: prevId });
  if (!consumeLotSelect.disabled) {
    consumeLotSelect.focus();
  }
});

consumeReviewBtn.addEventListener("click", () => {
  hideAlert(consumeAlert);
  if (!activePo) return;

  const result = validateConsumeInputs();
  if (result.error) {
    showAlert(consumeAlert, "danger", result.error, true);
    return;
  }

  pendingConsume = result;
  const unit = result.lot.unit || "";
  const lotLabel = result.lot.lot_number || result.lot.lot_id;
  const finishNote = activePo.finished_at
    ? ` Note: ${activePo.po_id} is already marked finished.`
    : "";
  const zeroNote = result.remainingMilli === 0
    ? ` Because the remaining balance reaches 0.000 ${unit}, lot ${lotLabel} will be marked "consumed".`
    : "";

  consumeConfirmWarning.textContent =
    `Confirming will deduct ${formatMilli(result.qtyMilli)} ${unit} from ${lotLabel} ` +
    `and append an immutable CONSUMPTION genealogy link to ${activePo.po_id}.${zeroNote}${finishNote}`;

  consumeConfirmList.textContent = "";
  appendSummaryRow(consumeConfirmList, "Production Order", activePo.po_id);
  appendSummaryRow(consumeConfirmList, "Material Lot", lotLabel);
  appendSummaryRow(consumeConfirmList, "Lot UUID", result.lot.lot_id);
  appendSummaryRow(consumeConfirmList, "Qty to Consume", `${formatMilli(result.qtyMilli)} ${unit}`.trim());
  appendSummaryRow(consumeConfirmList, "Remaining Lot Qty", `${formatMilli(result.remainingMilli)} ${unit}`.trim());
  appendSummaryRow(
    consumeConfirmList,
    "Operation Seq",
    result.operationSeq === null ? "None (null)" : String(result.operationSeq)
  );

  showConsumeStep("confirm");
});

consumeBackBtn.addEventListener("click", () => {
  hideAlert(consumeAlert);
  showConsumeStep("input");
  consumeQtyInput.focus();
});

consumeConfirmBtn.addEventListener("click", async () => {
  if (!activePo || !pendingConsume) return;
  hideAlert(consumeAlert);

  const poRef = activePo;
  const payloadRef = pendingConsume;
  const body = {
    lot_id: payloadRef.lot.lot_id,
    operation_seq: payloadRef.operationSeq,
    qty: payloadRef.qty,
  };

  consumeConfirmBtn.disabled = true;
  consumeBackBtn.disabled = true;
  consumeConfirmBtn.textContent = "Consuming...";

  try {
    const response = await fetch(
      `${API_BASE}/production-orders/${encodeURIComponent(poRef.po_id)}/consume`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }
    );
    const data = await parseJsonSafe(response);

    if (!response.ok) {
      const msg = extractErrorMessage(data, response.status);
      showAlert(consumeAlert, "danger", `HTTP ${response.status} — ${msg}`, true);
      return;
    }

    const linkIdText = data?.link_id ? ` Link ID: ${data.link_id}.` : "";
    const unit = payloadRef.lot.unit || "";
    const lotLabel = payloadRef.lot.lot_number || payloadRef.lot.lot_id;
    const remText = payloadRef.remainingMilli === 0
      ? ` Lot is now "consumed" (0.000 ${unit} remaining).`
      : ` Remaining lot balance: ${formatMilli(payloadRef.remainingMilli)} ${unit}.`;

    pendingAlertFocus = true;
    consumeModal.hide();

    const { ordersResult, lotsResult } = await refreshAll({ clearAlert: false });
    if (ordersResult.ok && lotsResult.ok) {
      showAlert(
        tableAlert,
        "success",
        `Consumed ${formatMilli(payloadRef.qtyMilli)} ${unit} from ${lotLabel} into ${poRef.po_id}.${remText}${linkIdText}`,
        false
      );
    } else {
      showAlert(
        tableAlert,
        "warning",
        `Consumption succeeded on the server, but refreshing one or more lists failed. Click Refresh to verify updated balances.${linkIdText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      consumeAlert,
      "danger",
      `Network error reaching ${API_BASE}/production-orders/${poRef.po_id}/consume: ${err.message}. Confirm Flask is running.`,
      true
    );
  } finally {
    consumeConfirmBtn.disabled = false;
    consumeBackBtn.disabled = false;
    consumeConfirmBtn.textContent = "Confirm Consume";
  }
});

consumeModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeTrigger;
  const focusAlert = pendingAlertFocus;

  activePo = null;
  activeTrigger = null;
  pendingConsume = null;
  pendingAlertFocus = false;
  hideAlert(consumeAlert);
  showConsumeStep("input");
  consumeQtyInput.value = "";
  consumeOpSeqInput.value = "";
  consumeQtyStatus.textContent = "";
  consumeLotInfo.textContent = "";

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

refreshBtn.addEventListener("click", () => refreshAll({ clearAlert: true }));
document.addEventListener("DOMContentLoaded", () => refreshAll({ clearAlert: true }));
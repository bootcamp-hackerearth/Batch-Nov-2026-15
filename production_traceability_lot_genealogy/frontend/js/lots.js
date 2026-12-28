const API_BASE = "http://127.0.0.1:5000/api/v1";

const form = document.getElementById("lot-form");
const submitBtn = document.getElementById("submit-btn");
const clearBtn = document.getElementById("clear-btn");
const refreshBtn = document.getElementById("refresh-btn");
const formAlert = document.getElementById("form-alert");
const tableAlert = document.getElementById("table-alert");
const copyStatus = document.getElementById("copy-status");
const tbody = document.getElementById("lots-tbody");

const splitModalEl = document.getElementById("split-modal");
const splitParentNumberEl = document.getElementById("split-parent-number");
const splitParentQtyEl = document.getElementById("split-parent-qty");
const splitParentUuidEl = document.getElementById("split-parent-uuid");
const splitAlert = document.getElementById("split-alert");
const splitStepInput = document.getElementById("split-step-input");
const splitPartsList = document.getElementById("split-parts-list");
const splitAddPartBtn = document.getElementById("split-add-part-btn");
const splitSumStatus = document.getElementById("split-sum-status");
const splitReviewBtn = document.getElementById("split-review-btn");
const splitStepConfirm = document.getElementById("split-step-confirm");
const splitConfirmHeading = document.getElementById("split-confirm-heading");
const splitConfirmWarning = document.getElementById("split-confirm-warning");
const splitConfirmList = document.getElementById("split-confirm-list");
const splitBackBtn = document.getElementById("split-back-btn");
const splitConfirmBtn = document.getElementById("split-confirm-btn");

const holdModalEl = document.getElementById("hold-modal");
const holdLotNumberEl = document.getElementById("hold-lot-number");
const holdLotQtyEl = document.getElementById("hold-lot-qty");
const holdLotStatusEl = document.getElementById("hold-lot-status");
const holdLotUuidEl = document.getElementById("hold-lot-uuid");
const holdAlert = document.getElementById("hold-alert");
const holdStepInput = document.getElementById("hold-step-input");
const holdReasonInput = document.getElementById("hold-reason");
const holdReasonCount = document.getElementById("hold-reason-count");
const holdReviewBtn = document.getElementById("hold-review-btn");
const holdStepConfirm = document.getElementById("hold-step-confirm");
const holdConfirmHeading = document.getElementById("hold-confirm-heading");
const holdConfirmWarning = document.getElementById("hold-confirm-warning");
const holdConfirmList = document.getElementById("hold-confirm-list");
const holdBackBtn = document.getElementById("hold-back-btn");
const holdConfirmBtn = document.getElementById("hold-confirm-btn");

const releaseModalEl = document.getElementById("release-modal");
const releaseLotNumberEl = document.getElementById("release-lot-number");
const releaseLotQtyEl = document.getElementById("release-lot-qty");
const releaseLotStatusEl = document.getElementById("release-lot-status");
const releaseLotUuidEl = document.getElementById("release-lot-uuid");
const releaseAlert = document.getElementById("release-alert");
const releaseStepInput = document.getElementById("release-step-input");
const releaseRefInput = document.getElementById("release-approval-ref");
const releaseRefCount = document.getElementById("release-ref-count");
const releaseReviewBtn = document.getElementById("release-review-btn");
const releaseStepConfirm = document.getElementById("release-step-confirm");
const releaseConfirmHeading = document.getElementById("release-confirm-heading");
const releaseConfirmWarning = document.getElementById("release-confirm-warning");
const releaseConfirmList = document.getElementById("release-confirm-list");
const releaseBackBtn = document.getElementById("release-back-btn");
const releaseConfirmBtn = document.getElementById("release-confirm-btn");

const splitModal =
  typeof bootstrap !== "undefined" && bootstrap.Modal
    ? new bootstrap.Modal(splitModalEl)
    : null;

const holdModal =
  typeof bootstrap !== "undefined" && bootstrap.Modal
    ? new bootstrap.Modal(holdModalEl)
    : null;

const releaseModal =
  typeof bootstrap !== "undefined" && bootstrap.Modal
    ? new bootstrap.Modal(releaseModalEl)
    : null;

let activeSplitLot = null;
let activeSplitTrigger = null;
let pendingSplitQuantities = [];
let pendingSplitAlertFocus = false;

let activeHoldLot = null;
let activeHoldTrigger = null;
let pendingHoldReason = "";
let pendingHoldAlertFocus = false;

let activeReleaseLot = null;
let activeReleaseTrigger = null;
let pendingReleaseRef = "";
let pendingReleaseAlertFocus = false;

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
  return (milli / 1000).toFixed(3);
}

function hasAtMostThreeDecimals(raw) {
  return /^\d+(?:\.\d{1,3})?$/.test(String(raw ?? "").trim());
}

function canSplitLot(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const qtyMilli = toMilli(lot?.quantity);
  return (status === "available" || status === "released") && Number.isFinite(qtyMilli) && qtyMilli >= 2;
}

function splitDisabledReason(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const qtyMilli = toMilli(lot?.quantity);
  const label = lot?.lot_number || lot?.lot_id || "lot";
  if (status === "hold") {
    return `Cannot split ${label}: lot is on hold (R-02).`;
  }
  if (status === "consumed" || !Number.isFinite(qtyMilli) || qtyMilli <= 0) {
    return `Cannot split ${label}: no available quantity remaining.`;
  }
  return `Cannot split ${label}: quantity (${formatMilli(qtyMilli)} ${lot?.unit || ""}) is too small to split into 2 positive parts.`.trim();
}

function canHoldLot(lot) {
  const status = String(lot?.status || "").toLowerCase();
  return status === "available" || status === "released";
}

function holdDisabledReason(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const label = lot?.lot_number || lot?.lot_id || "lot";
  if (status === "hold") {
    return `Cannot place ${label} on hold: lot is already on hold.`;
  }
  if (status === "consumed") {
    return `Cannot place ${label} on hold: lot is already consumed.`;
  }
  return `Cannot place ${label} on hold: unsupported status (${lot?.status || "unknown"}).`;
}

function canReleaseLot(lot) {
  return String(lot?.status || "").toLowerCase() === "hold";
}

function releaseDisabledReason(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const label = lot?.lot_number || lot?.lot_id || "lot";
  if (status === "available") {
    return `Cannot release ${label}: lot is available, not on hold.`;
  }
  if (status === "released") {
    return `Cannot release ${label}: lot is already released.`;
  }
  if (status === "consumed") {
    return `Cannot release ${label}: lot is consumed.`;
  }
  return `Cannot release ${label}: lot is not on hold (status: ${lot?.status || "unknown"}).`;
}

function statusBadgeClass(status) {
  switch (String(status || "").toLowerCase()) {
    case "available":
      return "mfg-badge-available";
    case "hold":
      return "mfg-badge-hold";
    case "released":
      return "mfg-badge-released";
    case "consumed":
      return "mfg-badge-consumed";
    default:
      return "text-bg-light";
  }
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

async function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }
  const helper = document.createElement("textarea");
  helper.value = text;
  helper.setAttribute("readonly", "");
  helper.style.position = "fixed";
  helper.style.left = "-9999px";
  document.body.appendChild(helper);
  helper.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(helper);
  if (!ok) {
    throw new Error("Clipboard copy blocked by browser.");
  }
}

function appendUuidCell(row, value, lotLabel) {
  const td = document.createElement("td");
  const full = String(value ?? "");
  if (!full) {
    td.textContent = "-";
    row.appendChild(td);
    return;
  }

  const wrap = document.createElement("div");
  wrap.className = "d-flex align-items-center gap-2";

  const shortSpan = document.createElement("span");
  shortSpan.className = "font-monospace small";
  shortSpan.setAttribute("aria-hidden", "true");
  shortSpan.textContent = full.length > 13 ? `${full.slice(0, 8)}...${full.slice(-4)}` : full;
  shortSpan.title = full;

  const fullSr = document.createElement("span");
  fullSr.className = "visually-hidden";
  fullSr.textContent = full;

  const copyBtn = document.createElement("button");
  copyBtn.type = "button";
  copyBtn.className = "mfg-copy-btn";
  copyBtn.textContent = "Copy";
  copyBtn.setAttribute("aria-label", `Copy full UUID for ${lotLabel || full}`);

  copyBtn.addEventListener("click", async () => {
    try {
      await copyText(full);
      copyBtn.textContent = "Copied";
      copyStatus.textContent = `Copied full UUID for ${lotLabel || full}.`;
      setTimeout(() => {
        copyBtn.textContent = "Copy";
      }, 1500);
    } catch {
      copyStatus.textContent = `Could not copy UUID. Full value: ${full}`;
      showAlert(tableAlert, "warning", `Clipboard unavailable. Full UUID for ${lotLabel || "lot"}: ${full}`);
    }
  });

  wrap.appendChild(shortSpan);
  wrap.appendChild(fullSr);
  wrap.appendChild(copyBtn);
  td.appendChild(wrap);
  row.appendChild(td);
}

function appendActionCell(row, lot) {
  const td = document.createElement("td");
  const group = document.createElement("div");
  group.className = "d-flex flex-wrap gap-1";

  const splitBtn = document.createElement("button");
  splitBtn.type = "button";
  splitBtn.className = "btn btn-sm mfg-btn-split";
  splitBtn.textContent = "Split";

  if (canSplitLot(lot)) {
    splitBtn.setAttribute("aria-label", `Split lot ${lot.lot_number || lot.lot_id}`);
    splitBtn.addEventListener("click", () => openSplitModal(lot, splitBtn));
  } else {
    const reason = splitDisabledReason(lot);
    splitBtn.disabled = true;
    splitBtn.title = reason;
    splitBtn.setAttribute("aria-label", reason);
  }

  const holdBtn = document.createElement("button");
  holdBtn.type = "button";
  holdBtn.className = "btn btn-sm mfg-btn-hold";
  holdBtn.textContent = "Hold";

  if (canHoldLot(lot)) {
    holdBtn.setAttribute("aria-label", `Place lot ${lot.lot_number || lot.lot_id} on hold`);
    holdBtn.addEventListener("click", () => openHoldModal(lot, holdBtn));
  } else {
    const reason = holdDisabledReason(lot);
    holdBtn.disabled = true;
    holdBtn.title = reason;
    holdBtn.setAttribute("aria-label", reason);
  }

  const releaseBtn = document.createElement("button");
  releaseBtn.type = "button";
  releaseBtn.className = "btn btn-sm mfg-btn-release";
  releaseBtn.textContent = "Release";

  if (canReleaseLot(lot)) {
    releaseBtn.setAttribute("aria-label", `Release lot ${lot.lot_number || lot.lot_id} from hold`);
    releaseBtn.addEventListener("click", () => openReleaseModal(lot, releaseBtn));
  } else {
    const reason = releaseDisabledReason(lot);
    releaseBtn.disabled = true;
    releaseBtn.title = reason;
    releaseBtn.setAttribute("aria-label", reason);
  }

  group.appendChild(splitBtn);
  group.appendChild(holdBtn);
  group.appendChild(releaseBtn);
  td.appendChild(group);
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

function reindexSplitParts() {
  const rows = Array.from(splitPartsList.querySelectorAll(".split-part-row"));
  const unit = activeSplitLot?.unit || "";
  rows.forEach((row, index) => {
    const partNum = index + 1;
    const label = row.querySelector("label");
    const input = row.querySelector("input");
    const removeBtn = row.querySelector("button");
    const inputId = `split-part-qty-${partNum}`;

    label.setAttribute("for", inputId);
    label.textContent = unit ? `Part ${partNum} Quantity (${unit})` : `Part ${partNum} Quantity`;
    input.id = inputId;

    if (rows.length > 2) {
      removeBtn.classList.remove("d-none");
      removeBtn.setAttribute("aria-label", `Remove Part ${partNum}`);
    } else {
      removeBtn.classList.add("d-none");
    }
  });
  updateSplitSumStatus();
}

function addSplitPartRow(initialValue = "", focusInput = false) {
  const row = document.createElement("div");
  row.className = "split-part-row d-flex align-items-end gap-2";

  const fieldWrap = document.createElement("div");
  fieldWrap.className = "flex-grow-1";

  const label = document.createElement("label");
  label.className = "form-label small mb-1";

  const input = document.createElement("input");
  input.type = "number";
  input.className = "form-control split-part-input";
  input.min = "0.001";
  input.step = "0.001";
  input.required = true;
  input.placeholder = "0.000";
  input.setAttribute("aria-describedby", "split-parts-help");
  if (initialValue !== "") {
    input.value = initialValue;
  }
  input.addEventListener("input", updateSplitSumStatus);

  const removeBtn = document.createElement("button");
  removeBtn.type = "button";
  removeBtn.className = "btn btn-sm mfg-btn-remove";
  removeBtn.textContent = "Remove";
  removeBtn.addEventListener("click", () => {
    row.remove();
    reindexSplitParts();
    splitAddPartBtn.focus();
  });

  fieldWrap.appendChild(label);
  fieldWrap.appendChild(input);
  row.appendChild(fieldWrap);
  row.appendChild(removeBtn);
  splitPartsList.appendChild(row);

  reindexSplitParts();
  if (focusInput) {
    input.focus();
  }
}

function updateSplitSumStatus() {
  if (!activeSplitLot) {
    splitSumStatus.textContent = "";
    return;
  }
  const parentMilli = toMilli(activeSplitLot.quantity);
  const inputs = Array.from(splitPartsList.querySelectorAll(".split-part-input"));
  let sumMilli = 0;
  let hasInvalid = false;

  for (const input of inputs) {
    const raw = input.value.trim();
    if (!raw || !hasAtMostThreeDecimals(raw)) {
      hasInvalid = true;
      continue;
    }
    const milli = toMilli(raw);
    if (!Number.isFinite(milli) || milli <= 0) {
      hasInvalid = true;
      continue;
    }
    sumMilli += milli;
  }

  const unit = activeSplitLot.unit || "";
  if (hasInvalid) {
    splitSumStatus.className = "small fw-semibold mfg-text-err";
    splitSumStatus.textContent = `Enter valid positive quantities (Parent: ${formatMilli(parentMilli)} ${unit}).`;
    return;
  }

  const diffMilli = parentMilli - sumMilli;
  if (diffMilli === 0) {
    splitSumStatus.className = "small fw-semibold mfg-text-ok";
    splitSumStatus.textContent = `Balanced: ${formatMilli(sumMilli)} / ${formatMilli(parentMilli)} ${unit}`;
  } else {
    const relation = diffMilli > 0 ? `${formatMilli(diffMilli)} remaining` : `${formatMilli(-diffMilli)} over`;
    splitSumStatus.className = "small fw-semibold mfg-text-err";
    splitSumStatus.textContent = `Total: ${formatMilli(sumMilli)} / ${formatMilli(parentMilli)} ${unit} (${relation})`;
  }
}

function collectValidatedSplitQuantities() {
  const parentMilli = toMilli(activeSplitLot.quantity);
  const inputs = Array.from(splitPartsList.querySelectorAll(".split-part-input"));
  if (inputs.length < 2) {
    return { error: "At least 2 child parts are required to split a lot." };
  }

  const quantities = [];
  let sumMilli = 0;

  for (let i = 0; i < inputs.length; i += 1) {
    const raw = inputs[i].value.trim();
    if (!raw) {
      return { error: `Part ${i + 1} quantity is required.` };
    }
    if (!hasAtMostThreeDecimals(raw)) {
      return { error: `Part ${i + 1} must be a positive number with at most 3 decimal places.` };
    }
    const milli = toMilli(raw);
    if (!Number.isFinite(milli) || milli <= 0) {
      return { error: `Part ${i + 1} quantity must be greater than 0.` };
    }
    sumMilli += milli;
    quantities.push(milli / 1000);
  }

  if (sumMilli !== parentMilli) {
    const unit = activeSplitLot.unit || "";
    return {
      error: `Split quantities total ${formatMilli(sumMilli)} ${unit}, but parent lot ${activeSplitLot.lot_number} has ${formatMilli(parentMilli)} ${unit} (R-01).`,
    };
  }

  return { quantities };
}

function showSplitStep(step) {
  if (step === "confirm") {
    splitStepInput.classList.add("d-none");
    splitStepConfirm.classList.remove("d-none");
    splitConfirmHeading.focus();
  } else {
    splitStepConfirm.classList.add("d-none");
    splitStepInput.classList.remove("d-none");
  }
}

function openSplitModal(lot, triggerBtn) {
  if (!splitModal) {
    showAlert(
      tableAlert,
      "danger",
      "Bootstrap Modal library failed to load. Check your internet connection or reload the page.",
      true
    );
    return;
  }

  activeSplitLot = lot;
  activeSplitTrigger = triggerBtn;
  pendingSplitQuantities = [];
  pendingSplitAlertFocus = false;

  hideAlert(splitAlert);
  splitParentNumberEl.textContent = lot.lot_number ?? "-";
  splitParentQtyEl.textContent = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
  splitParentUuidEl.textContent = lot.lot_id ?? "-";

  splitPartsList.textContent = "";
  const totalMilli = toMilli(lot.quantity);
  const firstHalf = Math.floor(totalMilli / 2);
  const secondHalf = totalMilli - firstHalf;
  addSplitPartRow(formatMilli(firstHalf));
  addSplitPartRow(formatMilli(secondHalf));

  showSplitStep("input");
  splitModal.show();
}

function updateHoldReasonCount() {
  holdReasonCount.textContent = `${holdReasonInput.value.length} / 255`;
}

function showHoldStep(step) {
  if (step === "confirm") {
    holdStepInput.classList.add("d-none");
    holdStepConfirm.classList.remove("d-none");
    holdConfirmHeading.focus();
  } else {
    holdStepConfirm.classList.add("d-none");
    holdStepInput.classList.remove("d-none");
  }
}

function openHoldModal(lot, triggerBtn) {
  if (!holdModal) {
    showAlert(
      tableAlert,
      "danger",
      "Bootstrap Modal library failed to load. Check your internet connection or reload the page.",
      true
    );
    return;
  }

  activeHoldLot = lot;
  activeHoldTrigger = triggerBtn;
  pendingHoldReason = "";
  pendingHoldAlertFocus = false;

  hideAlert(holdAlert);
  holdLotNumberEl.textContent = lot.lot_number ?? "-";
  holdLotQtyEl.textContent = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
  holdLotStatusEl.className = `badge ${statusBadgeClass(lot.status)}`;
  holdLotStatusEl.textContent = lot.status ?? "unknown";
  holdLotUuidEl.textContent = lot.lot_id ?? "-";

  holdReasonInput.value = "";
  updateHoldReasonCount();
  showHoldStep("input");
  holdModal.show();
}

function updateReleaseRefCount() {
  releaseRefCount.textContent = `${releaseRefInput.value.length} / 100`;
}

function showReleaseStep(step) {
  if (step === "confirm") {
    releaseStepInput.classList.add("d-none");
    releaseStepConfirm.classList.remove("d-none");
    releaseConfirmHeading.focus();
  } else {
    releaseStepConfirm.classList.add("d-none");
    releaseStepInput.classList.remove("d-none");
  }
}

function openReleaseModal(lot, triggerBtn) {
  if (!releaseModal) {
    showAlert(
      tableAlert,
      "danger",
      "Bootstrap Modal library failed to load. Check your internet connection or reload the page.",
      true
    );
    return;
  }

  activeReleaseLot = lot;
  activeReleaseTrigger = triggerBtn;
  pendingReleaseRef = "";
  pendingReleaseAlertFocus = false;

  hideAlert(releaseAlert);
  releaseLotNumberEl.textContent = lot.lot_number ?? "-";
  releaseLotQtyEl.textContent = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
  releaseLotStatusEl.className = `badge ${statusBadgeClass(lot.status)}`;
  releaseLotStatusEl.textContent = lot.status ?? "unknown";
  releaseLotUuidEl.textContent = lot.lot_id ?? "-";

  releaseRefInput.value = "";
  updateReleaseRefCount();
  showReleaseStep("input");
  releaseModal.show();
}

function renderEmptyRow(message) {
  tbody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 10;
  td.className = "text-center mfg-muted py-3";
  td.textContent = message;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderLots(lots) {
  if (!lots.length) {
    renderEmptyRow("No lots found. Use the form above to receive the first lot.");
    return;
  }

  tbody.textContent = "";
  for (const lot of lots) {
    const tr = document.createElement("tr");
    appendUuidCell(tr, lot.lot_id, lot.lot_number);
    appendCell(tr, lot.lot_number ?? "-", "fw-semibold");
    appendCell(tr, lot.item_id ?? "-");
    appendCell(tr, lot.supplier_id || "-");
    appendCell(tr, lot.supplier_lot_no || "-");
    appendCell(tr, lot.quantity ?? "-", "text-end");
    appendCell(tr, lot.unit ?? "-");

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = `badge ${statusBadgeClass(lot.status)}`;
    badge.textContent = lot.status ?? "unknown";
    statusTd.appendChild(badge);
    tr.appendChild(statusTd);

    appendCell(tr, formatDate(lot.received_at));
    appendActionCell(tr, lot);
    tbody.appendChild(tr);
  }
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
  if (status === 409) return "Conflict: check lot status (R-02) or duplicate lot number (R-03).";
  if (status === 422) return "Validation error: check field values and constraints.";
  return `Request failed with HTTP ${status}.`;
}

async function loadLots({ clearAlert = true } = {}) {
  if (clearAlert) {
    hideAlert(tableAlert);
  }
  try {
    const response = await fetch(`${API_BASE}/lots`);
    const data = await parseJsonSafe(response);
    if (!response.ok) {
      throw new Error(extractErrorMessage(data, response.status));
    }
    const lots = Array.isArray(data) ? data : (data?.lots ?? data?.items ?? []);
    renderLots(lots);
    return { ok: true };
  } catch (err) {
    renderEmptyRow("Could not load lots.");
    if (clearAlert) {
      showAlert(
        tableAlert,
        "warning",
        `Failed to fetch lots from ${API_BASE}/lots: ${err.message}. Confirm the Flask API server is running.`
      );
    }
    return { ok: false, error: err.message };
  }
}

splitAddPartBtn.addEventListener("click", () => {
  hideAlert(splitAlert);
  addSplitPartRow("", true);
});

splitReviewBtn.addEventListener("click", () => {
  hideAlert(splitAlert);
  if (!activeSplitLot) return;

  const result = collectValidatedSplitQuantities();
  if (result.error) {
    showAlert(splitAlert, "danger", result.error, true);
    return;
  }

  pendingSplitQuantities = result.quantities;
  const unit = activeSplitLot.unit || "";

  splitConfirmWarning.textContent =
    `Confirming will consume ${activeSplitLot.lot_number} (setting quantity to 0 ${unit}), ` +
    `create ${pendingSplitQuantities.length} new UUID child lot(s), and record immutable SPLIT genealogy links.`;

  splitConfirmList.textContent = "";
  pendingSplitQuantities.forEach((qty, idx) => {
    appendSummaryRow(splitConfirmList, `Child Part ${idx + 1}`, `${formatMilli(toMilli(qty))} ${unit}`.trim());
  });

  showSplitStep("confirm");
});

splitBackBtn.addEventListener("click", () => {
  hideAlert(splitAlert);
  showSplitStep("input");
  const firstInput = splitPartsList.querySelector(".split-part-input");
  if (firstInput) firstInput.focus();
});

splitConfirmBtn.addEventListener("click", async () => {
  if (!activeSplitLot || pendingSplitQuantities.length < 2) return;
  hideAlert(splitAlert);

  const lotRef = activeSplitLot;
  const partsPayload = pendingSplitQuantities.map((quantity) => ({ quantity }));

  splitConfirmBtn.disabled = true;
  splitBackBtn.disabled = true;
  splitConfirmBtn.textContent = "Splitting...";

  try {
    const response = await fetch(
      `${API_BASE}/lots/${encodeURIComponent(lotRef.lot_id)}/split`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ parts: partsPayload }),
      }
    );
    const data = await parseJsonSafe(response);

    if (!response.ok) {
      const msg = extractErrorMessage(data, response.status);
      showAlert(splitAlert, "danger", `HTTP ${response.status} — ${msg}`, true);
      return;
    }

    const childIds = Array.isArray(data?.child_lot_ids)
      ? data.child_lot_ids
      : Array.isArray(data?.children)
        ? data.children.map((c) => c.lot_id).filter(Boolean)
        : [];
    const idsText = childIds.length ? ` Child lot IDs: ${childIds.join(", ")}.` : "";

    pendingSplitAlertFocus = true;
    splitModal.hide();

    const refresh = await loadLots({ clearAlert: false });
    if (refresh.ok) {
      showAlert(
        tableAlert,
        "success",
        `Lot ${lotRef.lot_number} split into ${partsPayload.length} child lots (parent is now consumed).${idsText}`,
        false
      );
    } else {
      showAlert(
        tableAlert,
        "warning",
        `Lot ${lotRef.lot_number} split succeeded on the server, but refreshing the table failed (${refresh.error}). Click Refresh to view updated rows.${idsText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      splitAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/split: ${err.message}. Confirm Flask is running.`,
      true
    );
  } finally {
    splitConfirmBtn.disabled = false;
    splitBackBtn.disabled = false;
    splitConfirmBtn.textContent = "Confirm Split";
  }
});

splitModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeSplitTrigger;
  const focusAlert = pendingSplitAlertFocus;

  activeSplitLot = null;
  activeSplitTrigger = null;
  pendingSplitQuantities = [];
  pendingSplitAlertFocus = false;
  hideAlert(splitAlert);
  showSplitStep("input");

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

holdReasonInput.addEventListener("input", updateHoldReasonCount);

holdReviewBtn.addEventListener("click", () => {
  hideAlert(holdAlert);
  if (!activeHoldLot) return;

  const reason = holdReasonInput.value.trim();
  if (!reason) {
    showAlert(holdAlert, "danger", "Hold reason is required (cannot be blank).", true);
    return;
  }
  if (reason.length > 255) {
    showAlert(holdAlert, "danger", "Hold reason must be 255 characters or fewer.", true);
    return;
  }

  pendingHoldReason = reason;
  const lotLabel = activeHoldLot.lot_number || activeHoldLot.lot_id;
  holdConfirmWarning.textContent =
    `Confirming will set ${lotLabel} to status "hold" and create a hold record. ` +
    "Held lots cannot be consumed, split, merged, or shipped until released (R-02).";

  holdConfirmList.textContent = "";
  appendSummaryRow(holdConfirmList, "Lot Number", lotLabel);
  appendSummaryRow(
    holdConfirmList,
    "Quantity",
    `${formatMilli(toMilli(activeHoldLot.quantity))} ${activeHoldLot.unit || ""}`.trim()
  );
  appendSummaryRow(holdConfirmList, "Hold Reason", pendingHoldReason);

  showHoldStep("confirm");
});

holdBackBtn.addEventListener("click", () => {
  hideAlert(holdAlert);
  showHoldStep("input");
  holdReasonInput.focus();
});

holdConfirmBtn.addEventListener("click", async () => {
  if (!activeHoldLot || !pendingHoldReason) return;
  hideAlert(holdAlert);

  const lotRef = activeHoldLot;
  const reasonText = pendingHoldReason;

  holdConfirmBtn.disabled = true;
  holdBackBtn.disabled = true;
  holdConfirmBtn.textContent = "Placing Hold...";

  try {
    const response = await fetch(
      `${API_BASE}/lots/${encodeURIComponent(lotRef.lot_id)}/hold`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason: reasonText }),
      }
    );
    const data = await parseJsonSafe(response);

    if (!response.ok) {
      const msg = extractErrorMessage(data, response.status);
      showAlert(holdAlert, "danger", `HTTP ${response.status} — ${msg}`, true);
      return;
    }

    const holdIdText = data?.hold_id ? ` Hold ID: ${data.hold_id}.` : "";
    const statusText = data?.status ? ` Status is now "${data.status}".` : "";

    pendingHoldAlertFocus = true;
    holdModal.hide();

    const refresh = await loadLots({ clearAlert: false });
    if (refresh.ok) {
      showAlert(
        tableAlert,
        "success",
        `Lot ${lotRef.lot_number} placed on hold.${statusText}${holdIdText}`,
        false
      );
    } else {
      showAlert(
        tableAlert,
        "warning",
        `Lot ${lotRef.lot_number} hold succeeded on the server, but refreshing the table failed (${refresh.error}). Click Refresh to view updated rows.${holdIdText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      holdAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/hold: ${err.message}. Confirm Flask is running.`,
      true
    );
  } finally {
    holdConfirmBtn.disabled = false;
    holdBackBtn.disabled = false;
    holdConfirmBtn.textContent = "Confirm Hold";
  }
});

holdModalEl.addEventListener("shown.bs.modal", () => {
  if (!holdStepInput.classList.contains("d-none")) {
    holdReasonInput.focus();
  }
});

holdModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeHoldTrigger;
  const focusAlert = pendingHoldAlertFocus;

  activeHoldLot = null;
  activeHoldTrigger = null;
  pendingHoldReason = "";
  pendingHoldAlertFocus = false;
  holdReasonInput.value = "";
  updateHoldReasonCount();
  hideAlert(holdAlert);
  showHoldStep("input");

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

releaseRefInput.addEventListener("input", updateReleaseRefCount);

releaseReviewBtn.addEventListener("click", () => {
  hideAlert(releaseAlert);
  if (!activeReleaseLot) return;

  const ref = releaseRefInput.value.trim();
  if (!ref) {
    showAlert(releaseAlert, "danger", "Quality approval reference is required (cannot be blank).", true);
    return;
  }
  if (ref.length > 100) {
    showAlert(releaseAlert, "danger", "Quality approval reference must be 100 characters or fewer.", true);
    return;
  }

  pendingReleaseRef = ref;
  const lotLabel = activeReleaseLot.lot_number || activeReleaseLot.lot_id;
  releaseConfirmWarning.textContent =
    `Confirming will close active hold record(s) on ${lotLabel}, record quality approval reference "${pendingReleaseRef}", ` +
    'and set status to "released".';

  releaseConfirmList.textContent = "";
  appendSummaryRow(releaseConfirmList, "Lot Number", lotLabel);
  appendSummaryRow(
    releaseConfirmList,
    "Quantity",
    `${formatMilli(toMilli(activeReleaseLot.quantity))} ${activeReleaseLot.unit || ""}`.trim()
  );
  appendSummaryRow(releaseConfirmList, "Quality Approval Ref", pendingReleaseRef);

  showReleaseStep("confirm");
});

releaseBackBtn.addEventListener("click", () => {
  hideAlert(releaseAlert);
  showReleaseStep("input");
  releaseRefInput.focus();
});

releaseConfirmBtn.addEventListener("click", async () => {
  if (!activeReleaseLot || !pendingReleaseRef) return;
  hideAlert(releaseAlert);

  const lotRef = activeReleaseLot;
  const approvalRef = pendingReleaseRef;

  releaseConfirmBtn.disabled = true;
  releaseBackBtn.disabled = true;
  releaseConfirmBtn.textContent = "Releasing...";

  try {
    const response = await fetch(
      `${API_BASE}/lots/${encodeURIComponent(lotRef.lot_id)}/release`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ quality_approval_ref: approvalRef }),
      }
    );
    const data = await parseJsonSafe(response);

    if (!response.ok) {
      const msg = extractErrorMessage(data, response.status);
      showAlert(releaseAlert, "danger", `HTTP ${response.status} — ${msg}`, true);
      return;
    }

    const statusText = data?.status ? ` Status is now "${data.status}".` : "";

    pendingReleaseAlertFocus = true;
    releaseModal.hide();

    const refresh = await loadLots({ clearAlert: false });
    if (refresh.ok) {
      showAlert(
        tableAlert,
        "success",
        `Lot ${lotRef.lot_number} released from hold with approval reference ${approvalRef}.${statusText}`,
        false
      );
    } else {
      showAlert(
        tableAlert,
        "warning",
        `Lot ${lotRef.lot_number} release succeeded on the server, but refreshing the table failed (${refresh.error}). Click Refresh to view updated rows.`,
        false
      );
    }
  } catch (err) {
    showAlert(
      releaseAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/release: ${err.message}. Confirm Flask is running.`,
      true
    );
  } finally {
    releaseConfirmBtn.disabled = false;
    releaseBackBtn.disabled = false;
    releaseConfirmBtn.textContent = "Confirm Release";
  }
});

releaseModalEl.addEventListener("shown.bs.modal", () => {
  if (!releaseStepInput.classList.contains("d-none")) {
    releaseRefInput.focus();
  }
});

releaseModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeReleaseTrigger;
  const focusAlert = pendingReleaseAlertFocus;

  activeReleaseLot = null;
  activeReleaseTrigger = null;
  pendingReleaseRef = "";
  pendingReleaseAlertFocus = false;
  releaseRefInput.value = "";
  updateReleaseRefCount();
  hideAlert(releaseAlert);
  showReleaseStep("input");

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideAlert(formAlert);

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const supplierId = document.getElementById("supplier-id").value.trim();
  const supplierLotNo = document.getElementById("supplier-lot-no").value.trim();
  const payload = {
    item_id: document.getElementById("item-id").value.trim(),
    supplier_id: supplierId || null,
    lot_number: document.getElementById("lot-number").value.trim(),
    quantity: Number(document.getElementById("quantity").value),
    unit: document.getElementById("unit").value.trim(),
    supplier_lot_no: supplierLotNo || null,
  };

  submitBtn.disabled = true;
  submitBtn.textContent = "Saving...";

  try {
    const response = await fetch(`${API_BASE}/lots`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await parseJsonSafe(response);

    if (!response.ok) {
      const msg = extractErrorMessage(data, response.status);
      showAlert(formAlert, "danger", `HTTP ${response.status} — ${msg}`, true);
      return;
    }

    const createdId = data?.lot_id ?? data?.lot?.lot_id ?? "(unknown)";
    form.reset();
    showAlert(
      formAlert,
      "success",
      `Lot created successfully (lot_id: ${createdId}, lot_number: ${payload.lot_number}).`,
      true
    );
    const refresh = await loadLots({ clearAlert: false });
    if (!refresh.ok) {
      showAlert(
        tableAlert,
        "warning",
        `Lot created, but refreshing the table failed (${refresh.error}). Click Refresh to view updated rows.`
      );
    }
  } catch (err) {
    showAlert(
      formAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots: ${err.message}. Start Flask with: flask --app api:create_app run --debug`,
      true
    );
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Create Lot";
  }
});

clearBtn.addEventListener("click", () => {
  hideAlert(formAlert);
});

refreshBtn.addEventListener("click", () => loadLots({ clearAlert: true }));
document.addEventListener("DOMContentLoaded", () => loadLots({ clearAlert: true }));
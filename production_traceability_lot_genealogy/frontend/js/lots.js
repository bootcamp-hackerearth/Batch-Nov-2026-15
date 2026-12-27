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

const splitModal =
  typeof bootstrap !== "undefined" && bootstrap.Modal
    ? new bootstrap.Modal(splitModalEl)
    : null;

let activeSplitLot = null;
let activeSplitTrigger = null;
let pendingSplitQuantities = [];
let pendingTableAlertFocus = false;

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
  el.className = "alert mfg-alert d-none";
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

  td.appendChild(splitBtn);
  row.appendChild(td);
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
  pendingTableAlertFocus = false;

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
  if (status === 422) return "Validation error: check field values and split quantity sum (R-01).";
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
    const li = document.createElement("li");
    li.className = "list-group-item d-flex justify-content-between";
    const nameSpan = document.createElement("span");
    nameSpan.textContent = `Child Part ${idx + 1}`;
    const qtySpan = document.createElement("strong");
    qtySpan.textContent = `${formatMilli(toMilli(qty))} ${unit}`.trim();
    li.appendChild(nameSpan);
    li.appendChild(qtySpan);
    splitConfirmList.appendChild(li);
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

    pendingTableAlertFocus = true;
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
  const focusAlert = pendingTableAlertFocus;

  activeSplitLot = null;
  activeSplitTrigger = null;
  pendingSplitQuantities = [];
  pendingTableAlertFocus = false;
  hideAlert(splitAlert);
  showSplitStep("input");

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
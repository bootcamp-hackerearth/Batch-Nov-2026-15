/* MFG-CP-03: Lot Management logic (S3-T06 list/create, S3-T09 split, S3-T12 hold) */

const MIN_QTY = 1;
const MAX_QTY = 999999999; // Fits NUMERIC(12,3) integer digits safely

const splitState = {
  lotId: "",
  lotNumber: "",
  unit: "KG",
  parentQty: 0,
};

const holdState = {
  lotId: "",
};

const releaseState = {
  lotId: "",
};

let splitPartCounter = 0;
let suppressResetClear = false;
let toastHideTimer = null;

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

  // Remove class + force reflow so the SVG checkmark animation replays every time
  toastEl.classList.remove("is-visible");
  void toastEl.offsetWidth;
  toastEl.setAttribute("aria-hidden", "false");
  toastEl.classList.add("is-visible");

  toastHideTimer = setTimeout(() => {
    hideSuccessToast();
  }, 2500);
}

function showSplitModalError(message) {
  const alertEl = document.getElementById("splitModalAlert");
  alertEl.className = "alert alert-danger py-2 small";
  alertEl.textContent = message;
}

function clearSplitModalError() {
  const alertEl = document.getElementById("splitModalAlert");
  alertEl.className = "alert alert-danger d-none py-2 small";
  alertEl.textContent = "";
}

function showHoldModalError(message) {
  const alertEl = document.getElementById("holdModalAlert");
  alertEl.className = "alert alert-danger py-2 small";
  alertEl.textContent = message;
}

function clearHoldModalError() {
  const alertEl = document.getElementById("holdModalAlert");
  alertEl.className = "alert alert-danger d-none py-2 small";
  alertEl.textContent = "";
}

function showReleaseModalError(message) {
  const alertEl = document.getElementById("releaseModalAlert");
  alertEl.className = "alert alert-danger py-2 small";
  alertEl.textContent = message;
}

function clearReleaseModalError() {
  const alertEl = document.getElementById("releaseModalAlert");
  alertEl.className = "alert alert-danger d-none py-2 small";
  alertEl.textContent = "";
}

function extractError(data, status) {
  if (data && typeof data === "object") {
    if (typeof data.error === "string" && data.error.trim()) return data.error;
    if (typeof data.message === "string" && data.message.trim()) return data.message;
  }
  return `Request failed with HTTP ${status}.`;
}

/**
 * Accepts digits only and enforces an integer between 1 and 999,999,999.
 * Rejects 0, negatives, decimals, "1e3", "NaN", "Infinity", letters, and blanks.
 */
function parseWholePositiveInt(raw) {
  const trimmed = String(raw ?? "").trim();
  if (!/^\d+$/.test(trimmed)) return null;
  const num = Number(trimmed);
  if (!Number.isSafeInteger(num) || num < MIN_QTY || num > MAX_QTY) return null;
  return num;
}

/**
 * Blocks "-", "+", ".", ",", "e", "E", and letters during typing/pasting
 * so quantity inputs stay clean whole numbers starting at 1.
 */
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
    const parsed = parseWholePositiveInt(pasted);
    if (parsed === null) {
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
      input.setCustomValidity("Enter a whole number between 1 and 999,999,999 (no 0, negatives, decimals, or letters).");
    } else {
      input.setCustomValidity("");
    }

    if (typeof onAfterChange === "function") onAfterChange();
  });
}

function formatQuantity(qty, unit) {
  const num = Number(qty);
  let qtyText = String(qty ?? "");
  if (Number.isFinite(num)) {
    qtyText = Number.isInteger(num) ? String(num) : num.toFixed(3);
  }
  return unit ? `${qtyText} ${unit}` : qtyText;
}

function buildStatusBadge(status) {
  const clean = String(status || "unknown").toLowerCase();
  const allowed = new Set(["available", "hold", "released", "consumed", "depleted"]);
  const badgeClass = allowed.has(clean) ? `status-${clean}` : "text-bg-secondary";

  const badge = document.createElement("span");
  badge.className = `status-badge ${badgeClass}`;
  badge.textContent = clean;
  return badge;
}

function updateSummaryCards(lots, totalCount) {
  let available = 0;
  let released = 0;
  let hold = 0;
  let depleted = 0;
  let consumed = 0;

  for (const lot of lots) {
    const s = String(lot.status || "").toLowerCase();
    if (s === "available") available += 1;
    else if (s === "released") released += 1;
    else if (s === "hold") hold += 1;
    else if (s === "depleted") depleted += 1;
    else if (s === "consumed") consumed += 1;
  }

  document.getElementById("statTotal").textContent = String(totalCount ?? lots.length);
  document.getElementById("statReady").textContent = String(available + released);
  document.getElementById("statReadySub").textContent = `${available} available · ${released} released`;
  document.getElementById("statHold").textContent = String(hold);
  document.getElementById("statClosed").textContent = String(depleted + consumed);
  document.getElementById("statClosedSub").textContent = `${depleted} depleted · ${consumed} consumed`;
}

function renderMessageRow(text, isError = false) {
  const tbody = document.getElementById("lotsTableBody");
  tbody.innerHTML = "";

  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 7;
  td.className = isError
    ? "text-center text-danger py-4"
    : "text-center text-muted-custom py-4";
  td.textContent = text;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function renderLots(lots, totalCount, highlightLotId = "") {
  const tbody = document.getElementById("lotsTableBody");
  const countBadge = document.getElementById("lotsCount");

  countBadge.textContent = String(totalCount ?? lots.length);
  updateSummaryCards(lots, totalCount);
  tbody.innerHTML = "";

  if (lots.length === 0) {
    renderMessageRow("No lots found yet. Use the form above to receive your first lot.");
    return;
  }

  for (const lot of lots) {
    const tr = document.createElement("tr");
    if (highlightLotId && lot.lot_id === highlightLotId) {
      tr.classList.add("row-flash");
    }

    const statusClean = String(lot.status || "").toLowerCase();
    const qtyNum = Number(lot.quantity);
    const isWholeParent = Number.isFinite(qtyNum) && Number.isInteger(qtyNum);
    const isUsableStatus = statusClean === "available" || statusClean === "released";
    const canSplit = isUsableStatus && isWholeParent && qtyNum >= 2;
    const canHold = isUsableStatus;
    const canRelease = statusClean === "hold";

    // 1. Lot ID
    const tdId = document.createElement("td");
    tdId.className = "fw-semibold text-break";
    tdId.textContent = lot.lot_id || "-";
    tr.appendChild(tdId);

    // 2. Item ID
    const tdItem = document.createElement("td");
    tdItem.textContent = lot.item_id || "-";
    tr.appendChild(tdItem);

    // 3. Lot Number
    const tdNumber = document.createElement("td");
    tdNumber.textContent = lot.lot_number || "-";
    tr.appendChild(tdNumber);

    // 4. Quantity + Unit
    const tdQty = document.createElement("td");
    tdQty.className = "text-end font-monospace fw-semibold";
    tdQty.textContent = formatQuantity(lot.quantity, lot.unit);
    tr.appendChild(tdQty);

    // 5. Supplier (+ optional ref)
    const tdSupplier = document.createElement("td");
    tdSupplier.textContent = lot.supplier_id || "-";
    if (lot.supplier_lot_no) {
      const sub = document.createElement("div");
      sub.className = "small text-muted-custom";
      sub.textContent = `Ref: ${lot.supplier_lot_no}`;
      tdSupplier.appendChild(sub);
    }
    tr.appendChild(tdSupplier);

    // 6. Status badge
    const tdStatus = document.createElement("td");
    tdStatus.appendChild(buildStatusBadge(lot.status));
    tr.appendChild(tdStatus);

    // 7. Actions
    const tdActions = document.createElement("td");
    const btnGroup = document.createElement("div");
    btnGroup.className = "d-flex flex-wrap gap-1";

    const splitBtn = document.createElement("button");
    splitBtn.type = "button";
    splitBtn.className = "btn btn-sm btn-outline-primary";
    splitBtn.textContent = "Split";
    splitBtn.setAttribute("aria-label", `Split lot ${lot.lot_id}`);
    splitBtn.disabled = !canSplit;
    if (canSplit) {
      splitBtn.addEventListener("click", () => openSplitModal(lot));
    } else if (!isUsableStatus) {
      splitBtn.title = `Cannot split a lot with status "${statusClean || "unknown"}".`;
    } else if (!isWholeParent) {
      splitBtn.title = "Fractional lot quantity must be split via the API.";
    } else {
      splitBtn.title = "Need at least 2 whole units to split into parts of 1 or more (R-01).";
    }
    btnGroup.appendChild(splitBtn);

    const holdBtn = document.createElement("button");
    holdBtn.type = "button";
    holdBtn.className = "btn btn-sm btn-outline-danger";
    holdBtn.textContent = "Hold";
    holdBtn.setAttribute("aria-label", `Place lot ${lot.lot_id} on hold`);
    holdBtn.disabled = !canHold;
    if (canHold) {
      holdBtn.addEventListener("click", () => openHoldModal(lot));
    } else if (statusClean === "hold") {
      holdBtn.title = "Lot is already on hold.";
    } else if (statusClean === "consumed" || statusClean === "depleted") {
      holdBtn.title = `Cannot hold a ${statusClean} lot.`;
    } else {
      holdBtn.title = `Cannot hold a lot with status "${statusClean || "unknown"}".`;
    }
    btnGroup.appendChild(holdBtn);

    const releaseBtn = document.createElement("button");
    releaseBtn.type = "button";
    releaseBtn.className = "btn btn-sm btn-outline-release";
    releaseBtn.textContent = "Release";
    releaseBtn.setAttribute("aria-label", `Release lot ${lot.lot_id} from hold`);
    releaseBtn.disabled = !canRelease;
    if (canRelease) {
      releaseBtn.addEventListener("click", () => openReleaseModal(lot));
    } else if (statusClean === "released") {
      releaseBtn.title = "Lot is already released.";
    } else if (statusClean === "consumed" || statusClean === "depleted") {
      releaseBtn.title = `Cannot release a ${statusClean} lot.`;
    } else {
      releaseBtn.title = "Only lots on hold can be released (F-08).";
    }
    btnGroup.appendChild(releaseBtn);

    tdActions.appendChild(btnGroup);
    tr.appendChild(tdActions);

    tbody.appendChild(tr);
  }
}

async function loadLots(highlightLotId = "") {
  const refreshBtn = document.getElementById("refreshLotsBtn");
  refreshBtn.disabled = true;

  const res = await apiRequest("/lots");
  refreshBtn.disabled = false;

  if (!res.ok) {
    const msg = extractError(res.data, res.status);
    renderMessageRow(msg, true);
    showStatus(msg, "danger");
    return;
  }

  const lots = Array.isArray(res.data?.lots) ? res.data.lots : [];
  const totalCount = res.data?.count ?? lots.length;
  renderLots(lots, totalCount, highlightLotId);
}

async function handleCreateLot(event) {
  event.preventDefault();
  clearStatus();

  const form = event.currentTarget;
  const qtyInput = document.getElementById("quantity");
  const qty = parseWholePositiveInt(qtyInput.value);

  if (qty === null) {
    qtyInput.setCustomValidity("Enter a whole number between 1 and 999,999,999 (no 0, negatives, decimals, or letters).");
    form.reportValidity();
    showStatus("Quantity must be a whole number starting from 1 (no 0, negatives, decimals, or letters).", "danger");
    return;
  }
  qtyInput.setCustomValidity("");

  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const lotId = document.getElementById("lotId").value.trim();
  const itemId = document.getElementById("itemId").value.trim();
  const lotNumber = document.getElementById("lotNumber").value.trim();
  const unit = document.getElementById("unit").value;
  const supplierId = document.getElementById("supplierId").value.trim();
  const supplierLotNo = document.getElementById("supplierLotNo").value.trim();
  const status = document.getElementById("status").value;

  const payload = {
    item_id: itemId,
    lot_number: lotNumber,
    quantity: qty,
    unit,
    supplier_id: supplierId,
    status,
  };

  if (lotId) payload.lot_id = lotId;
  if (supplierLotNo) payload.supplier_lot_no = supplierLotNo;

  const submitBtn = document.getElementById("createLotBtn");
  submitBtn.disabled = true;

  try {
    const res = await apiRequest("/lots", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showStatus(prefix + extractError(res.data, res.status), "danger");
      return;
    }

    const createdId = res.data?.lot_id || payload.lot_id || "";
    const displayId = createdId || "(generated ID)";

    // Reset form without triggering clearStatus() via the reset listener
    suppressResetClear = true;
    form.reset();
    suppressResetClear = false;
    qtyInput.setCustomValidity("");
    document.getElementById("unit").value = "KG";
    document.getElementById("status").value = "available";

    showStatus(`Lot added successfully: ${displayId} (${qty} ${unit})`, "success");
    showSuccessToast("Lot Added", `${displayId} · ${qty} ${unit}`);
    await loadLots(createdId);
  } finally {
    submitBtn.disabled = false;
  }
}

/* ---------- S3-T09: Split Lot modal helpers ---------- */

function updateSplitPartLabelsAndButtons() {
  const rows = document.querySelectorAll("#splitPartsContainer .split-part-row");
  rows.forEach((row, index) => {
    const partNum = index + 1;
    const label = row.querySelector("label");
    const input = row.querySelector("input");
    const removeBtn = row.querySelector("button");

    label.textContent = `Part ${partNum} (${splitState.unit})`;
    input.placeholder = partNum === 1 ? "e.g. 60" : partNum === 2 ? "e.g. 40" : "e.g. 10";
    removeBtn.disabled = rows.length <= 2;
    removeBtn.setAttribute("aria-label", `Remove part ${partNum}`);
  });
}

function updateSplitSumPreview() {
  const previewEl = document.getElementById("splitSumPreview");
  const inputs = document.querySelectorAll("#splitPartsContainer input");

  let entered = 0;
  let allValid = inputs.length >= 2;

  for (const input of inputs) {
    const val = parseWholePositiveInt(input.value);
    if (val === null) {
      allValid = false;
    } else {
      entered += val;
    }
  }

  const parent = splitState.parentQty;
  const diff = entered - parent;

  if (!allValid) {
    previewEl.className = "small fw-semibold text-muted-custom";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit}`;
    return;
  }

  if (diff === 0) {
    previewEl.className = "small fw-semibold text-success";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit} (Exact match)`;
  } else {
    const sign = diff > 0 ? "+" : "";
    previewEl.className = "small fw-semibold text-danger";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit} (Diff: ${sign}${diff})`;
  }
}

function addSplitPartRow(initialValue = "") {
  splitPartCounter += 1;
  const inputId = `splitPartQty_${splitPartCounter}`;
  const container = document.getElementById("splitPartsContainer");

  const row = document.createElement("div");
  row.className = "split-part-row row g-2 align-items-center";

  const labelCol = document.createElement("div");
  labelCol.className = "col-4";
  const label = document.createElement("label");
  label.className = "col-form-label small fw-medium";
  label.htmlFor = inputId;
  labelCol.appendChild(label);

  const inputCol = document.createElement("div");
  inputCol.className = "col-5";
  const input = document.createElement("input");
  input.type = "number";
  input.className = "form-control form-control-sm";
  input.id = inputId;
  input.required = true;
  input.min = String(MIN_QTY);
  input.max = String(MAX_QTY);
  input.step = "1";
  input.inputMode = "numeric";
  input.value = initialValue;
  attachWholeNumberGuards(
    input,
    () => {
      clearSplitModalError();
      updateSplitSumPreview();
    },
    (msg) => showSplitModalError(msg)
  );
  inputCol.appendChild(input);

  const btnCol = document.createElement("div");
  btnCol.className = "col-3 text-end";
  const removeBtn = document.createElement("button");
  removeBtn.type = "button";
  removeBtn.className = "btn btn-sm btn-outline-secondary";
  removeBtn.textContent = "Remove";
  removeBtn.addEventListener("click", () => {
    const totalRows = container.querySelectorAll(".split-part-row").length;
    if (totalRows <= 2) return;
    row.remove();
    updateSplitPartLabelsAndButtons();
    updateSplitSumPreview();
  });
  btnCol.appendChild(removeBtn);

  row.appendChild(labelCol);
  row.appendChild(inputCol);
  row.appendChild(btnCol);
  container.appendChild(row);

  updateSplitPartLabelsAndButtons();
  updateSplitSumPreview();
}

function openSplitModal(lot) {
  clearStatus();
  clearSplitModalError();

  splitState.lotId = lot.lot_id;
  splitState.lotNumber = lot.lot_number || lot.lot_id;
  splitState.unit = lot.unit || "KG";
  splitState.parentQty = Number(lot.quantity);

  document.getElementById("splitParentLotId").value = lot.lot_id;
  document.getElementById("splitParentInfo").textContent =
    `Parent: ${lot.lot_id} (${splitState.lotNumber}) — ${formatQuantity(lot.quantity, splitState.unit)}`;

  const container = document.getElementById("splitPartsContainer");
  container.innerHTML = "";
  splitPartCounter = 0;

  addSplitPartRow();
  addSplitPartRow();

  const modalEl = document.getElementById("splitLotModal");
  bootstrap.Modal.getOrCreateInstance(modalEl).show();
}

async function handleSplitLotSubmit(event) {
  event.preventDefault();
  clearSplitModalError();

  const form = event.currentTarget;
  const inputs = document.querySelectorAll("#splitPartsContainer input");
  if (inputs.length < 2) {
    showSplitModalError("A split requires at least 2 parts (R-01).");
    return;
  }

  const parts = [];
  let sum = 0;

  for (let i = 0; i < inputs.length; i += 1) {
    const val = parseWholePositiveInt(inputs[i].value);
    if (val === null) {
      inputs[i].setCustomValidity("Enter a whole number starting from 1.");
      form.reportValidity();
      showSplitModalError(`Part ${i + 1} must be a whole number starting from 1 (no 0, negatives, decimals, or letters).`);
      return;
    }
    inputs[i].setCustomValidity("");
    sum += val;
    parts.push({ quantity: val });
  }

  if (sum !== splitState.parentQty) {
    showSplitModalError(
      `Split sum (${sum} ${splitState.unit}) must equal parent quantity (${splitState.parentQty} ${splitState.unit}) exactly (R-01).`
    );
    return;
  }

  const parentLotId = splitState.lotId;
  const confirmBtn = document.getElementById("confirmSplitBtn");
  confirmBtn.disabled = true;

  try {
    const res = await apiRequest(`/lots/${encodeURIComponent(parentLotId)}/split`, {
      method: "POST",
      body: JSON.stringify({ parts }),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showSplitModalError(prefix + extractError(res.data, res.status));
      return;
    }

    const modalEl = document.getElementById("splitLotModal");
    bootstrap.Modal.getOrCreateInstance(modalEl).hide();

    let message = `Lot ${parentLotId} split successfully.`;
    if (Array.isArray(res.data?.child_lot_ids) && res.data.child_lot_ids.length > 0) {
      message = `Lot ${parentLotId} split into: ${res.data.child_lot_ids.join(", ")}`;
    } else if (Array.isArray(res.data?.child_lots) && res.data.child_lots.length > 0) {
      const ids = res.data.child_lots
        .map((child) => child.lot_id || child.lot_number || "")
        .filter(Boolean);
      if (ids.length > 0) {
        message = `Lot ${parentLotId} split into: ${ids.join(", ")}`;
      }
    }

    showStatus(message, "success");
    showSuccessToast("Lot Split", `${parentLotId} -> ${parts.length} child lots`);
    await loadLots(parentLotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

/* ---------- S3-T12: Hold Lot modal helpers ---------- */

function openHoldModal(lot) {
  clearStatus();
  clearHoldModalError();

  holdState.lotId = lot.lot_id;
  document.getElementById("holdLotId").value = lot.lot_id;
  document.getElementById("holdLotInfo").textContent =
    `Lot: ${lot.lot_id} (${lot.lot_number || lot.lot_id}) — ` +
    `${formatQuantity(lot.quantity, lot.unit)} [${lot.status || "unknown"}]`;
  document.getElementById("holdReason").value = "";

  const modalEl = document.getElementById("holdLotModal");
  bootstrap.Modal.getOrCreateInstance(modalEl).show();
}

async function handleHoldLotSubmit(event) {
  event.preventDefault();
  clearHoldModalError();

  const form = event.currentTarget;
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const reason = document.getElementById("holdReason").value.trim();
  if (reason.length < 3) {
    showHoldModalError("Please enter a hold reason (at least 3 characters).");
    return;
  }

  const lotId = holdState.lotId;
  const confirmBtn = document.getElementById("confirmHoldBtn");
  confirmBtn.disabled = true;

  try {
    const res = await apiRequest(`/lots/${encodeURIComponent(lotId)}/hold`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showHoldModalError(prefix + extractError(res.data, res.status));
      return;
    }

    const modalEl = document.getElementById("holdLotModal");
    bootstrap.Modal.getOrCreateInstance(modalEl).hide();

    const newStatus = res.data?.status || "hold";
    showStatus(`Lot ${lotId} status updated to "${newStatus}". Reason: ${reason}`, "success");
    showSuccessToast("Lot Placed on Hold", lotId);
    await loadLots(lotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

/* ---------- S3-T15: Release Lot modal helpers ---------- */

function openReleaseModal(lot) {
  clearStatus();
  clearReleaseModalError();

  releaseState.lotId = lot.lot_id;
  document.getElementById("releaseLotId").value = lot.lot_id;
  document.getElementById("releaseLotInfo").textContent =
    `Lot: ${lot.lot_id} (${lot.lot_number || lot.lot_id}) — ` +
    `${formatQuantity(lot.quantity, lot.unit)} [${lot.status || "unknown"}]`;
  document.getElementById("qaApprovalRef").value = "";

  const modalEl = document.getElementById("releaseLotModal");
  bootstrap.Modal.getOrCreateInstance(modalEl).show();
}

async function handleReleaseLotSubmit(event) {
  event.preventDefault();
  clearReleaseModalError();

  const form = event.currentTarget;
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const qaRef = document.getElementById("qaApprovalRef").value.trim();
  if (qaRef.length < 3) {
    showReleaseModalError("Please enter a QA approval reference (at least 3 characters).");
    return;
  }

  const lotId = releaseState.lotId;
  const confirmBtn = document.getElementById("confirmReleaseBtn");
  confirmBtn.disabled = true;

  try {
    const res = await apiRequest(`/lots/${encodeURIComponent(lotId)}/release`, {
      method: "POST",
      body: JSON.stringify({ qa_approval_ref: qaRef }),
    });

    if (!res.ok) {
      const prefix = res.status ? `Error (${res.status}): ` : "";
      showReleaseModalError(prefix + extractError(res.data, res.status));
      return;
    }

    const modalEl = document.getElementById("releaseLotModal");
    bootstrap.Modal.getOrCreateInstance(modalEl).hide();

    const newStatus = res.data?.status || "released";
    showStatus(`Lot ${lotId} released with status "${newStatus}". QA Ref: ${qaRef}`, "success");
    showSuccessToast("Lot Released", `${lotId} · ${qaRef}`);
    await loadLots(lotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const createForm = document.getElementById("createLotForm");
  const qtyInput = document.getElementById("quantity");

  attachWholeNumberGuards(
    qtyInput,
    clearStatus,
    (msg) => showStatus(msg, "danger")
  );

  createForm.addEventListener("submit", handleCreateLot);
  createForm.addEventListener("reset", () => {
    qtyInput.setCustomValidity("");
    if (!suppressResetClear) {
      clearStatus();
    }
  });

  document.getElementById("refreshLotsBtn").addEventListener("click", () => {
    clearStatus();
    loadLots();
  });

  const toastCloseBtn = document.getElementById("successToastClose");
  if (toastCloseBtn) {
    toastCloseBtn.addEventListener("click", hideSuccessToast);
  }

  document.getElementById("addSplitPartBtn").addEventListener("click", () => addSplitPartRow());
  document.getElementById("splitLotForm").addEventListener("submit", handleSplitLotSubmit);
  document.getElementById("splitLotModal").addEventListener("shown.bs.modal", () => {
    const firstInput = document.querySelector("#splitPartsContainer input");
    if (firstInput) firstInput.focus();
  });

  document.getElementById("releaseLotForm").addEventListener("submit", handleReleaseLotSubmit);
  document.getElementById("qaApprovalRef").addEventListener("input", clearReleaseModalError);
  document.getElementById("releaseLotModal").addEventListener("shown.bs.modal", () => {
    document.getElementById("qaApprovalRef").focus();
  });

  document.getElementById("holdLotForm").addEventListener("submit", handleHoldLotSubmit);
  document.getElementById("holdReason").addEventListener("input", clearHoldModalError);
  document.getElementById("holdLotModal").addEventListener("shown.bs.modal", () => {
    document.getElementById("holdReason").focus();
  });

  loadLots();
});
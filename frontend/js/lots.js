/* MFG-CP-03: Lot Management logic
   Covers S3-T06 (list/create), S3-T09 (split), S3-T12 (hold), S3-T15 (release),
   status sub-label, hold/release reason popover, search/filter/sort, and dark/light theme.
   NOTE: Optional Delete UI + API live separately in traceability/api/blueprints/dev_lot_delete.py. */

const MIN_QTY = 1;
const MAX_QTY = 999999999; // Fits NUMERIC(12,3) integer digits safely
const THEME_KEY = "mfg_cp03_theme";
const NOTES_KEY = "mfg_cp03_lot_notes_v1";

let allLots = [];
let splitPartCounter = 0;
let suppressResetClear = false;
let toastHideTimer = null;

const splitState = { lotId: "", lotNumber: "", unit: "KG", parentQty: 0 };
const holdState = { lotId: "" };
const releaseState = { lotId: "" };

const popoverState = {
  pinned: false,
  anchorEl: null,
  lotId: "",
  hideTimer: null,
};

/* ---------- Theme Switcher (Light / Dark) ---------- */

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

/* ---------- Local Notes Store (fallback until GET /lots returns reasons) ---------- */

function readNotesStore() {
  try {
    const raw = localStorage.getItem(NOTES_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

function writeNotesStore(store) {
  try {
    localStorage.setItem(NOTES_KEY, JSON.stringify(store));
  } catch {
    /* ignore storage quota errors */
  }
}

function saveHoldNote(lotId, reason) {
  const store = readNotesStore();
  store[lotId] = {
    ...(store[lotId] || {}),
    hold: { reason, at: new Date().toISOString() },
  };
  writeNotesStore(store);
}

function saveReleaseNote(lotId, qaRef, reason) {
  const store = readNotesStore();
  store[lotId] = {
    ...(store[lotId] || {}),
    release: { qa_ref: qaRef, reason: reason || "", at: new Date().toISOString() },
  };
  writeNotesStore(store);
}

function getEffectiveNotes(lot) {
  const local = readNotesStore()[lot.lot_id] || {};
  const apiHoldReason =
    lot.hold_reason ||
    (Array.isArray(lot.holds) && lot.holds[0]?.reason) ||
    "";
  const apiHoldAt =
    lot.held_at ||
    lot.hold_at ||
    (Array.isArray(lot.holds) && lot.holds[0]?.created_at) ||
    "";
  const apiQaRef = lot.qa_approval_ref || "";
  const apiReleaseReason = lot.release_reason || "";
  const apiReleaseAt = lot.released_at || "";

  const hold = apiHoldReason
    ? { reason: apiHoldReason, at: apiHoldAt, source: "API" }
    : local.hold
      ? { ...local.hold, source: "Local" }
      : null;

  const release = apiQaRef || apiReleaseReason
    ? { qa_ref: apiQaRef, reason: apiReleaseReason, at: apiReleaseAt, source: "API" }
    : local.release
      ? { ...local.release, source: "Local" }
      : null;

  return { hold, release };
}

function formatShortTime(iso) {
  if (!iso) return "";
  const dt = new Date(iso);
  if (Number.isNaN(dt.getTime())) return String(iso);
  return dt.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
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

function showModalError(id, message) {
  const el = document.getElementById(id);
  el.className = "alert alert-danger py-2 small";
  el.textContent = message;
}

function clearModalError(id) {
  const el = document.getElementById(id);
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

function extractError(data, status) {
  if (data && typeof data === "object") {
    if (typeof data.error === "string" && data.error.trim()) return data.error;
    if (typeof data.message === "string" && data.message.trim()) return data.message;
  }
  return `Request failed with HTTP ${status}.`;
}

/* ---------- Strict Whole-Number Guards (>= 1) ---------- */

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

/* ---------- Hover Preview + Click-to-Pin Reason Popover ---------- */

function closeReasonPopover() {
  const pop = document.getElementById("reasonPopover");
  if (!pop) return;
  if (popoverState.hideTimer) {
    clearTimeout(popoverState.hideTimer);
    popoverState.hideTimer = null;
  }
  popoverState.pinned = false;
  popoverState.anchorEl = null;
  popoverState.lotId = "";
  pop.classList.remove("is-open", "is-pinned");
  pop.setAttribute("aria-hidden", "true");
}

function schedulePopoverHide() {
  if (popoverState.pinned) return;
  if (popoverState.hideTimer) clearTimeout(popoverState.hideTimer);
  popoverState.hideTimer = setTimeout(() => {
    if (!popoverState.pinned) closeReasonPopover();
  }, 180);
}

function positionPopover(anchorEl) {
  const pop = document.getElementById("reasonPopover");
  const rect = anchorEl.getBoundingClientRect();
  const popW = pop.offsetWidth || 360;
  const popH = pop.offsetHeight || 160;
  const margin = 12;

  let left = rect.left;
  if (left + popW > window.innerWidth - margin) {
    left = window.innerWidth - popW - margin;
  }
  if (left < margin) left = margin;

  let top = rect.bottom + 8;
  if (top + popH > window.innerHeight - margin) {
    top = Math.max(margin, rect.top - popH - 8);
  }

  pop.style.left = `${left}px`;
  pop.style.top = `${top}px`;
}

function appendReasonEntry(container, labelText, bodyText, timeIso, sourceLabel = "") {
  const wrap = document.createElement("div");
  wrap.className = "reason-entry";

  const lbl = document.createElement("div");
  lbl.className = "reason-entry-label";
  lbl.textContent = sourceLabel ? `${labelText} (${sourceLabel})` : labelText;
  wrap.appendChild(lbl);

  const p = document.createElement("p");
  p.className = "reason-entry-text";
  p.textContent = bodyText;
  wrap.appendChild(p);

  if (timeIso) {
    const t = document.createElement("div");
    t.className = "reason-entry-time";
    t.textContent = formatShortTime(timeIso);
    wrap.appendChild(t);
  }

  container.appendChild(wrap);
}

function openReasonPopover(lot, anchorEl, pin = false) {
  const pop = document.getElementById("reasonPopover");
  if (!pop) return;

  if (popoverState.hideTimer) {
    clearTimeout(popoverState.hideTimer);
    popoverState.hideTimer = null;
  }
  if (popoverState.pinned && !pin && popoverState.lotId !== lot.lot_id) {
    return;
  }

  const notes = getEffectiveNotes(lot);
  const statusClean = String(lot.status || "").toLowerCase();
  document.getElementById("reasonPopoverTitle").textContent = `${lot.lot_id} · Notes`;
  document.getElementById("reasonPopoverBadge").textContent = pin ? "Pinned" : "Preview";
  const bodyEl = document.getElementById("reasonPopoverBody");
  bodyEl.innerHTML = "";

  if (statusClean === "hold") {
    if (notes.hold) {
      appendReasonEntry(bodyEl, "Hold Reason", notes.hold.reason, notes.hold.at, notes.hold.source);
    } else {
      appendReasonEntry(
        bodyEl,
        "Hold Reason",
        "No hold reason saved for this earlier hold yet. Re-holding through this UI stores and displays it.",
        ""
      );
    }
    if (notes.release) {
      const relTxt = notes.release.reason
        ? `Ref: ${notes.release.qa_ref || "-"} — ${notes.release.reason}`
        : `QA Ref: ${notes.release.qa_ref || "-"}`;
      appendReasonEntry(bodyEl, "Previous Release", relTxt, notes.release.at, notes.release.source);
    }
  } else if (statusClean === "released") {
    if (notes.release) {
      const relTxt = notes.release.reason
        ? `QA Ref: ${notes.release.qa_ref || "-"}\nNote: ${notes.release.reason}`
        : `QA Approval Ref: ${notes.release.qa_ref || "-"}`;
      appendReasonEntry(bodyEl, "Release Details", relTxt, notes.release.at, notes.release.source);
    } else {
      appendReasonEntry(
        bodyEl,
        "Release Details",
        "No QA ref saved for this earlier release yet. Releases submitted through this UI store and display it.",
        ""
      );
    }
    if (notes.hold) {
      appendReasonEntry(bodyEl, "Prior Hold Reason", notes.hold.reason, notes.hold.at, notes.hold.source);
    }
  } else {
    if (notes.hold) {
      appendReasonEntry(bodyEl, "Last Hold Reason", notes.hold.reason, notes.hold.at, notes.hold.source);
    }
    if (notes.release) {
      const relTxt = notes.release.reason
        ? `QA Ref: ${notes.release.qa_ref || "-"}\nNote: ${notes.release.reason}`
        : `QA Ref: ${notes.release.qa_ref || "-"}`;
      appendReasonEntry(bodyEl, "Last Release", relTxt, notes.release.at, notes.release.source);
    }
  }

  popoverState.anchorEl = anchorEl;
  popoverState.lotId = lot.lot_id;
  popoverState.pinned = pin;
  pop.classList.toggle("is-pinned", pin);
  pop.classList.add("is-open");
  pop.setAttribute("aria-hidden", "false");
  positionPopover(anchorEl);
}

/* ---------- KPI Summary, Filter & Sort ---------- */

function updateSummaryCards(lots) {
  let availableDirect = 0;
  let released = 0;
  let hold = 0;
  let depleted = 0;
  let consumed = 0;

  for (const lot of lots) {
    const s = String(lot.status || "").toLowerCase();
    if (s === "available") availableDirect += 1;
    else if (s === "released") released += 1;
    else if (s === "hold") hold += 1;
    else if (s === "depleted") depleted += 1;
    else if (s === "consumed") consumed += 1;
  }

  document.getElementById("statTotal").textContent = String(lots.length);
  document.getElementById("statReady").textContent = String(availableDirect + released);
  document.getElementById("statReadySub").textContent = `${availableDirect} direct · ${released} released`;
  document.getElementById("statHold").textContent = String(hold);
  document.getElementById("statClosed").textContent = String(depleted + consumed);
  document.getElementById("statClosedSub").textContent = `${depleted} depleted · ${consumed} consumed`;
}

function getFilteredSortedLots() {
  const query = (document.getElementById("lotSearchInput").value || "").trim().toLowerCase();
  const statusFilter = document.getElementById("statusFilterSelect").value;
  const sortMode = document.getElementById("sortOrderSelect").value;

  const filtered = allLots.filter((lot) => {
    const s = String(lot.status || "").toLowerCase();
    if (statusFilter === "available_group") {
      if (s !== "available" && s !== "released") return false;
    } else if (statusFilter !== "all" && s !== statusFilter) {
      return false;
    }

    if (!query) return true;
    const hay = [
      lot.lot_id,
      lot.item_id,
      lot.lot_number,
      lot.supplier_id,
      lot.supplier_lot_no,
      s,
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase();
    return hay.includes(query);
  });

  const statusRank = { hold: 1, available: 2, released: 3, consumed: 4, depleted: 5 };
  const ts = (lot) => {
    const parsed = Date.parse(lot.received_at || "");
    return Number.isNaN(parsed) ? 0 : parsed;
  };

  filtered.sort((a, b) => {
    switch (sortMode) {
      case "oldest":
        return ts(a) - ts(b) || String(a.lot_id).localeCompare(String(b.lot_id));
      case "id_asc":
        return String(a.lot_id).localeCompare(String(b.lot_id));
      case "id_desc":
        return String(b.lot_id).localeCompare(String(a.lot_id));
      case "qty_desc":
        return (Number(b.quantity) || 0) - (Number(a.quantity) || 0);
      case "qty_asc":
        return (Number(a.quantity) || 0) - (Number(b.quantity) || 0);
      case "status": {
        const ra = statusRank[String(a.status || "").toLowerCase()] || 99;
        const rb = statusRank[String(b.status || "").toLowerCase()] || 99;
        return ra - rb || ts(b) - ts(a);
      }
      case "newest":
      default:
        return ts(b) - ts(a) || String(b.lot_id).localeCompare(String(a.lot_id));
    }
  });

  return filtered;
}

/* ---------- Table Rendering ---------- */

function renderMessageRow(text, isError = false) {
  const tbody = document.getElementById("lotsTableBody");
  tbody.innerHTML = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 7;
  td.className = isError
    ? "text-center text-danger py-5"
    : "text-center text-muted-custom py-5";
  td.textContent = text;
  tr.appendChild(td);
  tbody.appendChild(tr);
}

function buildStatusCell(lot) {
  const td = document.createElement("td");
  const stack = document.createElement("div");
  stack.className = "status-stack";

  const statusClean = String(lot.status || "unknown").toLowerCase();
  const row = document.createElement("div");
  row.className = "status-row";

  const badge = document.createElement("span");
  if (statusClean === "released") {
    badge.className = "status-badge status-available";
    badge.textContent = "available";
  } else {
    const allowed = new Set(["available", "hold", "consumed", "depleted"]);
    badge.className = `status-badge ${allowed.has(statusClean) ? `status-${statusClean}` : "text-bg-secondary"}`;
    badge.textContent = statusClean;
  }
  row.appendChild(badge);

  const notes = getEffectiveNotes(lot);
  const showReasonBtn =
    statusClean === "hold" ||
    statusClean === "released" ||
    Boolean(notes.hold || notes.release);

  if (showReasonBtn) {
    const rBtn = document.createElement("button");
    rBtn.type = "button";
    rBtn.className =
      statusClean === "hold"
        ? "btn-reason btn-reason-hold"
        : statusClean === "released"
          ? "btn-reason btn-reason-release"
          : "btn-reason btn-reason-note";
    rBtn.textContent =
      statusClean === "hold"
        ? "Reason"
        : statusClean === "released"
          ? "QA Ref"
          : "Notes";
    rBtn.setAttribute("aria-label", `Inspect ${rBtn.textContent.toLowerCase()} for lot ${lot.lot_id}`);

    rBtn.addEventListener("mouseenter", () => openReasonPopover(lot, rBtn, false));
    rBtn.addEventListener("focus", () => openReasonPopover(lot, rBtn, false));
    rBtn.addEventListener("mouseleave", schedulePopoverHide);
    rBtn.addEventListener("blur", () => {
      if (!popoverState.pinned) schedulePopoverHide();
    });
    rBtn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      if (popoverState.pinned && popoverState.lotId === lot.lot_id) {
        closeReasonPopover();
      } else {
        openReasonPopover(lot, rBtn, true);
      }
    });

    row.appendChild(rBtn);
  }

  stack.appendChild(row);

  if (statusClean === "released") {
    const sub = document.createElement("span");
    sub.className = "status-sublabel";
    sub.textContent = "released";
    stack.appendChild(sub);
  }

  td.appendChild(stack);
  return td;
}

function renderFilteredTable(highlightLotId = "") {
  const tbody = document.getElementById("lotsTableBody");
  const countBadge = document.getElementById("lotsCount");

  updateSummaryCards(allLots);
  const shown = getFilteredSortedLots();

  countBadge.textContent =
    shown.length === allLots.length
      ? String(allLots.length)
      : `${shown.length} / ${allLots.length}`;

  tbody.innerHTML = "";

  if (allLots.length === 0) {
    renderMessageRow("No lots found yet. Use Receive New Lot above to add your first lot.");
    return;
  }

  if (shown.length === 0) {
    renderMessageRow("No lots match the current search or status filter.");
    return;
  }

  for (const lot of shown) {
    const tr = document.createElement("tr");
    tr.dataset.lotId = lot.lot_id || "";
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

    const tdId = document.createElement("td");
    tdId.className = "lot-id-cell text-break";
    tdId.textContent = lot.lot_id || "-";
    tr.appendChild(tdId);

    const tdItem = document.createElement("td");
    tdItem.textContent = lot.item_id || "-";
    tr.appendChild(tdItem);

    const tdNumber = document.createElement("td");
    tdNumber.className = "mono";
    tdNumber.textContent = lot.lot_number || "-";
    tr.appendChild(tdNumber);

    const tdQty = document.createElement("td");
    tdQty.className = "text-end mono fw-bold";
    tdQty.textContent = formatQuantity(lot.quantity, lot.unit);
    tr.appendChild(tdQty);

    const tdSupplier = document.createElement("td");
    tdSupplier.textContent = lot.supplier_id || "-";
    if (lot.supplier_lot_no) {
      const sub = document.createElement("div");
      sub.className = "supplier-ref";
      sub.textContent = `Ref: ${lot.supplier_lot_no}`;
      tdSupplier.appendChild(sub);
    }
    tr.appendChild(tdSupplier);

    tr.appendChild(buildStatusCell(lot));

    const tdActions = document.createElement("td");
    tdActions.className = "actions-col";
    const group = document.createElement("div");
    group.className = "actions-group";

    const splitBtn = document.createElement("button");
    splitBtn.type = "button";
    splitBtn.className = "btn-act btn-act-split";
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
    group.appendChild(splitBtn);

    const holdBtn = document.createElement("button");
    holdBtn.type = "button";
    holdBtn.className = "btn-act btn-act-hold";
    holdBtn.textContent = "Hold";
    holdBtn.setAttribute("aria-label", `Place lot ${lot.lot_id} on hold`);
    holdBtn.disabled = !canHold;
    if (canHold) {
      holdBtn.addEventListener("click", () => openHoldModal(lot));
    } else if (statusClean === "hold") {
      holdBtn.title = "Lot is already on hold.";
    } else {
      holdBtn.title = `Cannot hold a ${statusClean || "closed"} lot.`;
    }
    group.appendChild(holdBtn);

    const releaseBtn = document.createElement("button");
    releaseBtn.type = "button";
    releaseBtn.className = "btn-act btn-act-release";
    releaseBtn.textContent = "Release";
    releaseBtn.setAttribute("aria-label", `Release lot ${lot.lot_id} from hold`);
    releaseBtn.disabled = !canRelease;
    if (canRelease) {
      releaseBtn.addEventListener("click", () => openReleaseModal(lot));
    } else if (statusClean === "released") {
      releaseBtn.title = "Lot is already released.";
    } else {
      releaseBtn.title = "Only lots on hold can be released (F-08).";
    }
    group.appendChild(releaseBtn);

    tdActions.appendChild(group);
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

  allLots = Array.isArray(res.data?.lots) ? res.data.lots : [];
  renderFilteredTable(highlightLotId);
}

/* ---------- Create Lot (S3-T06) ---------- */

async function handleCreateLot(event) {
  event.preventDefault();
  clearStatus();

  const form = event.currentTarget;
  const qtyInput = document.getElementById("quantity");
  const qty = parseWholePositiveInt(qtyInput.value);

  if (qty === null) {
    qtyInput.setCustomValidity("Enter a whole number between 1 and 999,999,999.");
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
  const payload = {
    item_id: document.getElementById("itemId").value.trim(),
    lot_number: document.getElementById("lotNumber").value.trim(),
    quantity: qty,
    unit: document.getElementById("unit").value,
    supplier_id: document.getElementById("supplierId").value.trim(),
    status: document.getElementById("status").value,
  };
  const supplierLotNo = document.getElementById("supplierLotNo").value.trim();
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

    suppressResetClear = true;
    form.reset();
    suppressResetClear = false;
    qtyInput.setCustomValidity("");
    document.getElementById("unit").value = "KG";
    document.getElementById("status").value = "available";

    showStatus(`Lot added successfully: ${displayId} (${qty} ${payload.unit})`, "success");
    showSuccessToast("Lot Added", `${displayId} · ${qty} ${payload.unit}`);
    await loadLots(createdId);
  } finally {
    submitBtn.disabled = false;
  }
}

/* ---------- Split Lot Modal (S3-T09) ---------- */

function updateSplitPartLabelsAndButtons() {
  const rows = document.querySelectorAll("#splitPartsContainer .split-part-row");
  rows.forEach((row, index) => {
    const partNum = index + 1;
    row.querySelector("label").textContent = `Part ${partNum} (${splitState.unit})`;
    row.querySelector("input").placeholder = partNum === 1 ? "e.g. 60" : partNum === 2 ? "e.g. 40" : "e.g. 10";
    const removeBtn = row.querySelector("button");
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
    if (val === null) allValid = false;
    else entered += val;
  }

  const parent = splitState.parentQty;
  const diff = entered - parent;

  if (!allValid) {
    previewEl.className = "mono fw-bold text-muted-custom";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit}`;
    return;
  }
  if (diff === 0) {
    previewEl.className = "mono fw-bold text-success";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit} (Exact)`;
  } else {
    previewEl.className = "mono fw-bold text-danger";
    previewEl.textContent = `Entered: ${entered} / ${parent} ${splitState.unit} (Diff: ${diff > 0 ? "+" : ""}${diff})`;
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
  label.className = "col-form-label fw-semibold";
  label.htmlFor = inputId;
  labelCol.appendChild(label);

  const inputCol = document.createElement("div");
  inputCol.className = "col-5";
  const input = document.createElement("input");
  input.type = "number";
  input.className = "form-control mono";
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
      clearModalError("splitModalAlert");
      updateSplitSumPreview();
    },
    (msg) => showModalError("splitModalAlert", msg)
  );
  inputCol.appendChild(input);

  const btnCol = document.createElement("div");
  btnCol.className = "col-3 text-end";
  const removeBtn = document.createElement("button");
  removeBtn.type = "button";
  removeBtn.className = "btn btn-mes-ghost btn-sm";
  removeBtn.textContent = "Remove";
  removeBtn.addEventListener("click", () => {
    if (container.querySelectorAll(".split-part-row").length <= 2) return;
    row.remove();
    updateSplitPartLabelsAndButtons();
    updateSplitSumPreview();
  });
  btnCol.appendChild(removeBtn);

  row.append(labelCol, inputCol, btnCol);
  container.appendChild(row);
  updateSplitPartLabelsAndButtons();
  updateSplitSumPreview();
}

function openSplitModal(lot) {
  closeReasonPopover();
  clearStatus();
  clearModalError("splitModalAlert");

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

  bootstrap.Modal.getOrCreateInstance(document.getElementById("splitLotModal")).show();
}

async function handleSplitLotSubmit(event) {
  event.preventDefault();
  clearModalError("splitModalAlert");

  const form = event.currentTarget;
  const inputs = document.querySelectorAll("#splitPartsContainer input");
  if (inputs.length < 2) {
    showModalError("splitModalAlert", "A split requires at least 2 parts (R-01).");
    return;
  }

  const parts = [];
  let sum = 0;
  for (let i = 0; i < inputs.length; i += 1) {
    const val = parseWholePositiveInt(inputs[i].value);
    if (val === null) {
      inputs[i].setCustomValidity("Enter a whole number starting from 1.");
      form.reportValidity();
      showModalError("splitModalAlert", `Part ${i + 1} must be a whole number starting from 1.`);
      return;
    }
    inputs[i].setCustomValidity("");
    sum += val;
    parts.push({ quantity: val });
  }

  if (sum !== splitState.parentQty) {
    showModalError(
      "splitModalAlert",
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
      showModalError("splitModalAlert", `${res.status ? `Error (${res.status}): ` : ""}${extractError(res.data, res.status)}`);
      return;
    }

    bootstrap.Modal.getOrCreateInstance(document.getElementById("splitLotModal")).hide();

    let message = `Lot ${parentLotId} split successfully.`;
    if (Array.isArray(res.data?.child_lot_ids) && res.data.child_lot_ids.length > 0) {
      message = `Lot ${parentLotId} split into: ${res.data.child_lot_ids.join(", ")}`;
    } else if (Array.isArray(res.data?.child_lots) && res.data.child_lots.length > 0) {
      const ids = res.data.child_lots.map((c) => c.lot_id || c.lot_number || "").filter(Boolean);
      if (ids.length > 0) message = `Lot ${parentLotId} split into: ${ids.join(", ")}`;
    }

    showStatus(message, "success");
    showSuccessToast("Lot Split", `${parentLotId} -> ${parts.length} child lots`);
    await loadLots(parentLotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

/* ---------- Hold Lot Modal (S3-T12) ---------- */

function openHoldModal(lot) {
  closeReasonPopover();
  clearStatus();
  clearModalError("holdModalAlert");

  holdState.lotId = lot.lot_id;
  document.getElementById("holdLotId").value = lot.lot_id;
  document.getElementById("holdLotInfo").textContent =
    `Lot: ${lot.lot_id} (${lot.lot_number || lot.lot_id}) — ${formatQuantity(lot.quantity, lot.unit)} [${lot.status || "unknown"}]`;
  document.getElementById("holdReason").value = "";

  bootstrap.Modal.getOrCreateInstance(document.getElementById("holdLotModal")).show();
}

async function handleHoldLotSubmit(event) {
  event.preventDefault();
  clearModalError("holdModalAlert");

  const form = event.currentTarget;
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const reason = document.getElementById("holdReason").value.trim();
  if (reason.length < 3) {
    showModalError("holdModalAlert", "Please enter a hold reason (at least 3 characters).");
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
      showModalError("holdModalAlert", `${res.status ? `Error (${res.status}): ` : ""}${extractError(res.data, res.status)}`);
      return;
    }

    saveHoldNote(lotId, reason);
    bootstrap.Modal.getOrCreateInstance(document.getElementById("holdLotModal")).hide();

    showStatus(`Lot ${lotId} placed on hold. Reason: ${reason}`, "success");
    showSuccessToast("Lot Placed on Hold", lotId);
    await loadLots(lotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

/* ---------- Release Lot Modal (S3-T15) ---------- */

function openReleaseModal(lot) {
  closeReasonPopover();
  clearStatus();
  clearModalError("releaseModalAlert");

  releaseState.lotId = lot.lot_id;
  document.getElementById("releaseLotId").value = lot.lot_id;
  document.getElementById("releaseLotInfo").textContent =
    `Lot: ${lot.lot_id} (${lot.lot_number || lot.lot_id}) — ${formatQuantity(lot.quantity, lot.unit)} [${lot.status || "unknown"}]`;
  document.getElementById("qaApprovalRef").value = "";
  document.getElementById("releaseNote").value = "";

  bootstrap.Modal.getOrCreateInstance(document.getElementById("releaseLotModal")).show();
}

async function handleReleaseLotSubmit(event) {
  event.preventDefault();
  clearModalError("releaseModalAlert");

  const form = event.currentTarget;
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const qaRef = document.getElementById("qaApprovalRef").value.trim();
  const note = document.getElementById("releaseNote").value.trim();
  if (qaRef.length < 3) {
    showModalError("releaseModalAlert", "Please enter a QA approval reference (at least 3 characters).");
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
      showModalError("releaseModalAlert", `${res.status ? `Error (${res.status}): ` : ""}${extractError(res.data, res.status)}`);
      return;
    }

    saveReleaseNote(lotId, qaRef, note);
    bootstrap.Modal.getOrCreateInstance(document.getElementById("releaseLotModal")).hide();

    showStatus(`Lot ${lotId} released (shown as AVAILABLE · released). QA Ref: ${qaRef}`, "success");
    showSuccessToast("Lot Released", `${lotId} · ${qaRef}`);
    await loadLots(lotId);
  } finally {
    confirmBtn.disabled = false;
  }
}

/* ---------- Boot ---------- */

document.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(THEME_KEY) || "dark");

  const themeBtn = document.getElementById("themeToggleBtn");
  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const cur = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(cur === "dark" ? "light" : "dark");
    });
  }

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
    if (!suppressResetClear) clearStatus();
  });

  document.getElementById("refreshLotsBtn").addEventListener("click", () => {
    clearStatus();
    closeReasonPopover();
    loadLots();
  });

  document.getElementById("lotSearchInput").addEventListener("input", () => {
    closeReasonPopover();
    renderFilteredTable();
  });
  document.getElementById("statusFilterSelect").addEventListener("change", () => {
    closeReasonPopover();
    renderFilteredTable();
  });
  document.getElementById("sortOrderSelect").addEventListener("change", () => {
    closeReasonPopover();
    renderFilteredTable();
  });

  document.getElementById("successToastClose").addEventListener("click", hideSuccessToast);

  const pop = document.getElementById("reasonPopover");
  pop.addEventListener("mouseenter", () => {
    if (popoverState.hideTimer) {
      clearTimeout(popoverState.hideTimer);
      popoverState.hideTimer = null;
    }
  });
  pop.addEventListener("mouseleave", schedulePopoverHide);
  document.getElementById("reasonPopoverClose").addEventListener("click", closeReasonPopover);
  document.addEventListener("click", (ev) => {
    if (!popoverState.pinned) return;
    if (pop.contains(ev.target)) return;
    if (popoverState.anchorEl && popoverState.anchorEl.contains(ev.target)) return;
    closeReasonPopover();
  });
  document.addEventListener("keydown", (ev) => {
    if (ev.key === "Escape") closeReasonPopover();
  });
  window.addEventListener("scroll", () => {
    if (popoverState.anchorEl && pop.classList.contains("is-open")) {
      positionPopover(popoverState.anchorEl);
    }
  }, true);

  document.getElementById("addSplitPartBtn").addEventListener("click", () => addSplitPartRow());
  document.getElementById("splitLotForm").addEventListener("submit", handleSplitLotSubmit);
  document.getElementById("splitLotModal").addEventListener("shown.bs.modal", () => {
    const first = document.querySelector("#splitPartsContainer input");
    if (first) first.focus();
  });

  document.getElementById("holdLotForm").addEventListener("submit", handleHoldLotSubmit);
  document.getElementById("holdReason").addEventListener("input", () => clearModalError("holdModalAlert"));
  document.getElementById("holdLotModal").addEventListener("shown.bs.modal", () => {
    document.getElementById("holdReason").focus();
  });

  document.getElementById("releaseLotForm").addEventListener("submit", handleReleaseLotSubmit);
  document.getElementById("qaApprovalRef").addEventListener("input", () => clearModalError("releaseModalAlert"));
  document.getElementById("releaseLotModal").addEventListener("shown.bs.modal", () => {
    document.getElementById("qaApprovalRef").focus();
  });

  loadLots();
});
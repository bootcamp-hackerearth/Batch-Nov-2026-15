const API_BASE = "http://127.0.0.1:5000/api/v1";

// Shell & navigation
const sidebar = document.getElementById("sidebar");
const sidebarBackdrop = document.getElementById("sidebar-backdrop");
const menuToggle = document.getElementById("menuToggle");
const breadcrumbCurrent = document.getElementById("breadcrumb-current");
const headerSearch = document.getElementById("headerSearch");

const apiStatusDot = document.getElementById("api-status-dot");
const apiStatusTitle = document.getElementById("api-status-title");
const apiStatusSub = document.getElementById("api-status-sub");
const liveStatusPill = document.getElementById("live-status-pill");

const navLotsCount = document.getElementById("nav-lots-count");
const navPoCount = document.getElementById("nav-po-count");
const navHoldCount = document.getElementById("nav-hold-count");

// Overview elements
const overviewAlert = document.getElementById("overview-alert");
const overviewRefreshBtn = document.getElementById("overview-refresh-btn");
const overviewNewLotBtn = document.getElementById("overview-new-lot-btn");
const kpiTotalLots = document.getElementById("kpi-total-lots");
const kpiLotsSub = document.getElementById("kpi-lots-sub");
const kpiOpenOrders = document.getElementById("kpi-open-orders");
const kpiOrdersSub = document.getElementById("kpi-orders-sub");
const kpiHoldLots = document.getElementById("kpi-hold-lots");
const kpiHoldSub = document.getElementById("kpi-hold-sub");
const kpiReadyLots = document.getElementById("kpi-ready-lots");
const kpiReadySub = document.getElementById("kpi-ready-sub");
const recentLotsTbody = document.getElementById("recent-lots-tbody");

// Lots view elements
const lotsRefreshBtn = document.getElementById("lots-refresh-btn");
const lotsFilterBtns = Array.from(document.querySelectorAll(".mfg-filter-btn[data-status-filter]"));
const lotsFilterSummary = document.getElementById("lots-filter-summary");
const lotsSearchInput = document.getElementById("lots-search-input");
const form = document.getElementById("lot-form");
const submitBtn = document.getElementById("submit-btn");
const clearBtn = document.getElementById("clear-btn");
const formAlert = document.getElementById("form-alert");
const tableAlert = document.getElementById("table-alert");
const copyStatus = document.getElementById("copy-status");
const lotsTbody = document.getElementById("lots-tbody");

// Production orders view elements
const poRefreshBtn = document.getElementById("po-refresh-btn");
const poTableAlert = document.getElementById("po-table-alert");
const poTbody = document.getElementById("po-tbody");
const poStatTotalEl = document.getElementById("po-stat-total");
const poStatOpenEl = document.getElementById("po-stat-open");
const poStatFinishedEl = document.getElementById("po-stat-finished");
const poStatLotsEl = document.getElementById("po-stat-lots");

// Split modal elements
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

// Hold modal elements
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

// Release modal elements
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

// Consume modal elements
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

// Bootstrap modal instances
const createModal = (el) =>
  typeof bootstrap !== "undefined" && bootstrap.Modal ? new bootstrap.Modal(el) : null;

const splitModal = createModal(splitModalEl);
const holdModal = createModal(holdModalEl);
const releaseModal = createModal(releaseModalEl);
const consumeModal = createModal(consumeModalEl);

// App state
const VIEW_LABELS = {
  overview: "Dashboard",
  lots: "Lot Management",
  "production-orders": "Production Orders",
};

let currentView = "overview";
let currentLotFilter = "all";
let currentLotSearch = "";
let cachedLots = [];
const lotsById = new Map();
let cachedOrders = [];
let latestLotFetchId = 0;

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

let activePo = null;
let activeConsumeTrigger = null;
let pendingConsume = null;
let pendingConsumeAlertFocus = false;

// =========================================================
// UTILITIES
// =========================================================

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

function statusBadgeClass(status) {
  switch (String(status || "").toLowerCase()) {
    case "available":
      return "status-badge mfg-badge-available";
    case "hold":
      return "status-badge mfg-badge-hold";
    case "released":
      return "status-badge mfg-badge-released";
    case "consumed":
      return "status-badge mfg-badge-consumed";
    case "open":
      return "status-badge mfg-badge-open";
    case "finished":
      return "status-badge mfg-badge-finished";
    default:
      return "status-badge mfg-badge-finished";
  }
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
  if (status === "hold") return `Cannot split ${label}: lot is on hold (R-02).`;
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
  if (status === "hold") return `Cannot place ${label} on hold: lot is already on hold.`;
  if (status === "consumed") return `Cannot place ${label} on hold: lot is already consumed.`;
  return `Cannot place ${label} on hold: unsupported status (${lot?.status || "unknown"}).`;
}

function canReleaseLot(lot) {
  return String(lot?.status || "").toLowerCase() === "hold";
}

function releaseDisabledReason(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const label = lot?.lot_number || lot?.lot_id || "lot";
  if (status === "available") return `Cannot release ${label}: lot is available, not on hold.`;
  if (status === "released") return `Cannot release ${label}: lot is already released.`;
  if (status === "consumed") return `Cannot release ${label}: lot is consumed.`;
  return `Cannot release ${label}: lot is not on hold (status: ${lot?.status || "unknown"}).`;
}

function canConsumeLot(lot) {
  const status = String(lot?.status || "").toLowerCase();
  const qtyMilli = toMilli(lot?.quantity);
  return (status === "available" || status === "released") && Number.isFinite(qtyMilli) && qtyMilli > 0;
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
  if (!ok) throw new Error("Clipboard copy blocked by browser.");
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
  if (status === 404) return "Record not found: refresh and try again.";
  return `Request failed with HTTP ${status}.`;
}

// =========================================================
// SIDEBAR DRAWER & SPA VIEW ROUTING
// =========================================================

function setSidebarOpen(isOpen) {
  sidebar.classList.toggle("show", isOpen);
  sidebarBackdrop.classList.toggle("show", isOpen);
  menuToggle.setAttribute("aria-expanded", String(isOpen));
}

function syncNavAndBreadcrumb(updateHash = true) {
  document.querySelectorAll(".sidebar-nav button.nav-link").forEach((btn) => {
    const btnView = btn.dataset.viewTarget;
    const btnFilter = btn.dataset.statusFilter || null;
    const isHoldShortcut = btnView === "lots" && btnFilter === "hold";
    let isActive = false;

    if (currentView === "lots" && currentLotFilter === "hold") {
      isActive = isHoldShortcut;
    } else if (currentView === "lots") {
      isActive = btnView === "lots" && !isHoldShortcut;
    } else {
      isActive = btnView === currentView;
    }

    btn.classList.toggle("active", isActive);
    if (isActive) {
      btn.setAttribute("aria-current", "page");
    } else {
      btn.removeAttribute("aria-current");
    }
  });

  breadcrumbCurrent.textContent =
    currentView === "lots" && currentLotFilter === "hold"
      ? "Quality & Holds"
      : VIEW_LABELS[currentView];

  if (updateHash) {
    const hashValue =
      currentView === "lots" && currentLotFilter === "hold" ? "holds" : currentView;
    if (window.location.hash !== `#${hashValue}`) {
      history.replaceState(null, "", `#${hashValue}`);
    }
  }
}

function setLotStatusFilter(filter) {
  currentLotFilter = filter || "all";
  for (const btn of lotsFilterBtns) {
    const isActive = btn.dataset.statusFilter === currentLotFilter;
    btn.classList.toggle("active", isActive);
    btn.setAttribute("aria-pressed", String(isActive));
  }
  syncNavAndBreadcrumb(currentView === "lots");
  renderLots();
}

function switchView(viewName, { statusFilter = null, focusId = null, updateHash = true } = {}) {
  const target = VIEW_LABELS[viewName] ? viewName : "overview";
  currentView = target;

  document.querySelectorAll(".spa-view").forEach((section) => {
    section.classList.toggle("is-active", section.dataset.view === target);
  });

  if (statusFilter !== null) {
    currentLotFilter = statusFilter;
    for (const btn of lotsFilterBtns) {
      const isActive = btn.dataset.statusFilter === currentLotFilter;
      btn.classList.toggle("active", isActive);
      btn.setAttribute("aria-pressed", String(isActive));
    }
    renderLots();
  }

  syncNavAndBreadcrumb(updateHash);
  setSidebarOpen(false);

  if (focusId) {
    requestAnimationFrame(() => {
      document.getElementById(focusId)?.focus();
    });
  } else {
    window.scrollTo({ top: 0, behavior: "auto" });
  }
}

function applyHashRoute() {
  const hash = window.location.hash.replace(/^#/, "").trim();
  if (hash === "holds") {
    switchView("lots", { statusFilter: "hold", updateHash: false });
  } else if (hash === "lots") {
    switchView("lots", { statusFilter: "all", updateHash: false });
  } else if (hash === "production-orders") {
    switchView("production-orders", { updateHash: false });
  } else {
    switchView("overview", { updateHash: false });
  }
}

// =========================================================
// DASHBOARD KPIS & HEALTH
// =========================================================

function updateDashboardMetrics() {
  const totalLots = cachedLots.length;
  let holdLots = 0;
  let availableLots = 0;
  let releasedLots = 0;
  let consumedLots = 0;
  let eligibleLots = 0;

  for (const lot of cachedLots) {
    const st = String(lot?.status || "").toLowerCase();
    if (st === "hold") holdLots += 1;
    else if (st === "available") availableLots += 1;
    else if (st === "released") releasedLots += 1;
    else if (st === "consumed") consumedLots += 1;
    if (canConsumeLot(lot)) eligibleLots += 1;
  }

  const totalOrders = cachedOrders.length;
  const finishedOrders = cachedOrders.filter((po) => Boolean(po.finished_at)).length;
  const openOrders = totalOrders - finishedOrders;

  kpiTotalLots.textContent = String(totalLots);
  kpiLotsSub.textContent = `${consumedLots} consumed`;

  kpiOpenOrders.textContent = String(openOrders);
  kpiOrdersSub.textContent = `${totalOrders} total (${finishedOrders} finished)`;

  kpiHoldLots.textContent = String(holdLots);
  kpiHoldSub.textContent = holdLots > 0 ? "Needs QA review" : "All clear";

  kpiReadyLots.textContent = String(availableLots + releasedLots);
  kpiReadySub.textContent = `${availableLots} available · ${releasedLots} released`;

  navLotsCount.textContent = String(totalLots);
  navPoCount.textContent = String(totalOrders);
  navHoldCount.textContent = String(holdLots);

  poStatTotalEl.textContent = String(totalOrders);
  poStatOpenEl.textContent = String(openOrders);
  poStatFinishedEl.textContent = String(finishedOrders);
  poStatLotsEl.textContent = String(eligibleLots);
}

function renderRecentLots() {
  recentLotsTbody.textContent = "";
  if (!cachedLots.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "text-center mfg-muted py-3";
    td.textContent = "No lots registered yet.";
    tr.appendChild(td);
    recentLotsTbody.appendChild(tr);
    return;
  }

  const sorted = [...cachedLots].sort((a, b) => {
    const ta = new Date(a.received_at || 0).getTime() || 0;
    const tb = new Date(b.received_at || 0).getTime() || 0;
    return tb - ta;
  });

  for (const lot of sorted.slice(0, 5)) {
    const tr = document.createElement("tr");
    appendCell(tr, lot.lot_number ?? "-", "fw-semibold");
    appendCell(tr, lot.item_id ?? "-");
    appendCell(tr, formatMilli(toMilli(lot.quantity)), "text-end font-monospace");
    appendCell(tr, lot.unit ?? "-");

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = statusBadgeClass(lot.status);
    badge.textContent = lot.status ?? "unknown";
    statusTd.appendChild(badge);
    tr.appendChild(statusTd);

    recentLotsTbody.appendChild(tr);
  }
}

async function checkHealth() {
  try {
    const response = await fetch(`${API_BASE}/health`);
    const data = await parseJsonSafe(response);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    apiStatusDot.className = "status-dot";
    apiStatusTitle.textContent = data?.database === "connected" ? "API & DB Connected" : "API Online";
    apiStatusSub.textContent = "Flask :5000 · Ready";
    liveStatusPill.className = "workflow-badge is-online";
    liveStatusPill.textContent = "API Live";
    return true;
  } catch {
    apiStatusDot.className = "status-dot is-offline";
    apiStatusTitle.textContent = "API Offline";
    apiStatusSub.textContent = "Start Flask on :5000";
    liveStatusPill.className = "workflow-badge is-offline";
    liveStatusPill.textContent = "API Offline";
    return false;
  }
}

// =========================================================
// RENDERING: LOTS & PRODUCTION ORDERS
// =========================================================

function getFilteredLots() {
  const query = currentLotSearch.trim().toLowerCase();
  return cachedLots.filter((lot) => {
    const st = String(lot?.status || "").toLowerCase();
    if (currentLotFilter !== "all" && st !== currentLotFilter) return false;
    if (!query) return true;
    const haystack = [
      lot.lot_id,
      lot.lot_number,
      lot.item_id,
      lot.supplier_id,
      lot.supplier_lot_no,
      lot.status,
    ]
      .filter(Boolean)
      .join(" ")
      .toLowerCase();
    return haystack.includes(query);
  });
}

function renderEmptyLotsRow(message) {
  lotsTbody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 10;
  td.className = "text-center mfg-muted py-3";
  td.textContent = message;
  tr.appendChild(td);
  lotsTbody.appendChild(tr);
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
  shortSpan.textContent = shortUuid(full);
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

function appendLotActionCell(row, lot) {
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

function renderLots() {
  const filtered = getFilteredLots();
  lotsFilterSummary.textContent = `${filtered.length} of ${cachedLots.length}`;

  if (!cachedLots.length) {
    renderEmptyLotsRow("No lots found. Use the form above to receive the first lot.");
    return;
  }
  if (!filtered.length) {
    renderEmptyLotsRow("No lots match the current status filter or search query.");
    return;
  }

  lotsTbody.textContent = "";
  for (const lot of filtered) {
    const tr = document.createElement("tr");
    appendUuidCell(tr, lot.lot_id, lot.lot_number);
    appendCell(tr, lot.lot_number ?? "-", "fw-semibold");
    appendCell(tr, lot.item_id ?? "-");
    appendCell(tr, lot.supplier_id || "-");
    appendCell(tr, lot.supplier_lot_no || "-");
    appendCell(tr, formatMilli(toMilli(lot.quantity)), "text-end font-monospace");
    appendCell(tr, lot.unit ?? "-");

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = statusBadgeClass(lot.status);
    badge.textContent = lot.status ?? "unknown";
    statusTd.appendChild(badge);
    tr.appendChild(statusTd);

    appendCell(tr, formatDate(lot.received_at));
    appendLotActionCell(tr, lot);
    lotsTbody.appendChild(tr);
  }
}

function renderEmptyOrdersRow(message) {
  poTbody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 8;
  td.className = "text-center mfg-muted py-3";
  td.textContent = message;
  tr.appendChild(td);
  poTbody.appendChild(tr);
}

function renderOrders() {
  if (!cachedOrders.length) {
    renderEmptyOrdersRow("No production orders found in mfg_traceability.");
    return;
  }

  poTbody.textContent = "";
  for (const po of cachedOrders) {
    const tr = document.createElement("tr");
    const isFinished = Boolean(po.finished_at);

    appendCell(tr, po.po_id ?? "-", "fw-semibold font-monospace small");
    appendCell(tr, po.item_id ?? "-");
    appendCell(tr, formatMilli(toMilli(po.qty_planned)), "text-end font-monospace");
    appendCell(tr, formatMilli(toMilli(po.qty_good)), "text-end font-monospace");
    appendCell(tr, formatDate(po.started_at));
    appendCell(tr, formatDate(po.finished_at));

    const statusTd = document.createElement("td");
    const badge = document.createElement("span");
    badge.className = statusBadgeClass(isFinished ? "finished" : "open");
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

    poTbody.appendChild(tr);
  }
}

// =========================================================
// DATA LOADING
// =========================================================

async function loadLots({ updateConsumeSelect = false, preserveSelectedId = "" } = {}) {
  const fetchId = ++latestLotFetchId;
  if (updateConsumeSelect) {
    consumeLotSelect.disabled = true;
    consumeReviewBtn.disabled = true;
    consumeLotSelect.textContent = "";
    const opt = document.createElement("option");
    opt.value = "";
    opt.textContent = "Loading lots...";
    consumeLotSelect.appendChild(opt);
    consumeLotInfo.textContent = "";
  }

  try {
    const response = await fetch(`${API_BASE}/lots`);
    const data = await parseJsonSafe(response);
    if (!response.ok) throw new Error(extractErrorMessage(data, response.status));
    if (fetchId !== latestLotFetchId) return { ok: false, stale: true };

    const lots = Array.isArray(data) ? data : (data?.lots ?? []);
    cachedLots = lots;
    lotsById.clear();
    for (const lot of lots) {
      if (lot && lot.lot_id) lotsById.set(lot.lot_id, lot);
    }

    updateDashboardMetrics();
    renderRecentLots();
    renderLots();
    if (updateConsumeSelect) populateLotSelect(lots, preserveSelectedId);
    return { ok: true, lots };
  } catch (err) {
    if (fetchId !== latestLotFetchId) return { ok: false, stale: true };
    cachedLots = [];
    lotsById.clear();
    updateDashboardMetrics();
    renderRecentLots();
    renderEmptyLotsRow("Could not load lots.");
    if (updateConsumeSelect) {
      consumeLotSelect.textContent = "";
      const errOpt = document.createElement("option");
      errOpt.value = "";
      errOpt.textContent = "Could not load lots";
      consumeLotSelect.appendChild(errOpt);
      showAlert(
        consumeAlert,
        "warning",
        `Could not load lots from ${API_BASE}/lots: ${err.message}. Click Reload lots to retry.`
      );
    }
    return { ok: false, error: err.message };
  }
}

async function loadOrders() {
  try {
    const response = await fetch(`${API_BASE}/production-orders`);
    const data = await parseJsonSafe(response);
    if (!response.ok) throw new Error(extractErrorMessage(data, response.status));

    cachedOrders = Array.isArray(data) ? data : (data?.production_orders ?? []);
    updateDashboardMetrics();
    renderOrders();
    return { ok: true };
  } catch (err) {
    cachedOrders = [];
    updateDashboardMetrics();
    renderEmptyOrdersRow("Could not load production orders.");
    return { ok: false, error: err.message };
  }
}

async function refreshAll({ clearAlerts = true } = {}) {
  if (clearAlerts) {
    hideAlert(overviewAlert);
    hideAlert(tableAlert);
    hideAlert(poTableAlert);
  }

  const [healthOk, lotsRes, ordersRes] = await Promise.all([
    checkHealth(),
    loadLots({ updateConsumeSelect: false }),
    loadOrders(),
  ]);

  if (clearAlerts && (!healthOk || !lotsRes.ok || !ordersRes.ok)) {
    const msg = `Failed to reach Flask API at ${API_BASE}. Start Flask with: flask --app api:create_app run --debug --host 127.0.0.1 --port 5000`;
    if (!healthOk || !lotsRes.ok) showAlert(overviewAlert, "warning", msg);
    if (!lotsRes.ok && !lotsRes.stale) showAlert(tableAlert, "warning", `Could not fetch lots: ${lotsRes.error}`);
    if (!ordersRes.ok) showAlert(poTableAlert, "warning", `Could not fetch production orders: ${ordersRes.error}`);
  }

  return { healthOk, lotsRes, ordersRes };
}

// =========================================================
// SPLIT MODAL (POST /api/v1/lots/{lot_id}/split)
// =========================================================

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
  if (initialValue !== "") input.value = initialValue;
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
  if (focusInput) input.focus();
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
    if (!raw) return { error: `Part ${i + 1} quantity is required.` };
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
    showAlert(tableAlert, "danger", "Bootstrap Modal library failed to load.", true);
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
  addSplitPartRow(formatMilli(firstHalf));
  addSplitPartRow(formatMilli(totalMilli - firstHalf));

  showSplitStep("input");
  splitModal.show();
}

// =========================================================
// HOLD MODAL (POST /api/v1/lots/{lot_id}/hold)
// =========================================================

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
    showAlert(tableAlert, "danger", "Bootstrap Modal library failed to load.", true);
    return;
  }
  activeHoldLot = lot;
  activeHoldTrigger = triggerBtn;
  pendingHoldReason = "";
  pendingHoldAlertFocus = false;

  hideAlert(holdAlert);
  holdLotNumberEl.textContent = lot.lot_number ?? "-";
  holdLotQtyEl.textContent = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
  holdLotStatusEl.className = statusBadgeClass(lot.status);
  holdLotStatusEl.textContent = lot.status ?? "unknown";
  holdLotUuidEl.textContent = lot.lot_id ?? "-";

  holdReasonInput.value = "";
  holdReasonCount.textContent = "0 / 255";
  showHoldStep("input");
  holdModal.show();
}

// =========================================================
// RELEASE MODAL (POST /api/v1/lots/{lot_id}/release)
// =========================================================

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
    showAlert(tableAlert, "danger", "Bootstrap Modal library failed to load.", true);
    return;
  }
  activeReleaseLot = lot;
  activeReleaseTrigger = triggerBtn;
  pendingReleaseRef = "";
  pendingReleaseAlertFocus = false;

  hideAlert(releaseAlert);
  releaseLotNumberEl.textContent = lot.lot_number ?? "-";
  releaseLotQtyEl.textContent = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
  releaseLotStatusEl.className = statusBadgeClass(lot.status);
  releaseLotStatusEl.textContent = lot.status ?? "unknown";
  releaseLotUuidEl.textContent = lot.lot_id ?? "-";

  releaseRefInput.value = "";
  releaseRefCount.textContent = "0 / 100";
  showReleaseStep("input");
  releaseModal.show();
}

// =========================================================
// CONSUME MODAL (POST /api/v1/production-orders/{po_id}/consume)
// =========================================================

function getSelectedConsumeLot() {
  const id = consumeLotSelect.value;
  return id ? lotsById.get(id) || null : null;
}

function updateConsumeLotInfo() {
  const lot = getSelectedConsumeLot();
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
  const lot = getSelectedConsumeLot();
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
    consumeQtyStatus.className = "small fw-semibold mfg-text-err mt-1";
    consumeQtyStatus.textContent =
      `Exceeds available ${formatMilli(availMilli)} ${unit} by ${formatMilli(qtyMilli - availMilli)} ${unit} (R-01).`;
    return;
  }

  const remainingMilli = availMilli - qtyMilli;
  consumeQtyStatus.className = "small fw-semibold mfg-text-ok mt-1";
  consumeQtyStatus.textContent =
    remainingMilli === 0
      ? `Remaining after consume: 0.000 ${unit} (lot status will become "consumed").`
      : `Remaining after consume: ${formatMilli(remainingMilli)} ${unit}`.trim();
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
    updateConsumeLotInfo();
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
  consumeLotSelect.value =
    preserveValue && eligible.some((l) => l.lot_id === preserveValue) ? preserveValue : "";
  updateConsumeLotInfo();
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
    showAlert(poTableAlert, "danger", "Bootstrap Modal library failed to load.", true);
    return;
  }

  activePo = po;
  activeConsumeTrigger = triggerBtn;
  pendingConsume = null;
  pendingConsumeAlertFocus = false;

  const isFinished = Boolean(po.finished_at);
  hideAlert(consumeAlert);
  consumePoIdEl.textContent = po.po_id ?? "-";
  consumePoItemEl.textContent = po.item_id ?? "-";
  consumePoStatusEl.className = statusBadgeClass(isFinished ? "finished" : "open");
  consumePoStatusEl.textContent = isFinished ? "finished" : "open";

  consumeQtyInput.value = "";
  consumeOpSeqInput.value = "";
  consumeQtyStatus.textContent = "";
  showConsumeStep("input");
  consumeModal.show();

  await loadLots({ updateConsumeSelect: true });
  if (!consumeLotSelect.disabled && activePo === po) {
    consumeLotSelect.focus();
  }
}

function validateConsumeInputs() {
  const lot = getSelectedConsumeLot();
  if (!lot) return { error: "Select an eligible material lot to consume." };
  if (!canConsumeLot(lot)) {
    return { error: `Lot ${lot.lot_number || lot.lot_id} cannot be consumed (status: ${lot.status}).` };
  }

  const qtyRaw = consumeQtyInput.value.trim();
  if (!qtyRaw) return { error: "Consume quantity is required." };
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

// =========================================================
// EVENT LISTENERS: NAVIGATION, SEARCH & FILTERS
// =========================================================

menuToggle.addEventListener("click", () => {
  setSidebarOpen(!sidebar.classList.contains("show"));
});

sidebarBackdrop.addEventListener("click", () => {
  setSidebarOpen(false);
});

document.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
    event.preventDefault();
    if (headerSearch && headerSearch.offsetParent !== null) {
      headerSearch.focus();
      headerSearch.select();
    } else {
      switchView("lots", { focusId: "lots-search-input" });
    }
    return;
  }

  if (event.key === "Escape" && sidebar.classList.contains("show") && !document.querySelector(".modal.show")) {
    setSidebarOpen(false);
    menuToggle.focus();
  }
});

document.querySelectorAll("[data-view-target]").forEach((el) => {
  el.addEventListener("click", () => {
    const view = el.dataset.viewTarget;
    const statusFilter = el.dataset.statusFilter ?? null;
    const focusId = el.dataset.focusId || null;
    switchView(view, { statusFilter, focusId });
  });
});

document.querySelectorAll("[data-action='refresh']").forEach((el) => {
  el.addEventListener("click", () => refreshAll({ clearAlerts: true }));
});

overviewNewLotBtn.addEventListener("click", () => {
  switchView("lots", { statusFilter: "all", focusId: "item-id" });
});

overviewRefreshBtn.addEventListener("click", () => refreshAll({ clearAlerts: true }));
lotsRefreshBtn.addEventListener("click", () => refreshAll({ clearAlerts: true }));
poRefreshBtn.addEventListener("click", () => refreshAll({ clearAlerts: true }));

lotsFilterBtns.forEach((btn) => {
  btn.addEventListener("click", () => {
    setLotStatusFilter(btn.dataset.statusFilter || "all");
  });
});

function syncLotSearch(value) {
  currentLotSearch = value;
  if (lotsSearchInput.value !== value) lotsSearchInput.value = value;
  if (headerSearch.value !== value) headerSearch.value = value;
  renderLots();
}

lotsSearchInput.addEventListener("input", () => {
  syncLotSearch(lotsSearchInput.value);
});

headerSearch.addEventListener("input", () => {
  syncLotSearch(headerSearch.value);
});

headerSearch.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    event.preventDefault();
    syncLotSearch(headerSearch.value);
    if (currentView !== "lots") {
      switchView("lots", { statusFilter: currentLotFilter });
    }
  }
});

window.addEventListener("hashchange", applyHashRoute);

// =========================================================
// EVENT LISTENERS: RECEIVE NEW LOT FORM
// =========================================================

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
      showAlert(formAlert, "danger", `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`, true);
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

    const { lotsRes } = await refreshAll({ clearAlerts: false });
    if (!lotsRes.ok && !lotsRes.stale) {
      showAlert(
        tableAlert,
        "warning",
        `Lot created, but refreshing the table failed (${lotsRes.error}). Click Refresh to view updated rows.`
      );
    }
  } catch (err) {
    showAlert(
      formAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots: ${err.message}. Confirm Flask is running on :5000.`,
      true
    );
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Create Lot";
  }
});

clearBtn.addEventListener("click", () => hideAlert(formAlert));

// =========================================================
// EVENT LISTENERS: SPLIT MODAL
// =========================================================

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
  splitPartsList.querySelector(".split-part-input")?.focus();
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
      showAlert(splitAlert, "danger", `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`, true);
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

    const { lotsRes } = await refreshAll({ clearAlerts: false });
    if (lotsRes.ok) {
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
        `Lot ${lotRef.lot_number} split succeeded on the server, but refreshing the table failed. Click Refresh.${idsText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      splitAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/split: ${err.message}.`,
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

// =========================================================
// EVENT LISTENERS: HOLD MODAL
// =========================================================

holdReasonInput.addEventListener("input", () => {
  holdReasonCount.textContent = `${holdReasonInput.value.length} / 255`;
});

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
      showAlert(holdAlert, "danger", `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`, true);
      return;
    }

    const holdIdText = data?.hold_id ? ` Hold ID: ${data.hold_id}.` : "";
    const statusText = data?.status ? ` Status is now "${data.status}".` : "";

    pendingHoldAlertFocus = true;
    holdModal.hide();

    const { lotsRes } = await refreshAll({ clearAlerts: false });
    if (lotsRes.ok) {
      showAlert(tableAlert, "success", `Lot ${lotRef.lot_number} placed on hold.${statusText}${holdIdText}`, false);
    } else {
      showAlert(
        tableAlert,
        "warning",
        `Lot ${lotRef.lot_number} hold succeeded on the server, but refreshing failed. Click Refresh.${holdIdText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      holdAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/hold: ${err.message}.`,
      true
    );
  } finally {
    holdConfirmBtn.disabled = false;
    holdBackBtn.disabled = false;
    holdConfirmBtn.textContent = "Confirm Hold";
  }
});

holdModalEl.addEventListener("shown.bs.modal", () => {
  if (!holdStepInput.classList.contains("d-none")) holdReasonInput.focus();
});

holdModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeHoldTrigger;
  const focusAlert = pendingHoldAlertFocus;

  activeHoldLot = null;
  activeHoldTrigger = null;
  pendingHoldReason = "";
  pendingHoldAlertFocus = false;
  holdReasonInput.value = "";
  holdReasonCount.textContent = "0 / 255";
  hideAlert(holdAlert);
  showHoldStep("input");

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

// =========================================================
// EVENT LISTENERS: RELEASE MODAL
// =========================================================

releaseRefInput.addEventListener("input", () => {
  releaseRefCount.textContent = `${releaseRefInput.value.length} / 100`;
});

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
      showAlert(releaseAlert, "danger", `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`, true);
      return;
    }

    const statusText = data?.status ? ` Status is now "${data.status}".` : "";
    pendingReleaseAlertFocus = true;
    releaseModal.hide();

    const { lotsRes } = await refreshAll({ clearAlerts: false });
    if (lotsRes.ok) {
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
        `Lot ${lotRef.lot_number} release succeeded on the server, but refreshing failed. Click Refresh.`,
        false
      );
    }
  } catch (err) {
    showAlert(
      releaseAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots/${lotRef.lot_id}/release: ${err.message}.`,
      true
    );
  } finally {
    releaseConfirmBtn.disabled = false;
    releaseBackBtn.disabled = false;
    releaseConfirmBtn.textContent = "Confirm Release";
  }
});

releaseModalEl.addEventListener("shown.bs.modal", () => {
  if (!releaseStepInput.classList.contains("d-none")) releaseRefInput.focus();
});

releaseModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeReleaseTrigger;
  const focusAlert = pendingReleaseAlertFocus;

  activeReleaseLot = null;
  activeReleaseTrigger = null;
  pendingReleaseRef = "";
  pendingReleaseAlertFocus = false;
  releaseRefInput.value = "";
  releaseRefCount.textContent = "0 / 100";
  hideAlert(releaseAlert);
  showReleaseStep("input");

  if (focusAlert) {
    requestAnimationFrame(() => tableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

// =========================================================
// EVENT LISTENERS: CONSUME MODAL
// =========================================================

consumeLotSelect.addEventListener("change", () => {
  hideAlert(consumeAlert);
  updateConsumeLotInfo();
});

consumeQtyInput.addEventListener("input", updateConsumeQtyStatus);

consumeReloadLotsBtn.addEventListener("click", async () => {
  hideAlert(consumeAlert);
  const prevId = consumeLotSelect.value;
  await loadLots({ updateConsumeSelect: true, preserveSelectedId: prevId });
  if (!consumeLotSelect.disabled) consumeLotSelect.focus();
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
      showAlert(consumeAlert, "danger", `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`, true);
      return;
    }

    const linkIdText = data?.link_id ? ` Link ID: ${data.link_id}.` : "";
    const unit = payloadRef.lot.unit || "";
    const lotLabel = payloadRef.lot.lot_number || payloadRef.lot.lot_id;
    const remText = payloadRef.remainingMilli === 0
      ? ` Lot is now "consumed" (0.000 ${unit} remaining).`
      : ` Remaining lot balance: ${formatMilli(payloadRef.remainingMilli)} ${unit}.`;

    pendingConsumeAlertFocus = true;
    consumeModal.hide();

    const { lotsRes, ordersRes } = await refreshAll({ clearAlerts: false });
    if (lotsRes.ok && ordersRes.ok) {
      showAlert(
        poTableAlert,
        "success",
        `Consumed ${formatMilli(payloadRef.qtyMilli)} ${unit} from ${lotLabel} into ${poRef.po_id}.${remText}${linkIdText}`,
        false
      );
    } else {
      showAlert(
        poTableAlert,
        "warning",
        `Consumption succeeded on the server, but refreshing one or more lists failed. Click Refresh.${linkIdText}`,
        false
      );
    }
  } catch (err) {
    showAlert(
      consumeAlert,
      "danger",
      `Network error reaching ${API_BASE}/production-orders/${poRef.po_id}/consume: ${err.message}.`,
      true
    );
  } finally {
    consumeConfirmBtn.disabled = false;
    consumeBackBtn.disabled = false;
    consumeConfirmBtn.textContent = "Confirm Consume";
  }
});

consumeModalEl.addEventListener("hidden.bs.modal", () => {
  const trigger = activeConsumeTrigger;
  const focusAlert = pendingConsumeAlertFocus;

  activePo = null;
  activeConsumeTrigger = null;
  pendingConsume = null;
  pendingConsumeAlertFocus = false;
  hideAlert(consumeAlert);
  showConsumeStep("input");
  consumeQtyInput.value = "";
  consumeOpSeqInput.value = "";
  consumeQtyStatus.textContent = "";
  consumeLotInfo.textContent = "";

  if (focusAlert) {
    requestAnimationFrame(() => poTableAlert.focus());
  } else if (trigger && trigger.isConnected && !trigger.disabled) {
    requestAnimationFrame(() => trigger.focus());
  }
});

// =========================================================
// INITIALIZE
// =========================================================

document.addEventListener("DOMContentLoaded", () => {
  applyHashRoute();
  refreshAll({ clearAlerts: true });
});
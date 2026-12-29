(() => {
  const API_BASE = "http://127.0.0.1:5000/api/v1";

  // Shell elements shared with index.html / app.js
  const sidebarEl = document.getElementById("sidebar");
  const sidebarBackdropEl = document.getElementById("sidebar-backdrop");
  const menuToggleEl = document.getElementById("menuToggle");
  const breadcrumbCurrentEl = document.getElementById("breadcrumb-current");
  const navHoldsBtn = document.getElementById("nav-holds-btn");
  const viewHoldsSection = document.getElementById("view-holds");

  if (!viewHoldsSection) return;

  // Summary & refresh
  const holdsRefreshBtn = document.getElementById("holds-refresh-btn");
  const holdsStatTotalEl = document.getElementById("holds-stat-total");
  const holdsStatActiveEl = document.getElementById("holds-stat-active");
  const holdsStatReleasedEl = document.getElementById("holds-stat-released");
  const holdsStatLotsEl = document.getElementById("holds-stat-lots");

  // Place Hold form (POST /api/v1/holds)
  const holdsFormAlert = document.getElementById("holds-form-alert");
  const holdsPlaceStepInput = document.getElementById("holds-place-step-input");
  const holdsLotSelect = document.getElementById("holds-lot-select");
  const holdsReloadLotsBtn = document.getElementById("holds-reload-lots-btn");
  const holdsLotInfo = document.getElementById("holds-lot-info");
  const holdsLotMultiNote = document.getElementById("holds-lot-multi-note");
  const holdsReasonInput = document.getElementById("holds-reason-input");
  const holdsReasonCount = document.getElementById("holds-reason-count");
  const holdsPlaceReviewBtn = document.getElementById("holds-place-review-btn");
  const holdsPlaceClearBtn = document.getElementById("holds-place-clear-btn");
  const holdsPlaceStepConfirm = document.getElementById("holds-place-step-confirm");
  const holdsPlaceConfirmHeading = document.getElementById("holds-place-confirm-heading");
  const holdsPlaceConfirmWarning = document.getElementById("holds-place-confirm-warning");
  const holdsPlaceConfirmList = document.getElementById("holds-place-confirm-list");
  const holdsPlaceBackBtn = document.getElementById("holds-place-back-btn");
  const holdsPlaceConfirmBtn = document.getElementById("holds-place-confirm-btn");

  // Holds table & filters
  const holdsFilterBtns = Array.from(
    document.querySelectorAll("#holds-filter-group .mfg-filter-btn[data-holds-filter]")
  );
  const holdsFilterSummary = document.getElementById("holds-filter-summary");
  const holdsSearchInput = document.getElementById("holds-search-input");
  const holdsTableAlert = document.getElementById("holds-table-alert");
  const holdsCopyStatus = document.getElementById("holds-copy-status");
  const holdsTbody = document.getElementById("holds-tbody");

  // Release Hold Record modal (PATCH /api/v1/holds/{hold_id}/release)
  const releaseModalEl = document.getElementById("hold-record-release-modal");
  const releaseLotLabelEl = document.getElementById("hold-record-lot-label");
  const releaseHoldIdEl = document.getElementById("hold-record-hold-id");
  const releaseReasonPreviewEl = document.getElementById("hold-record-reason-preview");
  const releaseAlert = document.getElementById("hold-record-alert");
  const releaseStepInput = document.getElementById("hold-record-step-input");
  const releaseByInput = document.getElementById("hold-record-released-by");
  const releaseByCount = document.getElementById("hold-record-released-by-count");
  const releaseReviewBtn = document.getElementById("hold-record-review-btn");
  const releaseStepConfirm = document.getElementById("hold-record-step-confirm");
  const releaseConfirmHeading = document.getElementById("hold-record-confirm-heading");
  const releaseConfirmWarning = document.getElementById("hold-record-confirm-warning");
  const releaseConfirmList = document.getElementById("hold-record-confirm-list");
  const releaseBackBtn = document.getElementById("hold-record-back-btn");
  const releaseConfirmBtn = document.getElementById("hold-record-confirm-btn");

  const releaseModal =
    typeof bootstrap !== "undefined" && bootstrap.Modal && releaseModalEl
      ? new bootstrap.Modal(releaseModalEl)
      : null;

  // Local module state
  let holdsCache = [];
  let lotsCache = [];
  const lotsMap = new Map();
  let currentFilter = "all";
  let currentSearch = "";
  let pendingPlaceHold = null;

  let activeHoldRecord = null;
  let activeReleaseTrigger = null;
  let pendingReleasedBy = "";
  let pendingTableAlertFocus = false;

  // =========================================================
  // HELPERS
  // =========================================================

  function showAlert(el, type, message, moveFocus = false) {
    if (!el) return;
    const isError = type === "danger" || type === "warning";
    el.setAttribute("role", isError ? "alert" : "status");
    el.setAttribute("aria-live", isError ? "assertive" : "polite");
    el.className = `alert mfg-alert alert-${type}`;
    el.textContent = message;
    if (moveFocus) el.focus();
  }

  function hideAlert(el) {
    if (!el) return;
    el.setAttribute("role", "status");
    el.setAttribute("aria-live", "polite");
    el.className = "alert mfg-alert is-hidden";
    el.textContent = "";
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

  function formatQty(lot) {
    if (!lot) return "-";
    const num = Number(lot.quantity);
    const qty = Number.isFinite(num) ? (Math.round(num * 1000) / 1000).toFixed(3) : String(lot.quantity ?? "-");
    return `${qty} ${lot.unit || ""}`.trim();
  }

  function lotDisplayName(lotId) {
    const lot = lotsMap.get(lotId);
    return lot?.lot_number || shortUuid(lotId);
  }

  function countActiveHoldsForLot(lotId, excludeHoldId = null) {
    return holdsCache.filter(
      (h) => h.lot_id === lotId && !h.released_at && h.hold_id !== excludeHoldId
    ).length;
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
    if (status === 409) return "Conflict: hold is already released or lot is consumed.";
    if (status === 422) return "Validation error: check required fields and length limits.";
    if (status === 404) return "Record not found: refresh and try again.";
    return `Request failed with HTTP ${status}.`;
  }

  // =========================================================
  // VIEW ACTIVATION (leaves app.js completely untouched)
  // =========================================================

  function closeMobileSidebar() {
    sidebarEl?.classList.remove("show");
    sidebarBackdropEl?.classList.remove("show");
    menuToggleEl?.setAttribute("aria-expanded", "false");
  }

  function activateHoldsView({ updateHash = true } = {}) {
    document.querySelectorAll(".spa-view").forEach((section) => {
      section.classList.toggle("is-active", section === viewHoldsSection);
    });

    document.querySelectorAll(".sidebar-nav button.nav-link").forEach((btn) => {
      const isActive = btn === navHoldsBtn;
      btn.classList.toggle("active", isActive);
      if (isActive) btn.setAttribute("aria-current", "page");
      else btn.removeAttribute("aria-current");
    });

    if (breadcrumbCurrentEl) breadcrumbCurrentEl.textContent = "Quality & Holds";

    if (updateHash && window.location.hash !== "#holds") {
      history.replaceState(null, "", "#holds");
    }

    closeMobileSidebar();
    window.scrollTo({ top: 0, behavior: "auto" });
    loadHoldsData({ clearAlerts: true });
  }

  // =========================================================
  // SUMMARY, LOT SELECT & TABLE RENDERING
  // =========================================================

  function updateSummaryStats() {
    const total = holdsCache.length;
    const activeHolds = holdsCache.filter((h) => !h.released_at);
    const activeCount = activeHolds.length;
    const releasedCount = total - activeCount;
    const uniqueLotsHeld = new Set(activeHolds.map((h) => h.lot_id)).size;

    holdsStatTotalEl.textContent = String(total);
    holdsStatActiveEl.textContent = String(activeCount);
    holdsStatReleasedEl.textContent = String(releasedCount);
    holdsStatLotsEl.textContent = String(uniqueLotsHeld);
  }

  function updateSelectedLotInfo() {
    const lotId = holdsLotSelect.value;
    const lot = lotId ? lotsMap.get(lotId) : null;
    if (!lot) {
      holdsLotInfo.textContent = "";
      holdsLotMultiNote.classList.add("d-none");
      return;
    }

    const activeCount = countActiveHoldsForLot(lot.lot_id);
    holdsLotInfo.textContent =
      `Item: ${lot.item_id} · Qty: ${formatQty(lot)} · Status: ${lot.status} · UUID: ${lot.lot_id}`;

    if (String(lot.status || "").toLowerCase() === "hold" || activeCount > 0) {
      holdsLotMultiNote.textContent =
        `Note: ${lot.lot_number || lot.lot_id} already has ${activeCount} active hold record(s). ` +
        "Adding another hold keeps the lot on hold until every active hold record is released.";
      holdsLotMultiNote.classList.remove("d-none");
    } else {
      holdsLotMultiNote.textContent = "";
      holdsLotMultiNote.classList.add("d-none");
    }
  }

  function populateLotSelect(preserveValue = "") {
    holdsLotSelect.textContent = "";

    if (!lotsCache.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "No lots available";
      holdsLotSelect.appendChild(opt);
      holdsLotSelect.disabled = true;
      holdsPlaceReviewBtn.disabled = true;
      updateSelectedLotInfo();
      return;
    }

    const eligible = lotsCache.filter(
      (lot) => String(lot?.status || "").toLowerCase() !== "consumed"
    );

    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = eligible.length
      ? "-- Select a lot to hold --"
      : "No non-consumed lots available";
    holdsLotSelect.appendChild(placeholder);

    for (const lot of lotsCache) {
      const status = String(lot?.status || "").toLowerCase();
      const opt = document.createElement("option");
      opt.value = lot.lot_id;
      const base = `${lot.lot_number || lot.lot_id} (${lot.item_id}) — ${formatQty(lot)} — ${lot.status}`;

      if (status === "consumed") {
        opt.disabled = true;
        opt.textContent = `${base} (consumed — blocked)`;
      } else if (status === "hold") {
        opt.textContent = `${base} (adds extra hold record)`;
      } else {
        opt.textContent = base;
      }
      holdsLotSelect.appendChild(opt);
    }

    holdsLotSelect.disabled = eligible.length === 0;
    holdsPlaceReviewBtn.disabled = eligible.length === 0;
    holdsLotSelect.value =
      preserveValue && eligible.some((l) => l.lot_id === preserveValue) ? preserveValue : "";
    updateSelectedLotInfo();
  }

  function getFilteredHolds() {
    const query = currentSearch.trim().toLowerCase();
    return holdsCache.filter((h) => {
      const isActive = !h.released_at;
      if (currentFilter === "active" && !isActive) return false;
      if (currentFilter === "released" && isActive) return false;
      if (!query) return true;

      const lot = lotsMap.get(h.lot_id);
      const haystack = [
        h.hold_id,
        h.lot_id,
        lot?.lot_number,
        lot?.item_id,
        h.reason,
        h.released_by,
        isActive ? "active" : "released",
      ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();
      return haystack.includes(query);
    });
  }

  function renderEmptyHoldsRow(message) {
    holdsTbody.textContent = "";
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 8;
    td.className = "text-center mfg-muted py-3";
    td.textContent = message;
    tr.appendChild(td);
    holdsTbody.appendChild(tr);
  }

  function appendHoldUuidCell(row, holdId, lotLabel) {
    const td = document.createElement("td");
    const full = String(holdId ?? "");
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
    copyBtn.setAttribute("aria-label", `Copy full hold UUID for ${lotLabel}`);

    copyBtn.addEventListener("click", async () => {
      try {
        await copyText(full);
        copyBtn.textContent = "Copied";
        holdsCopyStatus.textContent = `Copied hold UUID for ${lotLabel}.`;
        setTimeout(() => {
          copyBtn.textContent = "Copy";
        }, 1500);
      } catch {
        holdsCopyStatus.textContent = `Could not copy UUID. Full value: ${full}`;
        showAlert(holdsTableAlert, "warning", `Clipboard unavailable. Full hold UUID: ${full}`);
      }
    });

    wrap.appendChild(shortSpan);
    wrap.appendChild(fullSr);
    wrap.appendChild(copyBtn);
    td.appendChild(wrap);
    row.appendChild(td);
  }

  function renderHolds() {
    const filtered = getFilteredHolds();
    holdsFilterSummary.textContent = `${filtered.length} of ${holdsCache.length}`;

    if (!holdsCache.length) {
      renderEmptyHoldsRow("No hold records found. Use the form above to place a quality hold.");
      return;
    }
    if (!filtered.length) {
      renderEmptyHoldsRow("No hold records match the current filter or search query.");
      return;
    }

    // Show newest holds first for quick operator triage
    const sorted = [...filtered].sort((a, b) => {
      const ta = new Date(a.placed_at || 0).getTime() || 0;
      const tb = new Date(b.placed_at || 0).getTime() || 0;
      return tb - ta;
    });

    holdsTbody.textContent = "";
    for (const hold of sorted) {
      const tr = document.createElement("tr");
      const isActive = !hold.released_at;
      const lot = lotsMap.get(hold.lot_id);
      const lotLabel = lotDisplayName(hold.lot_id);

      appendHoldUuidCell(tr, hold.hold_id, lotLabel);

      const lotTd = document.createElement("td");
      const lotName = document.createElement("strong");
      lotName.textContent = lotLabel;
      lotTd.appendChild(lotName);
      if (lot) {
        const meta = document.createElement("div");
        meta.className = "small mfg-muted";
        meta.textContent = `${lot.item_id} · ${formatQty(lot)} · lot: ${lot.status}`;
        lotTd.appendChild(meta);
      } else {
        const meta = document.createElement("div");
        meta.className = "small font-monospace mfg-muted";
        meta.textContent = hold.lot_id;
        lotTd.appendChild(meta);
      }
      tr.appendChild(lotTd);

      const statusTd = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = isActive ? "status-badge mfg-badge-hold" : "status-badge mfg-badge-released";
      badge.textContent = isActive ? "active" : "released";
      statusTd.appendChild(badge);
      tr.appendChild(statusTd);

      appendCell(tr, hold.reason ?? "-", "mfg-hold-reason-cell");
      appendCell(tr, formatDate(hold.placed_at));
      appendCell(tr, formatDate(hold.released_at));
      appendCell(tr, hold.released_by || "-");

      const actionTd = document.createElement("td");
      const releaseBtn = document.createElement("button");
      releaseBtn.type = "button";
      releaseBtn.className = "btn btn-sm mfg-btn-release";
      releaseBtn.textContent = "Release";

      if (isActive) {
        releaseBtn.setAttribute(
          "aria-label",
          `Release hold record ${shortUuid(hold.hold_id)} for ${lotLabel}`
        );
        releaseBtn.addEventListener("click", () => openReleaseHoldModal(hold, releaseBtn));
      } else {
        releaseBtn.disabled = true;
        releaseBtn.title = "This hold record is already released.";
        releaseBtn.setAttribute(
          "aria-label",
          `Hold record ${shortUuid(hold.hold_id)} for ${lotLabel} is already released.`
        );
      }

      actionTd.appendChild(releaseBtn);
      tr.appendChild(actionTd);
      holdsTbody.appendChild(tr);
    }
  }

  // =========================================================
  // DATA LOADING
  // =========================================================

  async function loadHoldsData({ clearAlerts = true, preserveLotId = "" } = {}) {
    if (clearAlerts) {
      hideAlert(holdsTableAlert);
    }

    const [holdsSettled, lotsSettled] = await Promise.allSettled([
      fetch(`${API_BASE}/holds`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.holds ?? []);
      }),
      fetch(`${API_BASE}/lots`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.lots ?? []);
      }),
    ]);

    const errors = [];

    if (lotsSettled.status === "fulfilled") {
      lotsCache = lotsSettled.value;
      lotsMap.clear();
      for (const lot of lotsCache) {
        if (lot && lot.lot_id) lotsMap.set(lot.lot_id, lot);
      }
      populateLotSelect(preserveLotId || holdsLotSelect.value);
    } else {
      lotsCache = [];
      lotsMap.clear();
      populateLotSelect("");
      errors.push(`lots (${lotsSettled.reason.message})`);
    }

    if (holdsSettled.status === "fulfilled") {
      holdsCache = holdsSettled.value;
      updateSummaryStats();
      renderHolds();
    } else {
      holdsCache = [];
      updateSummaryStats();
      renderEmptyHoldsRow("Could not load hold records.");
      errors.push(`holds (${holdsSettled.reason.message})`);
    }

    if (errors.length && clearAlerts) {
      showAlert(
        holdsTableAlert,
        "warning",
        `Failed to fetch ${errors.join(" and ")} from ${API_BASE}. Confirm Flask is running on :5000.`
      );
    }

    return {
      holdsOk: holdsSettled.status === "fulfilled",
      lotsOk: lotsSettled.status === "fulfilled",
    };
  }

  async function syncGlobalApp() {
    if (typeof window.refreshAll === "function") {
      try {
        await window.refreshAll({ clearAlerts: false });
      } catch {
        // Keep Holds view usable even if global refresh encounters a transient issue.
      }
    }
  }

  // =========================================================
  // PLACE HOLD TWO-STEP FLOW (POST /api/v1/holds)
  // =========================================================

  function showPlaceStep(step) {
    if (step === "confirm") {
      holdsPlaceStepInput.classList.add("d-none");
      holdsPlaceStepConfirm.classList.remove("d-none");
      holdsPlaceConfirmHeading.focus();
    } else {
      holdsPlaceStepConfirm.classList.add("d-none");
      holdsPlaceStepInput.classList.remove("d-none");
    }
  }

  function resetPlaceHoldForm() {
    pendingPlaceHold = null;
    holdsLotSelect.value = "";
    holdsReasonInput.value = "";
    holdsReasonCount.textContent = "0 / 255";
    updateSelectedLotInfo();
    showPlaceStep("input");
  }

  holdsLotSelect.addEventListener("change", () => {
    hideAlert(holdsFormAlert);
    updateSelectedLotInfo();
  });

  holdsReloadLotsBtn.addEventListener("click", async () => {
    hideAlert(holdsFormAlert);
    await loadHoldsData({ clearAlerts: false, preserveLotId: holdsLotSelect.value });
    if (!holdsLotSelect.disabled) holdsLotSelect.focus();
  });

  holdsReasonInput.addEventListener("input", () => {
    holdsReasonCount.textContent = `${holdsReasonInput.value.length} / 255`;
  });

  holdsPlaceClearBtn.addEventListener("click", () => {
    hideAlert(holdsFormAlert);
    resetPlaceHoldForm();
    if (!holdsLotSelect.disabled) holdsLotSelect.focus();
  });

  holdsPlaceReviewBtn.addEventListener("click", () => {
    hideAlert(holdsFormAlert);
    const lotId = holdsLotSelect.value;
    const lot = lotId ? lotsMap.get(lotId) : null;
    const reason = holdsReasonInput.value.trim();

    if (!lot) {
      showAlert(holdsFormAlert, "danger", "Select a lot to place on hold.", true);
      return;
    }
    if (String(lot.status || "").toLowerCase() === "consumed") {
      showAlert(holdsFormAlert, "danger", "Cannot place a consumed lot on hold (HTTP 409).", true);
      return;
    }
    if (!reason) {
      showAlert(holdsFormAlert, "danger", "Hold reason is required (cannot be blank).", true);
      return;
    }
    if (reason.length > 255) {
      showAlert(holdsFormAlert, "danger", "Hold reason must be 255 characters or fewer.", true);
      return;
    }

    pendingPlaceHold = { lot, reason };
    const existingActive = countActiveHoldsForLot(lot.lot_id);
    const lotLabel = lot.lot_number || lot.lot_id;
    holdsPlaceConfirmWarning.textContent =
      existingActive > 0
        ? `Confirming will add another active hold record on ${lotLabel} (${existingActive} active hold(s) already exist). The lot stays blocked under R-02 until all active holds are released.`
        : `Confirming will create a hold record for ${lotLabel} and set its status to "hold". Held lots cannot be consumed, split, merged, or shipped until released (R-02).`;

    holdsPlaceConfirmList.textContent = "";
    appendSummaryRow(holdsPlaceConfirmList, "Lot Number", lotLabel);
    appendSummaryRow(holdsPlaceConfirmList, "Lot UUID", lot.lot_id);
    appendSummaryRow(holdsPlaceConfirmList, "Quantity", formatQty(lot));
    appendSummaryRow(holdsPlaceConfirmList, "Hold Reason", reason);

    showPlaceStep("confirm");
  });

  holdsPlaceBackBtn.addEventListener("click", () => {
    hideAlert(holdsFormAlert);
    showPlaceStep("input");
    holdsReasonInput.focus();
  });

  holdsPlaceConfirmBtn.addEventListener("click", async () => {
    if (!pendingPlaceHold) return;
    hideAlert(holdsFormAlert);

    const { lot, reason } = pendingPlaceHold;
    holdsPlaceConfirmBtn.disabled = true;
    holdsPlaceBackBtn.disabled = true;
    holdsPlaceConfirmBtn.textContent = "Placing Hold...";

    try {
      const response = await fetch(`${API_BASE}/holds`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lot_id: lot.lot_id, reason }),
      });
      const data = await parseJsonSafe(response);

      if (!response.ok) {
        showAlert(
          holdsFormAlert,
          "danger",
          `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`,
          true
        );
        return;
      }

      const holdId = data?.hold_id || "(unknown)";
      const lotLabel = lot.lot_number || lot.lot_id;
      resetPlaceHoldForm();

      const { holdsOk } = await loadHoldsData({ clearAlerts: false });
      await syncGlobalApp();

      if (holdsOk) {
        showAlert(
          holdsFormAlert,
          "success",
          `Hold placed on ${lotLabel} (hold_id: ${holdId}). Lot status is now "hold".`,
          true
        );
      } else {
        showAlert(
          holdsFormAlert,
          "warning",
          `Hold created (hold_id: ${holdId}), but refreshing the holds table failed. Click Refresh.`,
          true
        );
      }
    } catch (err) {
      showAlert(
        holdsFormAlert,
        "danger",
        `Network error reaching ${API_BASE}/holds: ${err.message}. Confirm Flask is running on :5000.`,
        true
      );
    } finally {
      holdsPlaceConfirmBtn.disabled = false;
      holdsPlaceBackBtn.disabled = false;
      holdsPlaceConfirmBtn.textContent = "Confirm Hold";
    }
  });

  // =========================================================
  // RELEASE HOLD RECORD MODAL (PATCH /api/v1/holds/{hold_id}/release)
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

  function openReleaseHoldModal(hold, triggerBtn) {
    if (!releaseModal) {
      showAlert(holdsTableAlert, "danger", "Bootstrap Modal library failed to load.", true);
      return;
    }

    activeHoldRecord = hold;
    activeReleaseTrigger = triggerBtn;
    pendingReleasedBy = "";
    pendingTableAlertFocus = false;

    hideAlert(releaseAlert);
    releaseLotLabelEl.textContent = lotDisplayName(hold.lot_id);
    releaseHoldIdEl.textContent = hold.hold_id ?? "-";
    releaseReasonPreviewEl.textContent = hold.reason ?? "-";

    releaseByInput.value = "";
    releaseByCount.textContent = "0 / 100";
    showReleaseStep("input");
    releaseModal.show();
  }

  releaseByInput.addEventListener("input", () => {
    releaseByCount.textContent = `${releaseByInput.value.length} / 100`;
  });

  releaseReviewBtn.addEventListener("click", () => {
    hideAlert(releaseAlert);
    if (!activeHoldRecord) return;

    const releasedBy = releaseByInput.value.trim();
    if (!releasedBy) {
      showAlert(releaseAlert, "danger", "Released by / QA approver is required (cannot be blank).", true);
      return;
    }
    if (releasedBy.length > 100) {
      showAlert(releaseAlert, "danger", "Released by must be 100 characters or fewer.", true);
      return;
    }

    pendingReleasedBy = releasedBy;
    const lotLabel = lotDisplayName(activeHoldRecord.lot_id);
    const otherActive = countActiveHoldsForLot(
      activeHoldRecord.lot_id,
      activeHoldRecord.hold_id
    );

    releaseConfirmWarning.textContent =
      otherActive > 0
        ? `Confirming will close hold ${shortUuid(activeHoldRecord.hold_id)} only. Because ${otherActive} other active hold record(s) remain on ${lotLabel}, the lot will stay in status "hold".`
        : `Confirming will close hold ${shortUuid(activeHoldRecord.hold_id)} and flip lot ${lotLabel} back to status "released".`;

    releaseConfirmList.textContent = "";
    appendSummaryRow(releaseConfirmList, "Hold ID", activeHoldRecord.hold_id);
    appendSummaryRow(releaseConfirmList, "Lot", lotLabel);
    appendSummaryRow(releaseConfirmList, "Hold Reason", activeHoldRecord.reason ?? "-");
    appendSummaryRow(releaseConfirmList, "Released By", pendingReleasedBy);

    showReleaseStep("confirm");
  });

  releaseBackBtn.addEventListener("click", () => {
    hideAlert(releaseAlert);
    showReleaseStep("input");
    releaseByInput.focus();
  });

  releaseConfirmBtn.addEventListener("click", async () => {
    if (!activeHoldRecord || !pendingReleasedBy) return;
    hideAlert(releaseAlert);

    const holdRef = activeHoldRecord;
    const releasedBy = pendingReleasedBy;
    const lotLabel = lotDisplayName(holdRef.lot_id);
    const otherActiveBefore = countActiveHoldsForLot(holdRef.lot_id, holdRef.hold_id);

    releaseConfirmBtn.disabled = true;
    releaseBackBtn.disabled = true;
    releaseConfirmBtn.textContent = "Releasing...";

    try {
      const response = await fetch(
        `${API_BASE}/holds/${encodeURIComponent(holdRef.hold_id)}/release`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ released_by: releasedBy }),
        }
      );
      const data = await parseJsonSafe(response);

      if (!response.ok) {
        showAlert(
          releaseAlert,
          "danger",
          `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`,
          true
        );
        return;
      }

      pendingTableAlertFocus = true;
      releaseModal.hide();

      const { holdsOk, lotsOk } = await loadHoldsData({ clearAlerts: false });
      await syncGlobalApp();

      const updatedLot = lotsMap.get(holdRef.lot_id);
      const lotOutcome =
        updatedLot?.status === "released"
          ? ` Lot ${lotLabel} is now "released".`
          : otherActiveBefore > 0
            ? ` Lot ${lotLabel} stays on "hold" (${countActiveHoldsForLot(holdRef.lot_id)} active hold(s) remaining).`
            : "";

      if (holdsOk && lotsOk) {
        showAlert(
          holdsTableAlert,
          "success",
          `Released hold ${holdRef.hold_id} by ${releasedBy}.${lotOutcome}`,
          false
        );
      } else {
        showAlert(
          holdsTableAlert,
          "warning",
          `Hold ${holdRef.hold_id} released on the server, but refreshing one or more lists failed. Click Refresh.`,
          false
        );
      }
    } catch (err) {
      showAlert(
        releaseAlert,
        "danger",
        `Network error reaching ${API_BASE}/holds/${holdRef.hold_id}/release: ${err.message}.`,
        true
      );
    } finally {
      releaseConfirmBtn.disabled = false;
      releaseBackBtn.disabled = false;
      releaseConfirmBtn.textContent = "Confirm Release";
    }
  });

  releaseModalEl.addEventListener("shown.bs.modal", () => {
    if (!releaseStepInput.classList.contains("d-none")) releaseByInput.focus();
  });

  releaseModalEl.addEventListener("hidden.bs.modal", () => {
    const trigger = activeReleaseTrigger;
    const focusAlert = pendingTableAlertFocus;

    activeHoldRecord = null;
    activeReleaseTrigger = null;
    pendingReleasedBy = "";
    pendingTableAlertFocus = false;
    releaseByInput.value = "";
    releaseByCount.textContent = "0 / 100";
    hideAlert(releaseAlert);
    showReleaseStep("input");

    if (focusAlert) {
      requestAnimationFrame(() => holdsTableAlert.focus());
    } else if (trigger && trigger.isConnected && !trigger.disabled) {
      requestAnimationFrame(() => trigger.focus());
    }
  });

  // =========================================================
  // NAVIGATION, FILTER & INIT LISTENERS
  // =========================================================

  document.querySelectorAll('[data-holds-nav="true"]').forEach((el) => {
    el.addEventListener("click", () => {
      activateHoldsView({ updateHash: true });
    });
  });

  holdsRefreshBtn.addEventListener("click", async () => {
    await loadHoldsData({ clearAlerts: true });
    await syncGlobalApp();
  });

  holdsFilterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      currentFilter = btn.dataset.holdsFilter || "all";
      holdsFilterBtns.forEach((b) => {
        const isActive = b === btn;
        b.classList.toggle("active", isActive);
        b.setAttribute("aria-pressed", String(isActive));
      });
      renderHolds();
    });
  });

  holdsSearchInput.addEventListener("input", () => {
    currentSearch = holdsSearchInput.value;
    renderHolds();
  });

  window.addEventListener("hashchange", () => {
    if (window.location.hash.replace(/^#/, "").trim() === "holds") {
      activateHoldsView({ updateHash: false });
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    if (window.location.hash.replace(/^#/, "").trim() === "holds") {
      activateHoldsView({ updateHash: false });
    }
  });
})();
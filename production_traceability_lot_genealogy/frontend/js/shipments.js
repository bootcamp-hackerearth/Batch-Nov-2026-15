(() => {
  const API_BASE = "http://127.0.0.1:5000/api/v1";

  // Shell elements shared with index.html / app.js / holds.js / serials.js
  const sidebarEl = document.getElementById("sidebar");
  const sidebarBackdropEl = document.getElementById("sidebar-backdrop");
  const menuToggleEl = document.getElementById("menuToggle");
  const breadcrumbCurrentEl = document.getElementById("breadcrumb-current");
  const navShipmentsBtn = document.getElementById("nav-shipments-btn");
  const navShipmentsCountEl = document.getElementById("nav-shipments-count");
  const viewShipmentsSection = document.getElementById("view-shipments");

  if (!viewShipmentsSection) return;

  // Summary & refresh
  const shipmentsRefreshBtn = document.getElementById("shipments-refresh-btn");
  const statTotalEl = document.getElementById("shipments-stat-total");
  const statLinesEl = document.getElementById("shipments-stat-lines");
  const statCustomersEl = document.getElementById("shipments-stat-customers");
  const statReadyLotsEl = document.getElementById("shipments-stat-ready-lots");

  // Create shipment form (POST /api/v1/shipments)
  const formAlert = document.getElementById("shipments-form-alert");
  const form = document.getElementById("shipment-form");
  const shipIdInput = document.getElementById("ship-id-input");
  const customerInput = document.getElementById("ship-customer-input");
  const shipDateInput = document.getElementById("ship-date-input");
  const reloadRefsBtn = document.getElementById("ship-reload-refs-btn");
  const linesListEl = document.getElementById("ship-lines-list");
  const addLotBtn = document.getElementById("ship-add-lot-btn");
  const addSerialBtn = document.getElementById("ship-add-serial-btn");
  const linesSummaryEl = document.getElementById("ship-lines-summary");
  const submitBtn = document.getElementById("ship-submit-btn");
  const clearBtn = document.getElementById("ship-clear-btn");

  // History list & search
  const filterSummaryEl = document.getElementById("shipments-filter-summary");
  const searchInput = document.getElementById("shipments-search-input");
  const tableAlert = document.getElementById("shipments-table-alert");
  const copyStatusEl = document.getElementById("shipments-copy-status");
  const tbody = document.getElementById("shipments-tbody");

  let shipmentsCache = [];
  let lotsCache = [];
  const lotsMap = new Map();
  let serialsCache = [];
  const serialsMap = new Map();
  let currentSearch = "";
  let lineCounter = 0;

  // =========================================================
  // HELPERS
  // =========================================================

  function getTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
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

  function shortUuid(value) {
    const s = String(value ?? "");
    return s.length > 13 ? `${s.slice(0, 8)}...${s.slice(-4)}` : s;
  }

  function canShipLot(lot) {
    const st = String(lot?.status || "").toLowerCase();
    const qtyMilli = toMilli(lot?.quantity);
    return (st === "available" || st === "released") && Number.isFinite(qtyMilli) && qtyMilli > 0;
  }

  function canShipSerial(serial) {
    return String(serial?.status || "").toLowerCase() === "produced";
  }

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
    if (status === 409) return "Conflict: held lot (R-02), duplicate ship_id, or invalid serial reference.";
    if (status === 422) return "Validation error: check customer ID, date, line values, and lot balance.";
    if (status === 404) return "Referenced lot not found.";
    return `Request failed with HTTP ${status}.`;
  }

  // =========================================================
  // VIEW ACTIVATION (coexists with untouched app/holds/serials)
  // =========================================================

  function closeMobileSidebar() {
    sidebarEl?.classList.remove("show");
    sidebarBackdropEl?.classList.remove("show");
    menuToggleEl?.setAttribute("aria-expanded", "false");
  }

  function activateShipmentsView({ updateHash = true } = {}) {
    document.querySelectorAll(".spa-view").forEach((section) => {
      section.classList.toggle("is-active", section === viewShipmentsSection);
    });

    document.querySelectorAll(".sidebar-nav button.nav-link").forEach((btn) => {
      const isActive = btn === navShipmentsBtn;
      btn.classList.toggle("active", isActive);
      if (isActive) btn.setAttribute("aria-current", "page");
      else btn.removeAttribute("aria-current");
    });

    if (breadcrumbCurrentEl) breadcrumbCurrentEl.textContent = "Shipments";

    if (updateHash && window.location.hash !== "#shipments") {
      history.replaceState(null, "", "#shipments");
    }

    closeMobileSidebar();
    window.scrollTo({ top: 0, behavior: "auto" });
    loadShipmentsData({ clearAlerts: true });
  }

  // =========================================================
  // DYNAMIC SHIPMENT LINE BUILDER
  // =========================================================

  function fillLotOptions(selectEl, preserveValue = "") {
    selectEl.textContent = "";
    if (!lotsCache.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "No lots available";
      selectEl.appendChild(opt);
      selectEl.disabled = true;
      return;
    }

    const eligible = lotsCache.filter(canShipLot);
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = eligible.length
      ? "-- Select an eligible lot --"
      : "No shippable lots (all held or consumed)";
    selectEl.appendChild(placeholder);

    for (const lot of lotsCache) {
      const opt = document.createElement("option");
      const qtyText = `${formatMilli(toMilli(lot.quantity))} ${lot.unit || ""}`.trim();
      const base = `${lot.lot_number || shortUuid(lot.lot_id)} (${lot.item_id}) — ${qtyText} — ${lot.status}`;
      opt.value = lot.lot_id;
      if (canShipLot(lot)) {
        opt.textContent = base;
      } else {
        opt.disabled = true;
        const reason = String(lot.status || "").toLowerCase() === "hold" ? "blocked R-02" : "unavailable";
        opt.textContent = `${base} (${reason})`;
      }
      selectEl.appendChild(opt);
    }

    selectEl.disabled = eligible.length === 0;
    selectEl.value =
      preserveValue && eligible.some((l) => l.lot_id === preserveValue) ? preserveValue : "";
  }

  function fillSerialOptions(selectEl, preserveValue = "") {
    selectEl.textContent = "";
    if (!serialsCache.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "No serials registered";
      selectEl.appendChild(opt);
      selectEl.disabled = true;
      return;
    }

    const eligible = serialsCache.filter(canShipSerial);
    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = eligible.length
      ? "-- Select a produced serial --"
      : "No produced serials available to ship";
    selectEl.appendChild(placeholder);

    for (const serial of serialsCache) {
      const opt = document.createElement("option");
      opt.value = serial.serial_no;
      const base = `${serial.serial_no} (${serial.item_id}) — ${serial.status}`;
      if (canShipSerial(serial)) {
        opt.textContent = base;
      } else {
        opt.disabled = true;
        opt.textContent = `${base} (unavailable)`;
      }
      selectEl.appendChild(opt);
    }

    selectEl.disabled = eligible.length === 0;
    selectEl.value =
      preserveValue && eligible.some((s) => s.serial_no === preserveValue) ? preserveValue : "";
  }

  function refreshAllLineSelects() {
    linesListEl.querySelectorAll(".mfg-ship-line-row").forEach((row) => {
      const select = row.querySelector(".ship-line-ref");
      const qtyInput = row.querySelector(".ship-line-qty");
      if (!select) return;
      const prev = select.value;
      if (row.dataset.lineType === "lot") {
        fillLotOptions(select, prev);
        const lot = lotsMap.get(select.value);
        if (lot && qtyInput) {
          qtyInput.max = (toMilli(lot.quantity) / 1000).toFixed(3);
        } else if (qtyInput) {
          qtyInput.removeAttribute("max");
        }
      } else {
        fillSerialOptions(select, prev);
      }
    });
    updateLinesSummary();
  }

  function updateRemoveButtons() {
    const rows = Array.from(linesListEl.querySelectorAll(".mfg-ship-line-row"));
    rows.forEach((row, idx) => {
      const removeBtn = row.querySelector(".ship-line-remove-btn");
      const badge = row.querySelector(".ship-line-index");
      const kind = row.dataset.lineType === "serial" ? "Serial" : "Lot";
      if (badge) badge.textContent = `Line ${idx + 1} · ${kind}`;
      if (removeBtn) {
        if (rows.length > 1) {
          removeBtn.classList.remove("d-none");
          removeBtn.setAttribute("aria-label", `Remove ${kind} line ${idx + 1}`);
        } else {
          removeBtn.classList.add("d-none");
        }
      }
    });
  }

  function updateLinesSummary() {
    const rows = Array.from(linesListEl.querySelectorAll(".mfg-ship-line-row"));
    const lotTotals = new Map();
    const seenSerials = new Set();
    let lotLines = 0;
    let serialLines = 0;
    let warning = "";

    for (const row of rows) {
      const type = row.dataset.lineType;
      const refVal = row.querySelector(".ship-line-ref")?.value || "";
      const qtyRaw = row.querySelector(".ship-line-qty")?.value.trim() || "";

      if (type === "lot") {
        lotLines += 1;
        if (refVal && hasAtMostThreeDecimals(qtyRaw)) {
          const qtyMilli = toMilli(qtyRaw);
          if (Number.isFinite(qtyMilli) && qtyMilli > 0) {
            lotTotals.set(refVal, (lotTotals.get(refVal) || 0) + qtyMilli);
          }
        }
      } else {
        serialLines += 1;
        if (refVal) {
          if (seenSerials.has(refVal) && !warning) {
            warning = `Duplicate serial selected: ${refVal}.`;
          }
          seenSerials.add(refVal);
        }
      }
    }

    if (!warning) {
      for (const [lotId, requestedMilli] of lotTotals.entries()) {
        const lot = lotsMap.get(lotId);
        if (!lot) continue;
        const availMilli = toMilli(lot.quantity);
        if (requestedMilli > availMilli) {
          warning = `${lot.lot_number || shortUuid(lotId)} requests ${formatMilli(requestedMilli)} ${lot.unit || ""}, exceeding available ${formatMilli(availMilli)} ${lot.unit || ""}.`;
          break;
        }
      }
    }

    if (warning) {
      linesSummaryEl.className = "small fw-semibold mfg-text-err";
      linesSummaryEl.textContent = warning;
    } else {
      linesSummaryEl.className = "small fw-semibold mfg-muted";
      linesSummaryEl.textContent = `${rows.length} line(s): ${lotLines} lot, ${serialLines} serial`;
    }
  }

  function addLineRow(type = "lot", focusSelect = false) {
    lineCounter += 1;
    const idSuffix = lineCounter;
    const isSerial = type === "serial";

    const row = document.createElement("div");
    row.className = "mfg-ship-line-row";
    row.dataset.lineType = isSerial ? "serial" : "lot";

    const head = document.createElement("div");
    head.className = "d-flex justify-content-between align-items-center gap-2 mb-2";

    const idxBadge = document.createElement("span");
    idxBadge.className = `status-badge ${isSerial ? "processing" : "mfg-badge-available"} ship-line-index`;

    const removeBtn = document.createElement("button");
    removeBtn.type = "button";
    removeBtn.className = "btn btn-sm mfg-btn-remove ship-line-remove-btn";
    removeBtn.textContent = "Remove";
    removeBtn.addEventListener("click", () => {
      row.remove();
      updateRemoveButtons();
      updateLinesSummary();
      (isSerial ? addSerialBtn : addLotBtn).focus();
    });

    head.appendChild(idxBadge);
    head.appendChild(removeBtn);

    const grid = document.createElement("div");
    grid.className = "mfg-ship-line-grid";

    // Reference select (lot or serial)
    const refWrap = document.createElement("div");
    const refLabel = document.createElement("label");
    refLabel.className = "form-label small mb-1";
    refLabel.setAttribute("for", `ship-line-ref-${idSuffix}`);
    refLabel.textContent = isSerial ? "Serial Number *" : "Material Lot *";

    const selectEl = document.createElement("select");
    selectEl.id = `ship-line-ref-${idSuffix}`;
    selectEl.className = "form-select form-select-sm ship-line-ref";
    selectEl.required = true;

    // Qty input
    const qtyWrap = document.createElement("div");
    const qtyLabel = document.createElement("label");
    qtyLabel.className = "form-label small mb-1";
    qtyLabel.setAttribute("for", `ship-line-qty-${idSuffix}`);
    qtyLabel.textContent = "Qty *";

    const qtyInput = document.createElement("input");
    qtyInput.id = `ship-line-qty-${idSuffix}`;
    qtyInput.type = "number";
    qtyInput.className = "form-control form-control-sm ship-line-qty";
    qtyInput.required = true;
    qtyInput.min = "0.001";
    qtyInput.step = "0.001";
    qtyInput.placeholder = isSerial ? "1.000" : "0.000";
    if (isSerial) qtyInput.value = "1";

    if (isSerial) {
      fillSerialOptions(selectEl);
    } else {
      fillLotOptions(selectEl);
    }

    selectEl.addEventListener("change", () => {
      if (!isSerial) {
        const lot = lotsMap.get(selectEl.value);
        if (lot) {
          qtyInput.max = (toMilli(lot.quantity) / 1000).toFixed(3);
        } else {
          qtyInput.removeAttribute("max");
        }
      }
      updateLinesSummary();
    });
    qtyInput.addEventListener("input", updateLinesSummary);

    refWrap.appendChild(refLabel);
    refWrap.appendChild(selectEl);
    qtyWrap.appendChild(qtyLabel);
    qtyWrap.appendChild(qtyInput);
    grid.appendChild(refWrap);
    grid.appendChild(qtyWrap);

    row.appendChild(head);
    row.appendChild(grid);
    linesListEl.appendChild(row);

    updateRemoveButtons();
    updateLinesSummary();
    if (focusSelect && !selectEl.disabled) selectEl.focus();
  }

  function collectValidatedLines() {
    const rows = Array.from(linesListEl.querySelectorAll(".mfg-ship-line-row"));
    if (!rows.length) {
      return { error: "Add at least one lot or serial line to create a shipment." };
    }

    const payloadLines = [];
    const lotTotals = new Map();
    const seenSerials = new Set();

    for (let i = 0; i < rows.length; i += 1) {
      const row = rows[i];
      const lineNo = i + 1;
      const type = row.dataset.lineType;
      const refVal = row.querySelector(".ship-line-ref")?.value.trim() || "";
      const qtyRaw = row.querySelector(".ship-line-qty")?.value.trim() || "";

      if (!refVal) {
        return { error: `Line ${lineNo}: select a ${type === "serial" ? "serial number" : "lot"}.` };
      }
      if (!hasAtMostThreeDecimals(qtyRaw)) {
        return { error: `Line ${lineNo}: quantity must be a positive number with at most 3 decimal places.` };
      }
      const qtyMilli = toMilli(qtyRaw);
      if (!Number.isFinite(qtyMilli) || qtyMilli <= 0) {
        return { error: `Line ${lineNo}: quantity must be greater than 0.` };
      }

      if (type === "lot") {
        const lot = lotsMap.get(refVal);
        if (!lot) return { error: `Line ${lineNo}: selected lot no longer exists. Click Reload Lists.` };
        if (String(lot.status || "").toLowerCase() === "hold") {
          return { error: `Line ${lineNo}: lot ${lot.lot_number || refVal} is on hold and cannot be shipped (R-02).` };
        }
        const totalForLot = (lotTotals.get(refVal) || 0) + qtyMilli;
        const availMilli = toMilli(lot.quantity);
        if (totalForLot > availMilli) {
          return {
            error: `Lot ${lot.lot_number || refVal}: total requested ${formatMilli(totalForLot)} ${lot.unit || ""} exceeds available ${formatMilli(availMilli)} ${lot.unit || ""}.`,
          };
        }
        lotTotals.set(refVal, totalForLot);
        payloadLines.push({ lot_id: refVal, qty: qtyMilli / 1000 });
      } else {
        if (seenSerials.has(refVal)) {
          return { error: `Serial ${refVal} is listed more than once in this shipment.` };
        }
        seenSerials.add(refVal);
        payloadLines.push({ serial_no: refVal, qty: qtyMilli / 1000 });
      }
    }

    return { lines: payloadLines };
  }

  // =========================================================
  // SUMMARY & TABLE RENDERING
  // =========================================================

  function updateSummaryStats() {
    const totalShipments = shipmentsCache.length;
    let totalLines = 0;
    const customers = new Set();
    for (const s of shipmentsCache) {
      if (s.customer_id) customers.add(s.customer_id);
      if (Array.isArray(s.lines)) totalLines += s.lines.length;
    }
    const readyLots = lotsCache.filter(canShipLot).length;

    statTotalEl.textContent = String(totalShipments);
    statLinesEl.textContent = String(totalLines);
    statCustomersEl.textContent = String(customers.size);
    statReadyLotsEl.textContent = String(readyLots);
    if (navShipmentsCountEl) navShipmentsCountEl.textContent = String(totalShipments);
  }

  function getFilteredShipments() {
    const q = currentSearch.trim().toLowerCase();
    if (!q) return shipmentsCache;
    return shipmentsCache.filter((s) => {
      const lineParts = Array.isArray(s.lines)
        ? s.lines.flatMap((line) => {
            const lot = line.lot_id ? lotsMap.get(line.lot_id) : null;
            return [line.lot_id, lot?.lot_number, line.serial_no];
          })
        : [];
      return [s.ship_id, s.customer_id, s.ship_date, ...lineParts]
        .filter(Boolean)
        .join(" ")
        .toLowerCase()
        .includes(q);
    });
  }

  function renderEmptyRow(message) {
    tbody.textContent = "";
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.colSpan = 5;
    td.className = "text-center mfg-muted py-3";
    td.textContent = message;
    tr.appendChild(td);
    tbody.appendChild(tr);
  }

  function renderShipments() {
    const filtered = getFilteredShipments();
    filterSummaryEl.textContent = `${filtered.length} of ${shipmentsCache.length}`;

    if (!shipmentsCache.length) {
      renderEmptyRow("No shipments recorded yet. Use the form above to dispatch the first shipment.");
      return;
    }
    if (!filtered.length) {
      renderEmptyRow("No shipments match the current search query.");
      return;
    }

    const sorted = [...filtered].sort((a, b) => {
      const dateCmp = String(b.ship_date || "").localeCompare(String(a.ship_date || ""));
      if (dateCmp !== 0) return dateCmp;
      return String(b.ship_id || "").localeCompare(String(a.ship_id || ""));
    });

    tbody.textContent = "";
    for (const shipment of sorted) {
      const tr = document.createElement("tr");

      // Ship ID + Copy
      const idTd = document.createElement("td");
      const idWrap = document.createElement("div");
      idWrap.className = "d-flex align-items-center gap-2";

      const idSpan = document.createElement("span");
      idSpan.className = "font-monospace small fw-semibold";
      idSpan.textContent = shipment.ship_id ?? "-";

      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "mfg-copy-btn";
      copyBtn.textContent = "Copy";
      copyBtn.setAttribute("aria-label", `Copy shipment ID ${shipment.ship_id}`);
      copyBtn.addEventListener("click", async () => {
        try {
          await copyText(shipment.ship_id);
          copyBtn.textContent = "Copied";
          copyStatusEl.textContent = `Copied shipment ID ${shipment.ship_id}.`;
          setTimeout(() => {
            copyBtn.textContent = "Copy";
          }, 1500);
        } catch {
          copyStatusEl.textContent = `Clipboard unavailable for ${shipment.ship_id}.`;
          showAlert(tableAlert, "warning", `Clipboard unavailable. Ship ID: ${shipment.ship_id}`);
        }
      });

      idWrap.appendChild(idSpan);
      idWrap.appendChild(copyBtn);
      idTd.appendChild(idWrap);
      tr.appendChild(idTd);

      appendCell(tr, shipment.customer_id ?? "-", "font-monospace small");
      appendCell(tr, shipment.ship_date ?? "-");

      const lines = Array.isArray(shipment.lines) ? shipment.lines : [];
      appendCell(tr, String(lines.length), "text-end font-monospace");

      const detailTd = document.createElement("td");
      if (!lines.length) {
        detailTd.textContent = "-";
      } else {
        const list = document.createElement("div");
        list.className = "mfg-ship-detail-list";
        for (const line of lines) {
          const chip = document.createElement("span");
          chip.className = "mfg-ship-detail-chip";
          const qtyText = formatMilli(toMilli(line.qty));
          if (line.serial_no) {
            chip.textContent = `Serial: ${line.serial_no} × ${qtyText}`;
          } else if (line.lot_id) {
            const lot = lotsMap.get(line.lot_id);
            const lotLabel = lot?.lot_number || shortUuid(line.lot_id);
            const unit = lot?.unit ? ` ${lot.unit}` : "";
            chip.textContent = `Lot: ${lotLabel} × ${qtyText}${unit}`;
            chip.title = `lot_id: ${line.lot_id}`;
          } else {
            chip.textContent = `Qty: ${qtyText}`;
          }
          list.appendChild(chip);
        }
        detailTd.appendChild(list);
      }
      tr.appendChild(detailTd);

      tbody.appendChild(tr);
    }
  }

  // =========================================================
  // DATA LOADING
  // =========================================================

  async function loadShipmentsData({ clearAlerts = true } = {}) {
    if (clearAlerts) hideAlert(tableAlert);

    const [shipRes, lotsRes, serialsRes] = await Promise.allSettled([
      fetch(`${API_BASE}/shipments`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.shipments ?? []);
      }),
      fetch(`${API_BASE}/lots`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.lots ?? []);
      }),
      fetch(`${API_BASE}/serials`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.serials ?? []);
      }),
    ]);

    const errors = [];

    if (lotsRes.status === "fulfilled") {
      lotsCache = lotsRes.value;
      lotsMap.clear();
      for (const lot of lotsCache) {
        if (lot && lot.lot_id) lotsMap.set(lot.lot_id, lot);
      }
    } else {
      lotsCache = [];
      lotsMap.clear();
      errors.push(`lots (${lotsRes.reason.message})`);
    }

    if (serialsRes.status === "fulfilled") {
      serialsCache = serialsRes.value;
      serialsMap.clear();
      for (const s of serialsCache) {
        if (s && s.serial_no) serialsMap.set(s.serial_no, s);
      }
    } else {
      serialsCache = [];
      serialsMap.clear();
      errors.push(`serials (${serialsRes.reason.message})`);
    }

    if (shipRes.status === "fulfilled") {
      shipmentsCache = shipRes.value;
      renderShipments();
    } else {
      shipmentsCache = [];
      renderEmptyRow("Could not load shipments.");
      errors.push(`shipments (${shipRes.reason.message})`);
    }

    refreshAllLineSelects();
    updateSummaryStats();

    if (errors.length && clearAlerts) {
      showAlert(
        tableAlert,
        "warning",
        `Failed to fetch ${errors.join(", ")} from ${API_BASE}. Confirm Flask is running on :5000.`
      );
    }

    return {
      shipmentsOk: shipRes.status === "fulfilled",
      lotsOk: lotsRes.status === "fulfilled",
      serialsOk: serialsRes.status === "fulfilled",
    };
  }

  async function syncGlobalApp() {
    if (typeof window.refreshAll === "function") {
      try {
        await window.refreshAll({ clearAlerts: false });
      } catch {
        // Keep Shipments view responsive if global refresh encounters a transient issue.
      }
    }
  }

  function resetShipmentForm() {
    linesListEl.textContent = "";
    shipDateInput.value = getTodayIso();
    addLineRow("lot", false);
  }

  // =========================================================
  // EVENT LISTENERS
  // =========================================================

  document.querySelectorAll('[data-shipments-nav="true"]').forEach((el) => {
    el.addEventListener("click", () => activateShipmentsView({ updateHash: true }));
  });

  shipmentsRefreshBtn.addEventListener("click", () => loadShipmentsData({ clearAlerts: true }));
  reloadRefsBtn.addEventListener("click", () => loadShipmentsData({ clearAlerts: false }));

  addLotBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    addLineRow("lot", true);
  });

  addSerialBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    addLineRow("serial", true);
  });

  searchInput.addEventListener("input", () => {
    currentSearch = searchInput.value;
    renderShipments();
  });

  form.addEventListener("reset", () => {
    hideAlert(formAlert);
    setTimeout(resetShipmentForm, 0);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideAlert(formAlert);

    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const linesResult = collectValidatedLines();
    if (linesResult.error) {
      showAlert(formAlert, "danger", linesResult.error, true);
      return;
    }

    const customShipId = shipIdInput.value.trim();
    const customerId = customerInput.value.trim();
    const shipDate = shipDateInput.value.trim();

    const payload = {
      customer_id: customerId,
      lines: linesResult.lines,
    };
    if (customShipId) payload.ship_id = customShipId;
    if (shipDate) payload.ship_date = shipDate;

    submitBtn.disabled = true;
    submitBtn.textContent = "Dispatching...";

    try {
      const response = await fetch(`${API_BASE}/shipments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await parseJsonSafe(response);

      if (!response.ok) {
        showAlert(
          formAlert,
          "danger",
          `HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`,
          true
        );
        return;
      }

      const createdShipId = data?.ship_id || customShipId || "(generated)";
      const createdDate = data?.ship_date || shipDate || "today";
      const lineCount = Array.isArray(data?.lines) ? data.lines.length : payload.lines.length;

      form.reset();
      await loadShipmentsData({ clearAlerts: false });
      await syncGlobalApp();
      document.dispatchEvent(new CustomEvent("mfg:shipments-updated", { detail: { ship_id: createdShipId } }));

      showAlert(
        formAlert,
        "success",
        `Shipment created (ship_id: ${createdShipId}, customer_id: ${customerId}, ship_date: ${createdDate}, lines: ${lineCount}).`,
        true
      );
    } catch (err) {
      showAlert(
        formAlert,
        "danger",
        `Network error reaching ${API_BASE}/shipments: ${err.message}. Confirm Flask is running on :5000.`,
        true
      );
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Create Shipment";
    }
  });

  window.addEventListener("hashchange", () => {
    if (window.location.hash.replace(/^#/, "").trim() === "shipments") {
      activateShipmentsView({ updateHash: false });
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    if (!shipDateInput.value) shipDateInput.value = getTodayIso();
    addLineRow("lot", false);
    loadShipmentsData({ clearAlerts: false });
    if (window.location.hash.replace(/^#/, "").trim() === "shipments") {
      activateShipmentsView({ updateHash: false });
    }
  });
})();
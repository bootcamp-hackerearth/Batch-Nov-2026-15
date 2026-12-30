(() => {
  const API_BASE = "http://127.0.0.1:5000/api/v1";

  // Shell elements shared with index.html / app.js / holds.js
  const sidebarEl = document.getElementById("sidebar");
  const sidebarBackdropEl = document.getElementById("sidebar-backdrop");
  const menuToggleEl = document.getElementById("menuToggle");
  const breadcrumbCurrentEl = document.getElementById("breadcrumb-current");
  const navSerialsBtn = document.getElementById("nav-serials-btn");
  const navSerialsCountEl = document.getElementById("nav-serials-count");
  const viewSerialsSection = document.getElementById("view-serials");

  if (!viewSerialsSection) return;

  // Summary & refresh
  const serialsRefreshBtn = document.getElementById("serials-refresh-btn");
  const statTotalEl = document.getElementById("serials-stat-total");
  const statProducedEl = document.getElementById("serials-stat-produced");
  const statShippedEl = document.getElementById("serials-stat-shipped");
  const statOtherEl = document.getElementById("serials-stat-other");

  // Registration form (POST /api/v1/serials)
  const formAlert = document.getElementById("serials-form-alert");
  const form = document.getElementById("serial-form");
  const serialNoInput = document.getElementById("serial-no");
  const calcBtn = document.getElementById("serial-calc-btn");
  const suggestBtn = document.getElementById("serial-suggest-btn");
  const checkStatusEl = document.getElementById("serial-check-status");
  const poSelect = document.getElementById("serial-po-id");
  const reloadPosBtn = document.getElementById("serial-reload-pos-btn");
  const poInfoEl = document.getElementById("serial-po-info");
  const itemIdInput = document.getElementById("serial-item-id");
  const submitBtn = document.getElementById("serial-submit-btn");
  const clearBtn = document.getElementById("serial-clear-btn");

  // List, filter & search
  const filterBtns = Array.from(
    document.querySelectorAll("#serials-filter-group .mfg-filter-btn[data-serials-filter]")
  );
  const filterSummaryEl = document.getElementById("serials-filter-summary");
  const searchInput = document.getElementById("serials-search-input");
  const tableAlert = document.getElementById("serials-table-alert");
  const copyStatusEl = document.getElementById("serials-copy-status");
  const tbody = document.getElementById("serials-tbody");

  let serialsCache = [];
  let ordersCache = [];
  const ordersMap = new Map();
  let currentFilter = "all";
  let currentSearch = "";

  // =========================================================
  // CHECK-DIGIT HELPERS (mirrors traceability/serials/check_digit.py)
  // =========================================================

  function calculateCheckDigit(prefix) {
    const digits = String(prefix ?? "").match(/\d/g);
    if (!digits || !digits.length) return null;
    const sum = digits.reduce((acc, ch) => acc + Number(ch), 0);
    return sum % 10;
  }

  function isValidCalendarDate(yyyymmdd) {
    if (!/^\d{8}$/.test(yyyymmdd)) return false;
    const year = Number(yyyymmdd.slice(0, 4));
    const month = Number(yyyymmdd.slice(4, 6));
    const day = Number(yyyymmdd.slice(6, 8));
    if (month < 1 || month > 12 || day < 1 || day > 31) return false;
    const d = new Date(Date.UTC(year, month - 1, day));
    return (
      d.getUTCFullYear() === year &&
      d.getUTCMonth() + 1 === month &&
      d.getUTCDate() === day
    );
  }

  function inspectSerial(rawValue) {
    const value = String(rawValue ?? "").trim();
    if (!value) return { state: "empty", message: "" };
    if (value.length > 64) {
      return { state: "err", message: "Serial number exceeds 64 characters." };
    }

    const parts = value.split("-");
    if (parts.length === 3) {
      const [prod, dateStr, seq] = parts;
      if (/^[A-Za-z0-9]+$/.test(prod) && isValidCalendarDate(dateStr) && /^\d{6}$/.test(seq)) {
        const prefix = `${prod}-${dateStr}-${seq}`;
        const cd = calculateCheckDigit(prefix);
        return {
          state: "incomplete",
          expected: cd,
          message: `Missing check digit. Click "Compute Check Digit" to append -${cd}.`,
        };
      }
      return {
        state: "err",
        message: "Format must be PRODUCT-YYYYMMDD-NNNNNN-C (real date, 6-digit sequence).",
      };
    }

    if (parts.length !== 4) {
      return {
        state: "err",
        message: "Expected 4 hyphen-separated parts: PRODUCT-YYYYMMDD-NNNNNN-C.",
      };
    }

    const [prod, dateStr, seq, check] = parts;
    if (!/^[A-Za-z0-9]+$/.test(prod)) {
      return { state: "err", message: "Product code must contain letters and digits only." };
    }
    if (!isValidCalendarDate(dateStr)) {
      return { state: "err", message: `Invalid calendar date "${dateStr}" (expected YYYYMMDD).` };
    }
    if (!/^\d{6}$/.test(seq)) {
      return { state: "err", message: "Sequence number must be exactly 6 digits (e.g., 000001)." };
    }
    if (!/^\d$/.test(check)) {
      return { state: "err", message: "Check digit must be a single digit (0–9)." };
    }

    const prefix = `${prod}-${dateStr}-${seq}`;
    const expected = calculateCheckDigit(prefix);
    if (Number(check) === expected) {
      return {
        state: "ok",
        expected,
        message: `Valid mod-10 check digit (-${expected}). Ready to submit.`,
      };
    }
    return {
      state: "err",
      expected,
      message: `Check digit mismatch: entered ${check}, expected ${expected}. Flask will return HTTP 422 (R-08).`,
    };
  }

  function updateCheckStatus() {
    const info = inspectSerial(serialNoInput.value);
    if (info.state === "empty") {
      checkStatusEl.className = "small fw-semibold mfg-muted mt-1";
      checkStatusEl.textContent = "";
    } else if (info.state === "ok") {
      checkStatusEl.className = "small fw-semibold mfg-text-ok mt-1";
      checkStatusEl.textContent = info.message;
    } else if (info.state === "incomplete") {
      checkStatusEl.className = "small fw-semibold mfg-muted mt-1";
      checkStatusEl.textContent = info.message;
    } else {
      checkStatusEl.className = "small fw-semibold mfg-text-err mt-1";
      checkStatusEl.textContent = info.message;
    }
  }

  function getTodayCompact() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}${m}${d}`;
  }

  function suggestNextSerial() {
    let maxSeq = 0;
    for (const s of serialsCache) {
      const parts = String(s?.serial_no || "").split("-");
      if (parts.length === 4 && /^\d{6}$/.test(parts[2])) {
        const n = Number(parts[2]);
        if (n > maxSeq) maxSeq = n;
      }
    }
    const nextSeq = String(maxSeq + 1).padStart(6, "0");
    const prefix = `PROD-${getTodayCompact()}-${nextSeq}`;
    const cd = calculateCheckDigit(prefix);
    serialNoInput.value = `${prefix}-${cd}`;
    updateCheckStatus();
    serialNoInput.focus();
  }

  // =========================================================
  // GENERAL HELPERS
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

  function formatDate(value) {
    if (!value) return "-";
    const d = new Date(value);
    return Number.isNaN(d.getTime()) ? String(value) : d.toLocaleString();
  }

  function serialStatusClass(status) {
    switch (String(status || "").toLowerCase()) {
      case "produced":
        return "status-badge mfg-badge-available";
      case "shipped":
        return "status-badge processing";
      case "recalled":
        return "status-badge mfg-badge-hold";
      case "scrapped":
        return "status-badge mfg-badge-consumed";
      default:
        return "status-badge mfg-badge-finished";
    }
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
    if (status === 409) return "Conflict: serial number is already registered.";
    if (status === 422) return "Validation error: check format and mod-10 check digit (R-08).";
    if (status === 404) return "Production order not found.";
    return `Request failed with HTTP ${status}.`;
  }

  // =========================================================
  // VIEW ACTIVATION (coexists with untouched app.js & holds.js)
  // =========================================================

  function closeMobileSidebar() {
    sidebarEl?.classList.remove("show");
    sidebarBackdropEl?.classList.remove("show");
    menuToggleEl?.setAttribute("aria-expanded", "false");
  }

  function activateSerialsView({ updateHash = true } = {}) {
    document.querySelectorAll(".spa-view").forEach((section) => {
      section.classList.toggle("is-active", section === viewSerialsSection);
    });

    document.querySelectorAll(".sidebar-nav button.nav-link").forEach((btn) => {
      const isActive = btn === navSerialsBtn;
      btn.classList.toggle("active", isActive);
      if (isActive) btn.setAttribute("aria-current", "page");
      else btn.removeAttribute("aria-current");
    });

    if (breadcrumbCurrentEl) breadcrumbCurrentEl.textContent = "Serial Tracking";

    if (updateHash && window.location.hash !== "#serials") {
      history.replaceState(null, "", "#serials");
    }

    closeMobileSidebar();
    window.scrollTo({ top: 0, behavior: "auto" });
    loadSerialsData({ clearAlerts: true });
  }

  // =========================================================
  // RENDERING: SUMMARY, PO SELECT & TABLE
  // =========================================================

  function updateSummaryStats() {
    const total = serialsCache.length;
    let produced = 0;
    let shipped = 0;
    let other = 0;

    for (const s of serialsCache) {
      const st = String(s?.status || "").toLowerCase();
      if (st === "produced") produced += 1;
      else if (st === "shipped") shipped += 1;
      else other += 1;
    }

    statTotalEl.textContent = String(total);
    statProducedEl.textContent = String(produced);
    statShippedEl.textContent = String(shipped);
    statOtherEl.textContent = String(other);
    if (navSerialsCountEl) navSerialsCountEl.textContent = String(total);
  }

  function updateSelectedPoInfo() {
    const poId = poSelect.value;
    const po = poId ? ordersMap.get(poId) : null;
    if (!po) {
      poInfoEl.textContent = "";
      return;
    }
    const statusLabel = po.finished_at ? "finished" : "open";
    poInfoEl.textContent = `Output Item: ${po.item_id} · Planned: ${po.qty_planned} · Good: ${po.qty_good} · Status: ${statusLabel}`;
    if (!itemIdInput.value.trim() && po.item_id) {
      itemIdInput.value = po.item_id;
    }
  }

  function populatePoSelect(preservePoId = "") {
    poSelect.textContent = "";
    if (!ordersCache.length) {
      const opt = document.createElement("option");
      opt.value = "";
      opt.textContent = "No production orders found";
      poSelect.appendChild(opt);
      poSelect.disabled = true;
      updateSelectedPoInfo();
      return;
    }

    const placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = "-- Select a production order --";
    poSelect.appendChild(placeholder);

    for (const po of ordersCache) {
      const opt = document.createElement("option");
      opt.value = po.po_id;
      const state = po.finished_at ? "finished" : "open";
      opt.textContent = `${po.po_id} — ${po.item_id} (${state})`;
      poSelect.appendChild(opt);
    }

    poSelect.disabled = false;
    poSelect.value =
      preservePoId && ordersMap.has(preservePoId) ? preservePoId : "";
    updateSelectedPoInfo();
  }

  function getFilteredSerials() {
    const q = currentSearch.trim().toLowerCase();
    return serialsCache.filter((s) => {
      const st = String(s?.status || "").toLowerCase();
      if (currentFilter !== "all" && st !== currentFilter) return false;
      if (!q) return true;
      return [s.serial_no, s.item_id, s.po_id, s.status]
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
    td.colSpan = 6;
    td.className = "text-center mfg-muted py-3";
    td.textContent = message;
    tr.appendChild(td);
    tbody.appendChild(tr);
  }

  function renderSerials() {
    const filtered = getFilteredSerials();
    filterSummaryEl.textContent = `${filtered.length} of ${serialsCache.length}`;

    if (!serialsCache.length) {
      renderEmptyRow("No serials registered yet. Use the form above to register the first serial.");
      return;
    }
    if (!filtered.length) {
      renderEmptyRow("No serials match the current status filter or search query.");
      return;
    }

    tbody.textContent = "";
    for (const serial of filtered) {
      const tr = document.createElement("tr");

      // Serial No + Copy button
      const serialTd = document.createElement("td");
      const wrap = document.createElement("div");
      wrap.className = "d-flex align-items-center gap-2";

      const codeSpan = document.createElement("span");
      codeSpan.className = "font-monospace small fw-semibold";
      codeSpan.textContent = serial.serial_no ?? "-";

      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "mfg-copy-btn";
      copyBtn.textContent = "Copy";
      copyBtn.setAttribute("aria-label", `Copy serial number ${serial.serial_no}`);
      copyBtn.addEventListener("click", async () => {
        try {
          await copyText(serial.serial_no);
          copyBtn.textContent = "Copied";
          copyStatusEl.textContent = `Copied serial ${serial.serial_no}.`;
          setTimeout(() => {
            copyBtn.textContent = "Copy";
          }, 1500);
        } catch {
          copyStatusEl.textContent = `Clipboard unavailable for ${serial.serial_no}.`;
          showAlert(tableAlert, "warning", `Clipboard unavailable. Serial: ${serial.serial_no}`);
        }
      });

      wrap.appendChild(codeSpan);
      wrap.appendChild(copyBtn);
      serialTd.appendChild(wrap);
      tr.appendChild(serialTd);

      appendCell(tr, serial.item_id ?? "-");
      appendCell(tr, serial.po_id ?? "-", "font-monospace small");

      const statusTd = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = serialStatusClass(serial.status);
      badge.textContent = serial.status ?? "unknown";
      statusTd.appendChild(badge);
      tr.appendChild(statusTd);

      const checkTd = document.createElement("td");
      const checkInfo = inspectSerial(serial.serial_no);
      const checkBadge = document.createElement("span");
      checkBadge.className =
        checkInfo.state === "ok"
          ? "status-badge mfg-badge-available"
          : "status-badge mfg-badge-hold";
      checkBadge.textContent = checkInfo.state === "ok" ? "valid" : "invalid";
      checkTd.appendChild(checkBadge);
      tr.appendChild(checkTd);

      appendCell(tr, formatDate(serial.produced_at));
      tbody.appendChild(tr);
    }
  }

  // =========================================================
  // DATA LOADING
  // =========================================================

  async function loadSerialsData({ clearAlerts = true, preservePoId = "" } = {}) {
    if (clearAlerts) hideAlert(tableAlert);

    const [serialsSettled, posSettled] = await Promise.allSettled([
      fetch(`${API_BASE}/serials`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.serials ?? []);
      }),
      fetch(`${API_BASE}/production-orders`).then(async (res) => {
        const data = await parseJsonSafe(res);
        if (!res.ok) throw new Error(extractErrorMessage(data, res.status));
        return Array.isArray(data) ? data : (data?.production_orders ?? []);
      }),
    ]);

    const errors = [];

    if (posSettled.status === "fulfilled") {
      ordersCache = posSettled.value;
      ordersMap.clear();
      for (const po of ordersCache) {
        if (po && po.po_id) ordersMap.set(po.po_id, po);
      }
      populatePoSelect(preservePoId || poSelect.value);
    } else {
      ordersCache = [];
      ordersMap.clear();
      populatePoSelect("");
      errors.push(`production orders (${posSettled.reason.message})`);
    }

    if (serialsSettled.status === "fulfilled") {
      serialsCache = serialsSettled.value;
      updateSummaryStats();
      renderSerials();
    } else {
      serialsCache = [];
      updateSummaryStats();
      renderEmptyRow("Could not load serials.");
      errors.push(`serials (${serialsSettled.reason.message})`);
    }

    if (errors.length && clearAlerts) {
      showAlert(
        tableAlert,
        "warning",
        `Failed to fetch ${errors.join(" and ")} from ${API_BASE}. Confirm Flask is running on :5000.`
      );
    }

    return {
      serialsOk: serialsSettled.status === "fulfilled",
      posOk: posSettled.status === "fulfilled",
    };
  }

  // =========================================================
  // EVENT LISTENERS
  // =========================================================

  document.querySelectorAll('[data-serials-nav="true"]').forEach((el) => {
    el.addEventListener("click", () => activateSerialsView({ updateHash: true }));
  });

  serialsRefreshBtn.addEventListener("click", () => loadSerialsData({ clearAlerts: true }));
  reloadPosBtn.addEventListener("click", () => loadSerialsData({ clearAlerts: false, preservePoId: poSelect.value }));

  serialNoInput.addEventListener("input", updateCheckStatus);
  poSelect.addEventListener("change", updateSelectedPoInfo);

  calcBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    const raw = serialNoInput.value.trim();
    const parts = raw.split("-");
    if (parts.length === 3 || parts.length === 4) {
      const [prod, dateStr, seq] = parts;
      if (/^[A-Za-z0-9]+$/.test(prod) && isValidCalendarDate(dateStr) && /^\d{6}$/.test(seq)) {
        const prefix = `${prod}-${dateStr}-${seq}`;
        const cd = calculateCheckDigit(prefix);
        serialNoInput.value = `${prefix}-${cd}`;
        updateCheckStatus();
        serialNoInput.focus();
        return;
      }
    }
    showAlert(
      formAlert,
      "warning",
      "Enter PRODUCT-YYYYMMDD-NNNNNN (with a valid date and 6-digit sequence) before computing the check digit.",
      true
    );
  });

  suggestBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    suggestNextSerial();
  });

  filterBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      currentFilter = btn.dataset.serialsFilter || "all";
      filterBtns.forEach((b) => {
        const isActive = b === btn;
        b.classList.toggle("active", isActive);
        b.setAttribute("aria-pressed", String(isActive));
      });
      renderSerials();
    });
  });

  searchInput.addEventListener("input", () => {
    currentSearch = searchInput.value;
    renderSerials();
  });

  clearBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    setTimeout(() => {
      updateCheckStatus();
      updateSelectedPoInfo();
    }, 0);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideAlert(formAlert);

    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const payload = {
      serial_no: serialNoInput.value.trim(),
      po_id: poSelect.value.trim(),
      item_id: itemIdInput.value.trim(),
    };

    submitBtn.disabled = true;
    submitBtn.textContent = "Registering...";

    try {
      const response = await fetch(`${API_BASE}/serials`, {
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

      const registered = data?.serial_no || payload.serial_no;
      const keepPo = payload.po_id;
      form.reset();
      await loadSerialsData({ clearAlerts: false, preservePoId: keepPo });
      updateCheckStatus();
      showAlert(
        formAlert,
        "success",
        `Serial registered successfully (serial_no: ${registered}, po_id: ${payload.po_id}, status: "produced").`,
        true
      );
    } catch (err) {
      showAlert(
        formAlert,
        "danger",
        `Network error reaching ${API_BASE}/serials: ${err.message}. Confirm Flask is running on :5000.`,
        true
      );
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Register Serial";
    }
  });

  window.addEventListener("hashchange", () => {
    if (window.location.hash.replace(/^#/, "").trim() === "serials") {
      activateSerialsView({ updateHash: false });
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    // Populate sidebar badge count immediately on load
    loadSerialsData({ clearAlerts: false });
    if (window.location.hash.replace(/^#/, "").trim() === "serials") {
      activateSerialsView({ updateHash: false });
    }
  });
})();
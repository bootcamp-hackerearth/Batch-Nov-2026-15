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

  // Builder form (POST /api/v1/serials)
  const formAlert = document.getElementById("serials-form-alert");
  const form = document.getElementById("serial-form");
  const productCodeInput = document.getElementById("serial-product-code");
  const dateInput = document.getElementById("serial-date");
  const seqInput = document.getElementById("serial-seq");
  const suggestBtn = document.getElementById("serial-suggest-btn");
  const previewPrefixEl = document.getElementById("serial-preview-prefix");
  const previewCheckEl = document.getElementById("serial-preview-check");
  const previewMathEl = document.getElementById("serial-preview-math");
  const poSelect = document.getElementById("serial-po-id");
  const reloadPosBtn = document.getElementById("serial-reload-pos-btn");
  const poInfoEl = document.getElementById("serial-po-info");
  const itemIdInput = document.getElementById("serial-item-id");
  const itemMismatchEl = document.getElementById("serial-item-mismatch");
  const submitBtn = document.getElementById("serial-submit-btn");
  const clearBtn = document.getElementById("serial-clear-btn");

  // Standalone Validator Panel
  const validatorInput = document.getElementById("validator-input");
  const validatorCheckBtn = document.getElementById("validator-check-btn");
  const validatorClearBtn = document.getElementById("validator-clear-btn");
  const validatorResultBox = document.getElementById("validator-result-box");
  const validatorSummaryEl = document.getElementById("validator-summary");
  const validatorChecklistEl = document.getElementById("validator-checklist");
  const validatorDbStatusEl = document.getElementById("validator-db-status");
  const validatorLoadBtn = document.getElementById("validator-load-btn");
  const validatorTestApiBtn = document.getElementById("validator-test-api-btn");
  const validatorApiAlert = document.getElementById("validator-api-alert");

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
  const serialsByNo = new Map();
  let ordersCache = [];
  const ordersMap = new Map();
  let currentFilter = "all";
  let currentSearch = "";
  let lastValidatedParts = null;

  // =========================================================
  // CHECK-DIGIT & DATE HELPERS (mirrors check_digit.py)
  // =========================================================

  function getTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function isoToCompact(isoDate) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(String(isoDate || ""))) return "";
    return isoDate.replace(/-/g, "");
  }

  function compactToIso(yyyymmdd) {
    if (!/^\d{8}$/.test(String(yyyymmdd || ""))) return "";
    return `${yyyymmdd.slice(0, 4)}-${yyyymmdd.slice(4, 6)}-${yyyymmdd.slice(6, 8)}`;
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

  function computeChecksumDetails(prefix) {
    const digits = String(prefix ?? "").match(/\d/g) || [];
    if (!digits.length) return null;
    const sum = digits.reduce((acc, ch) => acc + Number(ch), 0);
    return {
      digitsStr: digits.join(""),
      sum,
      checkDigit: sum % 10,
    };
  }

  function inspectSerialDetailed(rawValue) {
    const value = String(rawValue ?? "").trim();
    if (!value) return { empty: true, valid: false, value: "", checks: [] };

    const tooLong = value.length > 64;
    const parts = value.split("-");
    const has4Parts = parts.length === 4;
    const [prod = "", dateStr = "", seq = "", check = ""] = parts;

    const prodOk = has4Parts && /^[A-Za-z0-9]+$/.test(prod);
    const dateOk = has4Parts && isValidCalendarDate(dateStr);
    const seqOk = has4Parts && /^\d{6}$/.test(seq);
    const prefixOk = !tooLong && prodOk && dateOk && seqOk;

    let checkOk = false;
    let expected = null;
    let mathText = "Enter a valid product, date, and 6-digit sequence first.";

    if (prefixOk) {
      const details = computeChecksumDetails(`${prod}-${dateStr}-${seq}`);
      expected = details.checkDigit;
      const singleDigit = /^\d$/.test(check);
      checkOk = singleDigit && Number(check) === expected;
      mathText = singleDigit
        ? `Entered ${check}, expected ${expected} (sum of "${details.digitsStr}" = ${details.sum}; ${details.sum} mod 10 = ${expected})`
        : `Must be a single digit 0–9 (expected ${expected})`;
    }

    const checks = [
      {
        label: "Length & structure",
        ok: !tooLong && has4Parts,
        detail: tooLong
          ? `${value.length} chars (max 64)`
          : has4Parts
            ? "4 hyphen-separated parts"
            : `Found ${parts.length} part(s); expected 4 (PRODUCT-YYYYMMDD-NNNNNN-C)`,
      },
      {
        label: "Product code",
        ok: prodOk,
        detail: prodOk ? `"${prod}" (alphanumeric)` : has4Parts ? `"${prod || "(empty)"}" must be letters/digits only` : "Missing",
      },
      {
        label: "Production date",
        ok: dateOk,
        detail: dateOk ? `${compactToIso(dateStr)} (valid calendar date)` : has4Parts ? `"${dateStr || "(empty)"}" is not a valid YYYYMMDD date` : "Missing",
      },
      {
        label: "Sequence number",
        ok: seqOk,
        detail: seqOk ? `${seq} (6 digits)` : has4Parts ? `"${seq || "(empty)"}" must be exactly 6 digits` : "Missing",
      },
      {
        label: "Mod-10 check digit (R-08)",
        ok: checkOk,
        detail: mathText,
      },
    ];

    const valid = !tooLong && has4Parts && prodOk && dateOk && seqOk && checkOk;
    return {
      empty: false,
      valid,
      value,
      expected,
      prefixOk,
      parts: prefixOk ? { prod, dateStr, seq, check } : null,
      checks,
    };
  }

  // =========================================================
  // BUILDER PREVIEW (LEFT PANEL)
  // =========================================================

  function getBuilderState() {
    const prod = productCodeInput.value.trim().toUpperCase();
    const compactDate = isoToCompact(dateInput.value);
    const seqRaw = seqInput.value.trim();

    if (!prod || !/^[A-Za-z0-9]+$/.test(prod)) {
      return { ready: false, reason: "Enter an alphanumeric Product Code (e.g., PROD)." };
    }
    if (!compactDate || !isValidCalendarDate(compactDate)) {
      return { ready: false, reason: "Choose a valid Production Date." };
    }
    if (!/^\d+$/.test(seqRaw)) {
      return { ready: false, reason: "Enter a Sequence Number (0 to 999999)." };
    }
    const seqNum = Number(seqRaw);
    if (!Number.isInteger(seqNum) || seqNum < 0 || seqNum > 999999) {
      return { ready: false, reason: "Sequence Number must be between 0 and 999999." };
    }

    const paddedSeq = String(seqNum).padStart(6, "0");
    const prefix = `${prod}-${compactDate}-${paddedSeq}`;
    if (prefix.length + 2 > 64) {
      return { ready: false, reason: "Combined serial exceeds the 64-character limit." };
    }

    const details = computeChecksumDetails(prefix);
    return {
      ready: true,
      prod,
      compactDate,
      paddedSeq,
      prefix,
      checkDigit: details.checkDigit,
      fullSerial: `${prefix}-${details.checkDigit}`,
      digitsStr: details.digitsStr,
      sum: details.sum,
    };
  }

  function updateBuilderPreview() {
    const state = getBuilderState();
    if (!state.ready) {
      previewPrefixEl.textContent = "PRODUCT-YYYYMMDD-NNNNNN-";
      previewCheckEl.textContent = "?";
      previewMathEl.className = "small mfg-muted mt-1";
      previewMathEl.textContent = state.reason;
      return;
    }

    previewPrefixEl.textContent = `${state.prefix}-`;
    previewCheckEl.textContent = String(state.checkDigit);
    previewMathEl.className = "small mfg-text-ok fw-semibold mt-1";
    previewMathEl.textContent =
      `Digits "${state.digitsStr}" → sum = ${state.sum} → ${state.sum} mod 10 = ${state.checkDigit}`;
  }

  function suggestNextForBuilder() {
    if (!productCodeInput.value.trim()) productCodeInput.value = "PROD";
    const prod = productCodeInput.value.trim().toUpperCase();
    productCodeInput.value = prod;

    if (!dateInput.value) dateInput.value = getTodayIso();
    const compactDate = isoToCompact(dateInput.value);

    let maxSeq = 0;
    let foundAny = false;
    for (const s of serialsCache) {
      const parts = String(s?.serial_no || "").split("-");
      if (
        parts.length === 4 &&
        parts[0].toUpperCase() === prod &&
        parts[1] === compactDate &&
        /^\d{6}$/.test(parts[2])
      ) {
        const n = Number(parts[2]);
        if (!foundAny || n > maxSeq) {
          maxSeq = n;
          foundAny = true;
        }
      }
    }

    const nextSeq = foundAny ? maxSeq + 1 : 1;
    if (nextSeq > 999999) {
      showAlert(formAlert, "warning", "Sequence limit (999999) reached for this product and date.", true);
      return;
    }
    seqInput.value = String(nextSeq);
    updateBuilderPreview();
    seqInput.focus();
  }

  function updateItemMismatchHint() {
    const po = ordersMap.get(poSelect.value);
    const typedItem = itemIdInput.value.trim();
    if (po && typedItem && typedItem !== po.item_id) {
      itemMismatchEl.textContent = `Note: selected PO outputs ${po.item_id} (backend still accepts "${typedItem}").`;
      itemMismatchEl.classList.remove("d-none");
    } else {
      itemMismatchEl.textContent = "";
      itemMismatchEl.classList.add("d-none");
    }
  }

  // =========================================================
  // STANDALONE VALIDATOR PANEL (RIGHT PANEL)
  // =========================================================

  function renderValidatorResult() {
    hideAlert(validatorApiAlert);
    const result = inspectSerialDetailed(validatorInput.value);

    if (result.empty) {
      validatorResultBox.classList.add("d-none");
      lastValidatedParts = null;
      return;
    }

    validatorResultBox.classList.remove("d-none");
    validatorSummaryEl.className = result.valid
      ? "mfg-validator-banner is-pass"
      : "mfg-validator-banner is-fail";
    validatorSummaryEl.textContent = result.valid
      ? `Valid serial format & check digit (${result.value}).`
      : `Invalid serial — failed validation (Flask returns HTTP 422 under R-08).`;

    validatorChecklistEl.textContent = "";
    for (const item of result.checks) {
      const li = document.createElement("li");
      li.className = "mfg-check-item";

      const badge = document.createElement("span");
      badge.className = item.ok ? "mfg-check-pill is-ok" : "mfg-check-pill is-err";
      badge.textContent = item.ok ? "PASS" : "FAIL";

      const body = document.createElement("div");
      const title = document.createElement("strong");
      title.className = "d-block small";
      title.textContent = item.label;
      const detail = document.createElement("span");
      detail.className = "small mfg-muted";
      detail.textContent = item.detail;

      body.appendChild(title);
      body.appendChild(detail);
      li.appendChild(badge);
      li.appendChild(body);
      validatorChecklistEl.appendChild(li);
    }

    // Check against loaded DB serials
    const existing = serialsByNo.get(result.value);
    if (existing) {
      validatorDbStatusEl.className = "small fw-semibold mfg-text-ok mt-2";
      validatorDbStatusEl.textContent =
        `Database: Registered — PO ${existing.po_id}, Item ${existing.item_id}, Status "${existing.status}" (${formatDate(existing.produced_at)}).`;
    } else if (result.valid) {
      validatorDbStatusEl.className = "small mfg-muted mt-2";
      validatorDbStatusEl.textContent = "Database: Valid serial, not registered yet.";
    } else {
      validatorDbStatusEl.className = "small mfg-muted mt-2";
      validatorDbStatusEl.textContent = "Database: Not found.";
    }

    // Load into Builder (enabled whenever product/date/sequence are valid)
    lastValidatedParts = result.parts;
    validatorLoadBtn.classList.toggle("d-none", !result.parts || Boolean(existing));

    // Safe T-07 API rejection test button (ONLY enabled when invalid!)
    validatorTestApiBtn.classList.toggle("d-none", result.valid);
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
    const po = ordersMap.get(poSelect.value);
    if (!po) {
      poInfoEl.textContent = "";
      updateItemMismatchHint();
      return;
    }
    const statusLabel = po.finished_at ? "finished" : "open";
    poInfoEl.textContent = `Output Item: ${po.item_id} · Planned: ${po.qty_planned} · Good: ${po.qty_good} · Status: ${statusLabel}`;
    if (!itemIdInput.value.trim() && po.item_id) {
      itemIdInput.value = po.item_id;
    }
    updateItemMismatchHint();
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
    poSelect.value = preservePoId && ordersMap.has(preservePoId) ? preservePoId : "";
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
      renderEmptyRow("No serials registered yet. Use the builder above to register the first serial.");
      return;
    }
    if (!filtered.length) {
      renderEmptyRow("No serials match the current status filter or search query.");
      return;
    }

    tbody.textContent = "";
    for (const serial of filtered) {
      const tr = document.createElement("tr");

      const serialTd = document.createElement("td");
      const wrap = document.createElement("div");
      wrap.className = "d-flex flex-wrap align-items-center gap-2";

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

      const verifyBtn = document.createElement("button");
      verifyBtn.type = "button";
      verifyBtn.className = "mfg-copy-btn";
      verifyBtn.textContent = "Verify";
      verifyBtn.setAttribute("aria-label", `Inspect serial ${serial.serial_no} in validator`);
      verifyBtn.addEventListener("click", () => {
        validatorInput.value = serial.serial_no;
        renderValidatorResult();
        validatorInput.focus();
      });

      wrap.appendChild(codeSpan);
      wrap.appendChild(copyBtn);
      wrap.appendChild(verifyBtn);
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
      const checkInfo = inspectSerialDetailed(serial.serial_no);
      const checkBadge = document.createElement("span");
      checkBadge.className = checkInfo.valid
        ? "status-badge mfg-badge-available"
        : "status-badge mfg-badge-hold";
      checkBadge.textContent = checkInfo.valid ? "valid" : "invalid";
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
      serialsByNo.clear();
      for (const s of serialsCache) {
        if (s && s.serial_no) serialsByNo.set(s.serial_no, s);
      }
      updateSummaryStats();
      renderSerials();
      if (validatorInput.value.trim()) renderValidatorResult();
    } else {
      serialsCache = [];
      serialsByNo.clear();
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

  // Sync PO dropdown automatically whenever po_create.js creates a new PO
  document.addEventListener("mfg:orders-updated", (event) => {
    const newPoId = event?.detail?.po_id || poSelect.value;
    loadSerialsData({ clearAlerts: false, preservePoId: newPoId });
  });

  serialsRefreshBtn.addEventListener("click", () => loadSerialsData({ clearAlerts: true }));
  reloadPosBtn.addEventListener("click", () => loadSerialsData({ clearAlerts: false, preservePoId: poSelect.value }));

  productCodeInput.addEventListener("input", () => {
    const upper = productCodeInput.value.toUpperCase();
    if (productCodeInput.value !== upper) {
      const pos = productCodeInput.selectionStart;
      productCodeInput.value = upper;
      if (pos !== null) productCodeInput.setSelectionRange(pos, pos);
    }
    updateBuilderPreview();
  });

  dateInput.addEventListener("input", updateBuilderPreview);
  seqInput.addEventListener("input", updateBuilderPreview);
  suggestBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    suggestNextForBuilder();
  });

  poSelect.addEventListener("change", updateSelectedPoInfo);
  itemIdInput.addEventListener("input", updateItemMismatchHint);

  clearBtn.addEventListener("click", () => {
    hideAlert(formAlert);
    setTimeout(() => {
      productCodeInput.value = "PROD";
      dateInput.value = getTodayIso();
      updateBuilderPreview();
      updateSelectedPoInfo();
    }, 0);
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideAlert(formAlert);

    const built = getBuilderState();
    if (!built.ready) {
      showAlert(formAlert, "danger", built.reason, true);
      return;
    }
    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const payload = {
      serial_no: built.fullSerial,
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
      const keepProd = built.prod;
      const keepDate = dateInput.value;
      const keepPo = payload.po_id;
      const keepItem = payload.item_id;

      seqInput.value = "";
      productCodeInput.value = keepProd;
      dateInput.value = keepDate;
      itemIdInput.value = keepItem;

      await loadSerialsData({ clearAlerts: false, preservePoId: keepPo });
      updateBuilderPreview();

      showAlert(
        formAlert,
        "success",
        `Serial registered (serial_no: ${registered}, po_id: ${keepPo}, status: "produced").`,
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

  // Validator events
  validatorInput.addEventListener("input", renderValidatorResult);
  validatorInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
      event.preventDefault();
      renderValidatorResult();
    }
  });
  validatorCheckBtn.addEventListener("click", renderValidatorResult);
  validatorClearBtn.addEventListener("click", () => {
    validatorInput.value = "";
    hideAlert(validatorApiAlert);
    validatorResultBox.classList.add("d-none");
    lastValidatedParts = null;
    validatorInput.focus();
  });

  validatorLoadBtn.addEventListener("click", () => {
    if (!lastValidatedParts) return;
    hideAlert(formAlert);
    productCodeInput.value = lastValidatedParts.prod.toUpperCase();
    dateInput.value = compactToIso(lastValidatedParts.dateStr);
    seqInput.value = String(Number(lastValidatedParts.seq));
    updateBuilderPreview();
    seqInput.focus();
  });

  // Only visible when serial is invalid, so it cannot accidentally register a real serial
  validatorTestApiBtn.addEventListener("click", async () => {
    const raw = validatorInput.value.trim();
    if (!raw) return;
    const check = inspectSerialDetailed(raw);
    if (check.valid) return;

    hideAlert(validatorApiAlert);
    validatorTestApiBtn.disabled = true;
    validatorTestApiBtn.textContent = "Testing API...";
    try {
      const response = await fetch(`${API_BASE}/serials`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          serial_no: raw,
          item_id: "ITEM-CHECK",
          po_id: "PO-CHECK",
        }),
      });
      const data = await parseJsonSafe(response);
      showAlert(
        validatorApiAlert,
        response.ok ? "warning" : "info",
        `API returned HTTP ${response.status} — ${extractErrorMessage(data, response.status)}`,
        true
      );
    } catch (err) {
      showAlert(
        validatorApiAlert,
        "danger",
        `Network error reaching ${API_BASE}/serials: ${err.message}.`,
        true
      );
    } finally {
      validatorTestApiBtn.disabled = false;
      validatorTestApiBtn.textContent = "Test R-08 against API";
    }
  });

  // Filter & search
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

  window.addEventListener("hashchange", () => {
    if (window.location.hash.replace(/^#/, "").trim() === "serials") {
      activateSerialsView({ updateHash: false });
    }
  });

  document.addEventListener("DOMContentLoaded", () => {
    if (!dateInput.value) dateInput.value = getTodayIso();
    updateBuilderPreview();
    loadSerialsData({ clearAlerts: false });
    if (window.location.hash.replace(/^#/, "").trim() === "serials") {
      activateSerialsView({ updateHash: false });
    }
  });
})();
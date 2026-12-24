const API_BASE = "http://127.0.0.1:5000/api/v1";

const form = document.getElementById("lot-form");
const submitBtn = document.getElementById("submit-btn");
const clearBtn = document.getElementById("clear-btn");
const refreshBtn = document.getElementById("refresh-btn");
const formAlert = document.getElementById("form-alert");
const tableAlert = document.getElementById("table-alert");
const tbody = document.getElementById("lots-tbody");

function showAlert(el, type, message) {
  el.className = `alert alert-${type}`;
  el.textContent = message;
}

function hideAlert(el) {
  el.className = "alert d-none";
  el.textContent = "";
}

function statusBadgeClass(status) {
  switch (String(status || "").toLowerCase()) {
    case "available":
      return "text-bg-success";
    case "hold":
      return "text-bg-danger";
    case "released":
      return "text-bg-info";
    case "consumed":
      return "text-bg-secondary";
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

function appendUuidCell(row, value) {
  const td = document.createElement("td");
  td.className = "font-monospace small";
  const full = String(value ?? "");
  if (full.length > 13) {
    td.textContent = `${full.slice(0, 8)}...${full.slice(-4)}`;
    td.title = full;
  } else {
    td.textContent = full || "-";
  }
  row.appendChild(td);
}

function renderEmptyRow(message) {
  tbody.textContent = "";
  const tr = document.createElement("tr");
  const td = document.createElement("td");
  td.colSpan = 9;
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
    appendUuidCell(tr, lot.lot_id);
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
  if (status === 409) return "Conflict: duplicate lot number for this item and supplier.";
  if (status === 422) return "Validation error: check field values and uniqueness rules.";
  return `Request failed with HTTP ${status}.`;
}

async function loadLots() {
  hideAlert(tableAlert);
  try {
    const response = await fetch(`${API_BASE}/lots`);
    const data = await parseJsonSafe(response);
    if (!response.ok) {
      throw new Error(extractErrorMessage(data, response.status));
    }
    const lots = Array.isArray(data) ? data : (data?.lots ?? data?.items ?? []);
    renderLots(lots);
  } catch (err) {
    renderEmptyRow("Could not load lots.");
    showAlert(
      tableAlert,
      "warning",
      `Failed to fetch lots from ${API_BASE}/lots: ${err.message}. Confirm the Flask API server is running.`
    );
  }
}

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
      showAlert(formAlert, "danger", `HTTP ${response.status} — ${msg}`);
      return;
    }

    const createdId = data?.lot_id ?? data?.lot?.lot_id ?? "(unknown)";
    form.reset();
    showAlert(
      formAlert,
      "success",
      `Lot created successfully (lot_id: ${createdId}, lot_number: ${payload.lot_number}).`
    );
    await loadLots();
  } catch (err) {
    showAlert(
      formAlert,
      "danger",
      `Network error reaching ${API_BASE}/lots: ${err.message}. Start Flask with: flask --app api:create_app run --debug`
    );
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = "Create Lot";
  }
});

clearBtn.addEventListener("click", () => {
  hideAlert(formAlert);
});

refreshBtn.addEventListener("click", loadLots);
document.addEventListener("DOMContentLoaded", loadLots);
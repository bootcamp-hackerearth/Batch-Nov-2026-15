(() => {
  const API_BASE = "http://127.0.0.1:5000/api/v1";

  const form = document.getElementById("po-form");
  if (!form) return;

  const poIdInput = document.getElementById("po-id-input");
  const itemIdInput = document.getElementById("po-item-id-input");
  const qtyPlannedInput = document.getElementById("po-qty-planned-input");
  const qtyGoodInput = document.getElementById("po-qty-good-input");
  const submitBtn = document.getElementById("po-submit-btn");
  const clearBtn = document.getElementById("po-clear-btn");
  const formAlert = document.getElementById("po-form-alert");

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
    if (status === 409) return "Conflict: a production order with that PO ID already exists.";
    if (status === 422) return "Validation error: check item ID and quantities.";
    return `Request failed with HTTP ${status}.`;
  }

  clearBtn.addEventListener("click", () => hideAlert(formAlert));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    hideAlert(formAlert);

    if (!form.checkValidity()) {
      form.reportValidity();
      return;
    }

    const customPoId = poIdInput.value.trim();
    const itemId = itemIdInput.value.trim();
    const qtyPlanned = Number(qtyPlannedInput.value);
    const qtyGoodRaw = qtyGoodInput.value.trim();
    const qtyGood = qtyGoodRaw === "" ? 0 : Number(qtyGoodRaw);

    if (!Number.isFinite(qtyPlanned) || qtyPlanned <= 0) {
      showAlert(formAlert, "danger", "Planned quantity must be greater than 0.", true);
      return;
    }
    if (!Number.isFinite(qtyGood) || qtyGood < 0) {
      showAlert(formAlert, "danger", "Good quantity must be 0 or greater.", true);
      return;
    }

    const payload = {
      item_id: itemId,
      qty_planned: qtyPlanned,
      qty_good: qtyGood,
    };
    if (customPoId) {
      payload.po_id = customPoId;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "Creating...";

    try {
      const response = await fetch(`${API_BASE}/production-orders`, {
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

      const createdPoId = data?.po_id || customPoId || "(generated)";
      form.reset();

      if (typeof window.refreshAll === "function") {
        await window.refreshAll({ clearAlerts: false });
      }
      document.dispatchEvent(new CustomEvent("mfg:orders-updated", { detail: { po_id: createdPoId } }));

      showAlert(
        formAlert,
        "success",
        `Production order created (po_id: ${createdPoId}, item_id: ${itemId}, qty_planned: ${qtyPlanned.toFixed(3)}).`,
        true
      );
    } catch (err) {
      showAlert(
        formAlert,
        "danger",
        `Network error reaching ${API_BASE}/production-orders: ${err.message}. Confirm Flask is running on :5000.`,
        true
      );
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Create Production Order";
    }
  });
})();
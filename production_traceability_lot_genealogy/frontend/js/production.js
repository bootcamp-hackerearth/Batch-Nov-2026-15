
/* =====================================
   1. API CONFIGURATION
===================================== */

const API_URL = "http://127.0.0.1:5000/api/production";
const LOT_API_URL = "http://127.0.0.1:5000/api/lots";

const productionForm = document.getElementById("productionForm");
const consumptionForm = document.getElementById("consumptionForm");

const ordersTableBody = document.getElementById("ordersTableBody");
const consumptionTableBody = document.getElementById("consumptionTableBody");

const consumptionPoId = document.getElementById("consumptionPoId");
const lotId = document.getElementById("lotId");
const availableQty = document.getElementById("availableQty");

const consumptionQty = document.getElementById("consumptionQty");
const messageBox = document.getElementById("messageBox");
const refreshBtn = document.getElementById("refreshBtn");

let productionOrders = [];
let availableLots = [];
let selectedLot = null;


/* =====================================
   2. API REQUEST HELPER
===================================== */

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        headers: {
            ...options.headers,
            ...(options.body ? { "Content-Type": "application/json" } : {})
        }
    });

    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(
            result.error ||
            result.message ||
            `Request failed: ${response.status}`
        );
    }

    return result;
}


/* =====================================
   3. RESPONSE ARRAY HELPER
===================================== */

function getArray(result, key) {

    if (Array.isArray(result)) {
        return result;
    }

    if (Array.isArray(result[key])) {
        return result[key];
    }

    if (Array.isArray(result.data)) {
        return result.data;
    }

    return [];
}


/* =====================================
   4. NOTIFICATION MESSAGE
===================================== */

function showMessage(message, type = "success") {

    messageBox.textContent = message;
    messageBox.className = `message-box ${type}`;
    messageBox.hidden = false;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

    setTimeout(() => {
        messageBox.hidden = true;
    }, 4000);
}


/* =====================================
   5. HTML ESCAPING
===================================== */

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}


/* =====================================
   6. DATE FORMATTING
===================================== */

function formatDate(value) {

    if (!value) {
        return "Not started";
    }

    const date = new Date(value);

    return Number.isNaN(date.getTime())
        ? escapeHTML(value)
        : date.toLocaleString();
}


/* =====================================
   7. LOAD PRODUCTION ORDERS
===================================== */

async function loadProductionOrders(preferredPoId = null) {

    ordersTableBody.innerHTML = `
        <tr>
            <td colspan="7" class="empty-state">
                Loading production orders...
            </td>
        </tr>
    `;

    try {

        const result = await apiRequest(`${API_URL}/orders`);

        productionOrders = getArray(result, "orders");

        renderProductionOrders(productionOrders);
        updateSummary(productionOrders);
        updateProductionOrderDropdown(preferredPoId);

        await loadAvailableLots();

    } catch (error) {

        console.error("Production orders error:", error);

        ordersTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    ${escapeHTML(error.message)}
                </td>
            </tr>
        `;

        showMessage(error.message, "error");
    }
}


/* =====================================
   8. DISPLAY PRODUCTION ORDERS
===================================== */

function renderProductionOrders(orders) {

    if (!orders.length) {

        ordersTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    No production orders found.
                </td>
            </tr>
        `;

        return;
    }

    ordersTableBody.innerHTML = orders.map(order => `

        <tr>
            <td>${escapeHTML(order.po_id)}</td>
            <td>${escapeHTML(order.item_id)}</td>
            <td>${escapeHTML(order.qty_planned)}</td>
            <td>${escapeHTML(order.qty_good)}</td>
            <td>${formatDate(order.started_at)}</td>
            <td>${formatDate(order.finished_at)}</td>

            <td>
                <button
                    type="button"
                    class="view-btn"
                    data-po-id="${escapeHTML(order.po_id)}">
                    View History
                </button>
            </td>
        </tr>

    `).join("");
}


/* =====================================
   9. UPDATE SUMMARY CARDS
===================================== */

function updateSummary(orders) {

    document.getElementById("totalOrders").textContent =
        orders.length;

    const planned = orders.reduce(
        (sum, order) => sum + Number(order.qty_planned || 0),
        0
    );

    const good = orders.reduce(
        (sum, order) => sum + Number(order.qty_good || 0),
        0
    );

    document.getElementById("totalPlanned").textContent =
        planned.toFixed(3);

    document.getElementById("totalGood").textContent =
        good.toFixed(3);
}


/* =====================================
   10. PRODUCTION ORDER DROPDOWN
===================================== */

function updateProductionOrderDropdown(preferredPoId = null) {

    const previousValue = preferredPoId || consumptionPoId.value;

    consumptionPoId.innerHTML = `
        <option value="">Select Production Order</option>
    `;

    productionOrders.forEach(order => {

        const option = document.createElement("option");

        option.value = order.po_id;
        option.textContent = `${order.po_id} - ${order.item_id}`;

        consumptionPoId.appendChild(option);
    });

    if (productionOrders.some(
        order => order.po_id === previousValue
    )) {

        consumptionPoId.value = previousValue;

        loadConsumptionHistory(previousValue);

        loadCompatibleLots();

    } else {

        consumptionPoId.value = "";

        resetLotDropdown();

        consumptionTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    Select a production order to view history.
                </td>
            </tr>
        `;
    }
}


/* =====================================
   11. LOAD AVAILABLE LOTS
===================================== */

async function loadAvailableLots() {

    try {

        const result = await apiRequest(LOT_API_URL);

        availableLots = getArray(result, "lots");

        console.log("Available lots:", availableLots);

        loadCompatibleLots();

    } catch (error) {

        console.error("Lot loading error:", error);

        availableLots = [];

        resetLotDropdown();

        showMessage(
            "Unable to load material lots: " + error.message,
            "error"
        );
    }
}


/* =====================================
   12. LOT DETAILS HELPERS
===================================== */

function getLotId(lot) {

    return lot.lot_id ?? lot.id;
}


function getLotQuantity(lot) {

    return (
        lot.available_qty ??
        lot.qty_available ??
        lot.remaining_qty ??
        lot.quantity_available ??
        lot.qty_remaining ??
        lot.quantity ??
        lot.qty ??
        null
    );
}


function getLotStatus(lot) {

    return String(
        lot.status ?? lot.lot_status ?? ""
    ).toLowerCase();
}


function isLotAvailable(lot) {

    const status = getLotStatus(lot);

    // If the API supplies a status, allow only usable lots.
    if (status) {
        return ["available", "released"].includes(status);
    }

    // If status is not provided, backend must validate eligibility.
    return true;
}


/* =====================================
   13. FILTER COMPATIBLE LOTS
===================================== */

function loadCompatibleLots() {

    const poId = consumptionPoId.value;

    const order = productionOrders.find(
        item => String(item.po_id) === String(poId)
    );

    resetLotDropdown();

    if (!order) {
        return;
    }

    const compatibleLots = availableLots.filter(lot => {

        const sameItem =
            String(lot.item_id ?? "") === String(order.item_id);

        return sameItem && isLotAvailable(lot);
    });

    if (!compatibleLots.length) {

        lotId.innerHTML = `
            <option value="">No compatible available lots found</option>
        `;

        lotId.disabled = true;

        return;
    }

    lotId.innerHTML = `
        <option value="">Choose a material lot</option>
    `;

    compatibleLots.forEach(lot => {

        const option = document.createElement("option");

        option.value = getLotId(lot);

        const lotNumber =
            lot.lot_number ?? lot.batch_number ?? "No lot number";

        const quantity = getLotQuantity(lot);

        option.textContent =
            `${lotNumber} (Lot ID: ${getLotId(lot)})` +
            (quantity !== null ? ` - Available: ${quantity}` : "");

        lotId.appendChild(option);
    });

    lotId.disabled = false;
}


/* =====================================
   14. RESET LOT DROPDOWN
===================================== */

function resetLotDropdown() {

    lotId.innerHTML = `
        <option value="">Select a production order first</option>
    `;

    lotId.disabled = true;

    availableQty.value = "Select a material lot";

    selectedLot = null;
}


/* =====================================
   15. DISPLAY SELECTED LOT QUANTITY
===================================== */

lotId.addEventListener("change", function () {

    const selectedId = this.value;

    selectedLot = availableLots.find(
        lot => String(getLotId(lot)) === String(selectedId)
    );

    if (!selectedLot) {

        availableQty.value = "Select a material lot";

        return;
    }

    const quantity = getLotQuantity(selectedLot);

    availableQty.value = quantity !== null
        ? `${quantity} ${selectedLot.unit || ""}`.trim()
        : "Quantity unavailable";

});


/* =====================================
   16. CREATE PRODUCTION ORDER
===================================== */

productionForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const submitButton = productionForm.querySelector(
        'button[type="submit"]'
    );

    const data = {
        po_id: document.getElementById("poId").value.trim(),
        item_id: document.getElementById("itemId").value.trim(),
        qty_planned: document.getElementById("qtyPlanned").value
    };

    submitButton.disabled = true;
    submitButton.textContent = "Creating...";

    try {

        const result = await apiRequest(`${API_URL}/orders`, {
            method: "POST",
            body: JSON.stringify(data)
        });

        productionForm.reset();

        await loadProductionOrders(data.po_id);

        showMessage(
            result.message || "Production order created successfully!"
        );

    } catch (error) {

        showMessage(error.message, "error");

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Create Production Order";
    }
});


/* =====================================
   17. LOAD CONSUMPTION HISTORY
===================================== */

async function loadConsumptionHistory(poId) {

    if (!poId) {
        return;
    }

    consumptionTableBody.innerHTML = `
        <tr>
            <td colspan="7" class="empty-state">
                Loading consumption history...
            </td>
        </tr>
    `;

    try {

        const result = await apiRequest(
            `${API_URL}/orders/${encodeURIComponent(poId)}/consumptions`
        );

        const consumptions = getArray(result, "consumptions");

        renderConsumptionHistory(consumptions);

    } catch (error) {

        consumptionTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    ${escapeHTML(error.message)}
                </td>
            </tr>
        `;
    }
}


/* =====================================
   18. DISPLAY CONSUMPTION HISTORY
===================================== */

function renderConsumptionHistory(consumptions) {

    if (!consumptions.length) {

        consumptionTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    No material consumption records found.
                </td>
            </tr>
        `;

        return;
    }

    consumptionTableBody.innerHTML = consumptions.map(link => `

        <tr>
            <td>${escapeHTML(link.link_id)}</td>
            <td>${escapeHTML(link.link_type)}</td>
            <td>${escapeHTML(link.po_id)}</td>
            <td>${escapeHTML(link.lot_id)}</td>
            <td>${escapeHTML(link.operation_seq)}</td>
            <td>${escapeHTML(link.quantity)}</td>
            <td>${formatDate(link.created_at)}</td>
        </tr>

    `).join("");
}


/* =====================================
   19. RECORD MATERIAL CONSUMPTION
===================================== */

consumptionForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const poId = consumptionPoId.value;

    const submitButton = consumptionForm.querySelector(
        'button[type="submit"]'
    );

    const quantity = Number(consumptionQty.value);

    const operationSequence = Number(
        document.getElementById("operationSeq").value
    );

    if (!poId || !selectedLot) {

        showMessage("Please select a production order and material lot.", "error");
        return;
    }

    if (!Number.isFinite(quantity) || quantity <= 0) {

        showMessage("Enter a valid consumption quantity.", "error");
        return;
    }

    const lotQuantity = getLotQuantity(selectedLot);

    if (lotQuantity !== null && quantity > Number(lotQuantity)) {

        showMessage(
            `Insufficient quantity. Available quantity: ${lotQuantity}`,
            "error"
        );

        return;
    }

    if (!Number.isInteger(operationSequence) || operationSequence < 1) {

        showMessage("Enter a valid operation sequence.", "error");
        return;
    }

    const data = {
        lot_id: selectedLot.lot_id ?? selectedLot.id,
        quantity: consumptionQty.value,
        operation_seq: operationSequence
    };

    submitButton.disabled = true;
    submitButton.textContent = "Recording...";

    try {

        const result = await apiRequest(
            `${API_URL}/orders/${encodeURIComponent(poId)}/consumptions`,
            {
                method: "POST",
                body: JSON.stringify(data)
            }
        );

        consumptionForm.reset();

        consumptionPoId.value = poId;

        await loadAvailableLots();

        await loadConsumptionHistory(poId);

        showMessage(
            result.message || "Material consumption recorded successfully!"
        );

    } catch (error) {

        showMessage(error.message, "error");

    } finally {

        submitButton.disabled = false;
        submitButton.textContent = "Record Consumption";
    }
});


/* =====================================
   20. PRODUCTION ORDER CHANGE
===================================== */

consumptionPoId.addEventListener("change", function () {

    loadCompatibleLots();

    if (this.value) {
        loadConsumptionHistory(this.value);
    } else {

        consumptionTableBody.innerHTML = `
            <tr>
                <td colspan="7" class="empty-state">
                    Select a production order to view history.
                </td>
            </tr>
        `;
    }
});


/* =====================================
   21. VIEW HISTORY BUTTON
===================================== */

ordersTableBody.addEventListener("click", function (event) {

    const button = event.target.closest(".view-btn");

    if (!button) {
        return;
    }

    const poId = button.dataset.poId;

    consumptionPoId.value = poId;

    loadCompatibleLots();
    loadConsumptionHistory(poId);

    document.querySelectorAll(".production-card")[3]
        ?.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
});


/* =====================================
   22. CONSUMPTION FORM RESET
===================================== */

consumptionForm.addEventListener("reset", function () {

    setTimeout(() => {

        loadCompatibleLots();

        availableQty.value = "Select a material lot";

        selectedLot = null;

    }, 0);
});


/* =====================================
   23. REFRESH BUTTON
===================================== */

refreshBtn.addEventListener("click", function () {

    loadProductionOrders();
});


/* =====================================
   24. INITIAL PAGE LOAD
===================================== */

document.addEventListener("DOMContentLoaded", function () {

    loadProductionOrders();

});

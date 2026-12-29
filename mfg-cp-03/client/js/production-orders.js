
const API_URL = "http://127.0.0.1:5000/api/v1";

let productionOrders = [];
let materialLots = [];

let selectedPO = null;
let selectedLot = null;


// ----------------------------------
// CREATE PRODUCTION ORDER
// ----------------------------------

document.getElementById("createPOForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const data = {
            po_id: document.getElementById("poId").value.trim(),
            item_id: document.getElementById("itemId").value.trim(),
            qty_planned: Number(document.getElementById("qtyPlanned").value)
        };

        const message = document.getElementById("createPOMessage");

        try {
            const response = await fetch(`${API_URL}/production-orders/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message || result.error || "Unable to create production order.");
            }

            message.textContent = "Production order created successfully.";
            message.style.color = "green";

            document.getElementById("createPOForm").reset();

            await loadProductionOrders();

        } catch (error) {
            message.textContent = error.message;
            message.style.color = "red";
        }
    });


// ----------------------------------
// LOAD PRODUCTION ORDERS
// ----------------------------------

async function loadProductionOrders() {

    try {
        const response = await fetch(`${API_URL}/production-orders/`);

        if (!response.ok) {
            throw new Error("Unable to load production orders.");
        }

        productionOrders = await response.json();

    } catch (error) {
        console.error("Production orders loading error:", error);
    }
}


// ----------------------------------
// LOAD MATERIAL LOTS
// ----------------------------------

async function loadMaterialLots() {

    try {
        const response = await fetch(`${API_URL}/lots/?page=1&per_page=100`);

        if (!response.ok) {
            throw new Error("Unable to load material lots.");
        }

        const result = await response.json();

        materialLots = result.lots.filter(lot =>
            ["available", "released"].includes(lot.status) &&
            Number(lot.quantity) > 0
        );

    } catch (error) {
        console.error("Material lots loading error:", error);
    }
}


// ----------------------------------
// SEARCH PRODUCTION ORDERS
// ----------------------------------

const poSearch = document.getElementById("consumePoSearch");
const poSuggestions = document.getElementById("poSuggestions");

poSearch.addEventListener("input", function () {

    selectedPO = null;
    document.getElementById("consumePoId").value = "";

    const searchValue = this.value.trim().toLowerCase();

    poSuggestions.innerHTML = "";

    if (!searchValue) {
        poSuggestions.style.display = "none";
        return;
    }

    const matches = productionOrders.filter(po =>
        po.po_id.toLowerCase().includes(searchValue)
    );

    if (matches.length === 0) {
        poSuggestions.innerHTML =
            `<div class="suggestion-item">No production orders found</div>`;

        poSuggestions.style.display = "block";
        return;
    }

    matches.forEach(po => {

        const item = document.createElement("div");
        item.className = "suggestion-item";

        item.textContent = po.po_id;

        const details = document.createElement("small");
        details.textContent =
            `Item: ${po.item_id} | Planned Qty: ${po.qty_planned}`;

        item.appendChild(details);

        item.addEventListener("click", function () {

            selectedPO = po;

            poSearch.value = po.po_id;
            document.getElementById("consumePoId").value = po.po_id;

            poSuggestions.style.display = "none";
        });

        poSuggestions.appendChild(item);
    });

    poSuggestions.style.display = "block";
});


// ----------------------------------
// SEARCH MATERIAL LOTS
// ----------------------------------

const lotSearch = document.getElementById("lotSearch");
const lotSuggestions = document.getElementById("lotSuggestions");

lotSearch.addEventListener("input", function () {

    selectedLot = null;

    document.getElementById("lotId").value = "";
    document.getElementById("availableQty").value = "";

    const searchValue = this.value.trim().toLowerCase();

    lotSuggestions.innerHTML = "";

    if (!searchValue) {
        lotSuggestions.style.display = "none";
        return;
    }

    const matches = materialLots.filter(lot =>
        lot.lot_number.toLowerCase().includes(searchValue) ||
        lot.item_id.toLowerCase().includes(searchValue) ||
        lot.supplier_id.toLowerCase().includes(searchValue) ||
        lot.supplier_lot_no.toLowerCase().includes(searchValue) ||
        lot.lot_id.toLowerCase().includes(searchValue)
    );

    if (matches.length === 0) {
        lotSuggestions.innerHTML =
            `<div class="suggestion-item">No eligible lots found</div>`;

        lotSuggestions.style.display = "block";
        return;
    }

    matches.forEach(lot => {

        const item = document.createElement("div");
        item.className = "suggestion-item";

        item.textContent = lot.lot_number;

        const details = document.createElement("small");

        details.textContent =
            `Item: ${lot.item_id} | Available: ${lot.quantity} ${lot.unit} | Status: ${lot.status}`;

        item.appendChild(details);

        item.addEventListener("click", function () {

            selectedLot = lot;

            lotSearch.value = lot.lot_number;

            document.getElementById("lotId").value = lot.lot_id;

            document.getElementById("availableQty").value =
                `${lot.quantity} ${lot.unit}`;

            lotSuggestions.style.display = "none";
        });

        lotSuggestions.appendChild(item);
    });

    lotSuggestions.style.display = "block";
});


// ----------------------------------
// CONSUME MATERIAL
// ----------------------------------

document.getElementById("consumeForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const message = document.getElementById("consumeMessage");

        if (!selectedPO || !selectedLot) {
            message.textContent =
                "Please select a production order and material lot from the suggestions.";

            message.style.color = "red";
            return;
        }

        const operationSeq =
            Number(document.getElementById("operationSeq").value);

        const quantity =
            Number(document.getElementById("consumeQty").value);

        if (!Number.isInteger(operationSeq) || operationSeq <= 0) {
            message.textContent = "Operation sequence must be a positive whole number.";
            message.style.color = "red";
            return;
        }

        if (!Number.isFinite(quantity) || quantity <= 0) {
            message.textContent = "Consumption quantity must be greater than zero.";
            message.style.color = "red";
            return;
        }

        if (quantity > Number(selectedLot.quantity)) {
            message.textContent =
                `Only ${selectedLot.quantity} ${selectedLot.unit} is available.`;

            message.style.color = "red";
            return;
        }

        const confirmed = confirm(
            `Consume ${quantity} ${selectedLot.unit} from lot ${selectedLot.lot_number} for production order ${selectedPO.po_id}?`
        );

        if (!confirmed) {
            return;
        }

        const data = {
            lot_id: selectedLot.lot_id,
            operation_seq: operationSeq,
            qty: quantity
        };

        try {

            const response = await fetch(
                `${API_URL}/production-orders/${encodeURIComponent(selectedPO.po_id)}/consume`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                }
            );

            
            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.message || result.error || "Material consumption failed.");
            }

            message.textContent =
                "Material consumed successfully. Link ID: " + result.link_id;

            message.style.color = "green";
            document.getElementById("consumeForm").reset();

            selectedPO = null;
            selectedLot = null;

            // Clear selected lot and quantity display
            document.getElementById("lotId").value = "";
            document.getElementById("availableQty").value = "";

            // Clear selected production order
            document.getElementById("consumePoId").value = "";

            poSuggestions.style.display = "none";
            lotSuggestions.style.display = "none";

            // Refresh material lots from backend
            await loadMaterialLots();

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";

            await loadMaterialLots();
        }
    });


// ----------------------------------
// CLOSE SUGGESTIONS WHEN CLICKING OUTSIDE
// ----------------------------------

document.addEventListener("click", function (event) {

    if (!event.target.closest("#consumePoSearch") &&
        !event.target.closest("#poSuggestions")) {
        poSuggestions.style.display = "none";
    }

    if (!event.target.closest("#lotSearch") &&
        !event.target.closest("#lotSuggestions")) {
        lotSuggestions.style.display = "none";
    }
});


// ----------------------------------
// INITIAL LOAD
// ----------------------------------

async function initializePage() {

    await Promise.all([
        loadProductionOrders(),
        loadMaterialLots()
    ]);

}

initializePage();

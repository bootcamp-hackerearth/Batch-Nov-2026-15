
const API_URL = "http://127.0.0.1:5000/api/v1";

let productionOrders = [];
let materialLots = [];
let selectedPO = null;
let selectedLot = null;


// ==========================================
// COMMON FUNCTIONS
// ==========================================

function openModal(modalId) {
    document.getElementById(modalId).style.display = "flex";
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = "none";
}

async function getErrorMessage(response) {
    const result = await response.json();

    return result.message || result.error ||
        result.description || "Something went wrong.";
}


// Close modal using close and cancel buttons
document.querySelectorAll("[data-close]").forEach(button => {

    button.addEventListener("click", function () {
        closeModal(this.dataset.close);
    });

});


// Close modal when clicking outside its content
document.querySelectorAll(".modal").forEach(modal => {

    modal.addEventListener("click", function (event) {

        if (event.target === modal) {
            closeModal(modal.id);
        }

    });

});


// ==========================================
// LOAD PRODUCTION ORDERS
// ==========================================

async function loadProductionOrders() {

    const tableBody =
        document.getElementById("productionOrdersTableBody");

    try {

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">Loading production orders...</td>
            </tr>
        `;

        const response = await fetch(
            `${API_URL}/production-orders/`
        );

        if (!response.ok) {
            throw new Error(await getErrorMessage(response));
        }

        productionOrders = await response.json();

        renderProductionOrders();

    } catch (error) {

        console.error(error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">Unable to load production orders.</td>
            </tr>
        `;

        document.getElementById("poCount").textContent =
            "Loading failed";
    }
}


// ==========================================
// DISPLAY PRODUCTION ORDERS
// ==========================================

function renderProductionOrders() {

    const tableBody =
        document.getElementById("productionOrdersTableBody");

    const searchValue =
        document.getElementById("poSearch").value
            .trim()
            .toLowerCase();

    const filteredOrders = productionOrders.filter(po =>

        po.po_id.toLowerCase().includes(searchValue) ||
        po.item_id.toLowerCase().includes(searchValue)

    );

    document.getElementById("poCount").textContent =
        `${filteredOrders.length} production orders`;

    tableBody.innerHTML = "";

    if (filteredOrders.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">No production orders found.</td>
            </tr>
        `;

        return;
    }

    filteredOrders.forEach(po => {

        const row = document.createElement("tr");

        const poCell = document.createElement("td");
        poCell.textContent = po.po_id;

        const itemCell = document.createElement("td");
        itemCell.textContent = po.item_id;

        const plannedCell = document.createElement("td");
        plannedCell.textContent = po.qty_planned;

        const goodCell = document.createElement("td");
        goodCell.textContent = po.qty_good;

        const actionCell = document.createElement("td");

        const actionContainer = document.createElement("div");
        actionContainer.className = "action-container";

        const actionButton = document.createElement("button");
        actionButton.className = "action-button";
        actionButton.type = "button";
        actionButton.textContent = "⋮";
        actionButton.setAttribute("aria-label",
            `Actions for ${po.po_id}`);

        const actionMenu = document.createElement("div");
        actionMenu.className = "action-menu";

        const detailsButton = document.createElement("button");
        detailsButton.type = "button";
        detailsButton.textContent = "View Details";
        detailsButton.dataset.action = "details";
        detailsButton.dataset.poId = po.po_id;

        const consumeButton = document.createElement("button");
        consumeButton.type = "button";
        consumeButton.textContent = "Consume Material";
        consumeButton.dataset.action = "consume";
        consumeButton.dataset.poId = po.po_id;

        actionMenu.appendChild(detailsButton);
        actionMenu.appendChild(consumeButton);

        actionContainer.appendChild(actionButton);
        actionContainer.appendChild(actionMenu);

        actionCell.appendChild(actionContainer);

        row.appendChild(poCell);
        row.appendChild(itemCell);
        row.appendChild(plannedCell);
        row.appendChild(goodCell);
        row.appendChild(actionCell);

        tableBody.appendChild(row);
    });
}


// ==========================================
// SEARCH PRODUCTION ORDERS
// ==========================================

document.getElementById("poSearch")
    .addEventListener("input", renderProductionOrders);


// ==========================================
// THREE-DOT ACTION MENU
// ==========================================

document.getElementById("productionOrdersTableBody")
    .addEventListener("click", function (event) {

        const actionButton =
            event.target.closest(".action-button");

        if (actionButton) {

            const currentMenu =
                actionButton.nextElementSibling;

            // Close other open menus
            document.querySelectorAll(".action-menu").forEach(menu => {
                if (menu !== currentMenu) {
                    menu.style.display = "none";
                }
            });

            currentMenu.style.display =
                currentMenu.style.display === "block"
                    ? "none"
                    : "block";

            return;
        }

        const menuAction =
            event.target.closest("[data-action]");

        if (!menuAction) {
            return;
        }

        const poId = menuAction.dataset.poId;

        const selectedOrder = productionOrders.find(po =>
            po.po_id === poId
        );

        if (!selectedOrder) {
            return;
        }

        document.querySelectorAll(".action-menu").forEach(menu => {
            menu.style.display = "none";
        });

        if (menuAction.dataset.action === "details") {
            showProductionOrderDetails(selectedOrder);
        }

        if (menuAction.dataset.action === "consume") {
            openConsumeModal(selectedOrder);
        }
    });


// Close action menus when clicking outside
document.addEventListener("click", function (event) {

    if (!event.target.closest(".action-container")) {

        document.querySelectorAll(".action-menu").forEach(menu => {
            menu.style.display = "none";
        });

    }

});


// ==========================================
// VIEW PRODUCTION ORDER DETAILS
// ==========================================

function showProductionOrderDetails(po) {

    const content =
        document.getElementById("poDetailsContent");

    content.innerHTML = "";

    const details = [
        ["Production Order ID", po.po_id],
        ["Item ID", po.item_id],
        ["Planned Quantity", po.qty_planned],
        ["Good Quantity", po.qty_good]
    ];

    details.forEach(([label, value]) => {

        const row = document.createElement("div");
        row.className = "detail-row";

        const heading = document.createElement("strong");
        heading.textContent = label;

        const text = document.createElement("span");
        text.textContent = value ?? "-";

        row.appendChild(heading);
        row.appendChild(text);

        content.appendChild(row);
    });

    openModal("detailsModal");
}


// ==========================================
// OPEN CREATE PRODUCTION ORDER MODAL
// ==========================================

document.getElementById("createPOButton")
    .addEventListener("click", function () {

        document.getElementById("createPOForm").reset();

        document.getElementById("createPOMessage").textContent = "";

        openModal("createPOModal");
    });


// ==========================================
// CREATE PRODUCTION ORDER
// ==========================================

document.getElementById("createPOForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const message =
            document.getElementById("createPOMessage");

        const data = {
            po_id: document.getElementById("poId").value.trim(),
            item_id: document.getElementById("itemId").value.trim(),
            qty_planned: Number(
                document.getElementById("qtyPlanned").value
            )
        };

        try {

            const response = await fetch(
                `${API_URL}/production-orders/`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(data)
                }
            );

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            message.textContent =
                "Production order created successfully.";

            message.style.color = "green";

            await loadProductionOrders();

            this.reset();

            setTimeout(() => {
                closeModal("createPOModal");
            }, 700);

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";
        }
    });


// ==========================================
// OPEN CONSUME MATERIAL MODAL
// ==========================================

async function openConsumeModal(po) {

    selectedPO = po;
    selectedLot = null;

    document.getElementById("consumeForm").reset();

    document.getElementById("consumePoId").value = po.po_id;
    document.getElementById("lotId").value = "";
    document.getElementById("availableQty").value = "";

    document.getElementById("consumeMessage").textContent = "";

    document.getElementById("lotSuggestions").style.display = "none";

    openModal("consumeModal");

    await loadMaterialLots();
}


// ==========================================
// LOAD MATERIAL LOTS
// ==========================================

async function loadMaterialLots() {

    try {

        const response = await fetch(
            `${API_URL}/lots/?page=1&per_page=100`
        );

        if (!response.ok) {
            throw new Error("Unable to load material lots.");
        }

        const result = await response.json();

        materialLots = result.lots.filter(lot =>

            ["available", "released"].includes(lot.status) &&
            Number(lot.quantity) > 0

        );

    } catch (error) {

        console.error(error);
        throw error;
    }
}


// ==========================================
// SEARCH MATERIAL LOTS
// ==========================================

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

        const emptyMessage = document.createElement("div");
        emptyMessage.className = "suggestion-item";
        emptyMessage.textContent = "No eligible lots found.";

        lotSuggestions.appendChild(emptyMessage);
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


// ==========================================
// CONSUME MATERIAL
// ==========================================

document.getElementById("consumeForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const message =
            document.getElementById("consumeMessage");

        if (!selectedPO || !selectedLot) {

            message.textContent =
                "Please select a material lot from the suggestions.";

            message.style.color = "red";
            return;
        }

        const operationSeq =
            Number(document.getElementById("operationSeq").value);

        const quantity =
            Number(document.getElementById("consumeQty").value);

        if (!Number.isInteger(operationSeq) || operationSeq <= 0) {

            message.textContent =
                "Operation sequence must be a positive whole number.";

            message.style.color = "red";
            return;
        }

        if (!Number.isFinite(quantity) || quantity <= 0) {

            message.textContent =
                "Consumption quantity must be greater than zero.";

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
            `Consume ${quantity} ${selectedLot.unit} from ${selectedLot.lot_number} for ${selectedPO.po_id}?`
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

            if (!response.ok) {
                throw new Error(await getErrorMessage(response));
            }

            const result = await response.json();

            message.textContent =
                `Material consumed successfully. Link ID: ${result.link_id}`;

            message.style.color = "green";

            await loadMaterialLots();
            await loadProductionOrders();

            this.reset();

            selectedPO = null;
            selectedLot = null;

            setTimeout(() => {
                closeModal("consumeModal");
            }, 900);

        } catch (error) {

            message.textContent = error.message;
            message.style.color = "red";
        }
    });


// ==========================================
// INITIAL PAGE LOAD
// ==========================================

loadProductionOrders();

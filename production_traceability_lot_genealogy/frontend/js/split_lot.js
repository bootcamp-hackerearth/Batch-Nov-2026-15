
// ==========================================
// TRACEFLOW - SPLIT LOT
// Frontend API Integration
// ==========================================

const API_URL = "http://127.0.0.1:5000/api/lots";

// Get HTML elements
const childLotsContainer = document.getElementById("childLotsContainer");
const addChildBtn = document.getElementById("addChildBtn");
const splitLotForm = document.getElementById("splitLotForm");
const splitBtn = document.getElementById("splitBtn");

const responseMessage = document.getElementById("responseMessage");
const quantityMessage = document.getElementById("quantityMessage");

const parentLoading = document.getElementById("parentLoading");
const parentDetails = document.getElementById("parentDetails");

const parentTotalElement = document.getElementById("parentTotal");
const childTotalElement = document.getElementById("childTotal");
const remainingQuantityElement = document.getElementById("remainingQuantity");

let parentLot = null;
let parentLotId = null;
let childCount = 0;


// ==========================================
// GET LOT ID FROM URL
// ==========================================

const params = new URLSearchParams(window.location.search);

parentLotId = params.get("lot_id");


// ==========================================
// DISPLAY MESSAGE
// ==========================================

function showMessage(message, type) {

    responseMessage.textContent = message;
    responseMessage.className = `alert alert-${type}`;

}


// ==========================================
// FORMAT QUANTITY
// ==========================================

function formatQuantity(value) {

    return Number(value).toLocaleString("en-IN", {
        maximumFractionDigits: 3
    });

}


// ==========================================
// FETCH PARENT LOT
// ==========================================

async function loadParentLot() {

    if (!parentLotId) {

        parentLoading.textContent = "Parent lot ID is missing.";
        showMessage("Please select a lot from View Lots.", "danger");

        return;
    }

    try {

        const response = await fetch(API_URL);

        const lots = await response.json();

        if (!response.ok) {
            throw new Error(lots.message || "Unable to fetch lots.");
        }

        if (!Array.isArray(lots)) {
            throw new Error("Unexpected API response.");
        }

        parentLot = lots.find(lot =>
            String(lot.lot_id ?? lot.id) === String(parentLotId)
        );

        if (!parentLot) {

            throw new Error("Parent lot not found.");
        }

        displayParentLot();

        // Do not allow splitting held or consumed lots
        if (
            parentLot.status === "hold" ||
            parentLot.status === "consumed"
        ) {

            showMessage(
                `This lot cannot be split because its status is ${parentLot.status}.`,
                "danger"
            );

            addChildBtn.disabled = true;
            splitBtn.disabled = true;

            return;
        }

        parentLoading.classList.add("d-none");
        parentDetails.classList.remove("d-none");

        // Start with two child lots
        addChildLot();
        addChildLot();

        updateQuantitySummary();

    } catch (error) {

        console.error("Parent Lot Error:", error);

        parentLoading.textContent = error.message;

        showMessage(error.message, "danger");

    }

}


// ==========================================
// DISPLAY PARENT LOT DETAILS
// ==========================================

function displayParentLot() {

    document.getElementById("parentLotNumber").textContent =
        parentLot.lot_number ?? "-";

    document.getElementById("parentItemId").textContent =
        parentLot.item_id ?? "-";

    document.getElementById("parentSupplierId").textContent =
        parentLot.supplier_id ?? "-";

    document.getElementById("parentQuantity").textContent =
        `${parentLot.quantity} ${parentLot.unit}`;

    document.getElementById("parentUnit").textContent =
        parentLot.unit ?? "-";

    document.getElementById("parentStatus").textContent =
        parentLot.status ?? "-";

    parentTotalElement.textContent =
        `${parentLot.quantity} ${parentLot.unit}`;

}


// ==========================================
// ADD CHILD LOT
// ==========================================

function addChildLot() {

    childCount++;

    const childCard = document.createElement("div");

    childCard.className = "child-lot-card";

    childCard.innerHTML = `

        <div class="child-lot-heading">

            <h6>
                <i class="bi bi-box-seam me-2"></i>
                Child Lot ${childCount}
            </h6>

            <button
                type="button"
                class="btn btn-outline-danger btn-sm remove-child"
            >
                <i class="bi bi-trash"></i>
                Remove
            </button>

        </div>

        <div class="row g-3">

            <div class="col-md-6">

                <label class="form-label">
                    Child Lot Number *
                </label>

                <input
                    type="text"
                    class="form-control child-lot-number"
                    placeholder="Enter child lot number"
                    required
                >

            </div>

            <div class="col-md-6">

                <label class="form-label">
                    Quantity *
                </label>

                <input
                    type="number"
                    class="form-control child-quantity"
                    placeholder="Enter quantity"
                    min="0.001"
                    step="0.001"
                    required
                >

            </div>

            <div class="col-md-6">

                <label class="form-label">
                    Supplier Lot Number
                </label>

                <input
                    type="text"
                    class="form-control child-supplier-lot"
                    placeholder="Optional supplier lot number"
                >

            </div>

            <div class="col-md-6">

                <label class="form-label">
                    Item ID
                </label>

                <input
                    type="text"
                    class="form-control"
                    value="${escapeAttribute(parentLot.item_id)}"
                    readonly
                >

            </div>

            <div class="col-md-6">

                <label class="form-label">
                    Supplier ID
                </label>

                <input
                    type="text"
                    class="form-control"
                    value="${escapeAttribute(parentLot.supplier_id)}"
                    readonly
                >

            </div>

            <div class="col-md-6">

                <label class="form-label">
                    Unit
                </label>

                <input
                    type="text"
                    class="form-control"
                    value="${escapeAttribute(parentLot.unit)}"
                    readonly
                >

            </div>

        </div>

    `;

    childLotsContainer.appendChild(childCard);

    // Remove child lot
    childCard.querySelector(".remove-child").addEventListener(
        "click",
        function () {

            if (childLotsContainer.children.length <= 2) {

                showMessage(
                    "At least two child lots are required.",
                    "warning"
                );

                return;
            }

            childCard.remove();

            updateQuantitySummary();

        }
    );

    // Update quantity whenever input changes
    childCard.querySelector(".child-quantity").addEventListener(
        "input",
        updateQuantitySummary
    );

    childCard.querySelector(".child-lot-number").addEventListener(
        "input",
        updateQuantitySummary
    );

    updateQuantitySummary();

}


// ==========================================
// ESCAPE HTML ATTRIBUTES
// ==========================================

function escapeAttribute(value) {

    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);

}


// ==========================================
// ADD CHILD BUTTON
// ==========================================

addChildBtn.addEventListener("click", function () {

    if (!parentLot) return;

    addChildLot();

});


// ==========================================
// GET CHILD LOT DATA
// ==========================================

function getChildLots() {

    const cards = childLotsContainer.querySelectorAll(".child-lot-card");

    const children = [];

    cards.forEach(card => {

        children.push({

            lot_number: card.querySelector(".child-lot-number").value.trim(),

            item_id: parentLot.item_id,

            quantity: Number(
                card.querySelector(".child-quantity").value
            ),

            unit: parentLot.unit,

            supplier_id: parentLot.supplier_id,

            supplier_lot_no:
                card.querySelector(".child-supplier-lot").value.trim() || null

        });

    });

    return children;

}


// ==========================================
// VALIDATE AND UPDATE QUANTITIES
// ==========================================

function updateQuantitySummary() {

    if (!parentLot) return;

    const children = getChildLots();

    const scale = 1000;

    const parentQuantity =
        Math.round(Number(parentLot.quantity) * scale);

    const childQuantity = children.reduce((total, child) => {

        const quantity = Number.isFinite(child.quantity)
            ? Math.round(child.quantity * scale)
            : 0;

        return total + quantity;

    }, 0);

    const remaining = parentQuantity - childQuantity;

    parentTotalElement.textContent =
        `${formatQuantity(parentQuantity / scale)} ${parentLot.unit}`;

    childTotalElement.textContent =
        `${formatQuantity(childQuantity / scale)} ${parentLot.unit}`;

    remainingQuantityElement.textContent =
        `${formatQuantity(remaining / scale)} ${parentLot.unit}`;

    const validQuantities = children.every(child =>
        Number.isFinite(child.quantity) &&
        child.quantity > 0 &&
        Number.isInteger(child.quantity * scale)
    );

    const validLotNumbers = children.every(child =>
        child.lot_number.length > 0
    );

    const quantityMatches = remaining === 0;

    const valid = (
        children.length >= 2 &&
        validQuantities &&
        validLotNumbers &&
        quantityMatches
    );

    if (valid) {

        quantityMessage.textContent =
            "Child quantities match the parent quantity. Ready to split!";

        quantityMessage.className =
            "small mt-3 mb-0 quantity-valid";

    } else if (remaining < 0) {

        quantityMessage.textContent =
            "Child quantities exceed the parent quantity.";

        quantityMessage.className =
            "small mt-3 mb-0 quantity-invalid";

    } else if (remaining > 0) {

        quantityMessage.textContent =
            "Remaining quantity must be distributed among child lots.";

        quantityMessage.className =
            "small mt-3 mb-0 quantity-pending";

    } else {

        quantityMessage.textContent =
            "Please enter valid quantities and lot numbers.";

        quantityMessage.className =
            "small mt-3 mb-0 quantity-invalid";

    }

    splitBtn.disabled = !valid;

}


// ==========================================
// CREATE SPLIT REQUEST
// ==========================================

splitLotForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!parentLot) return;

    const childLots = getChildLots();

    // Final validation
    updateQuantitySummary();

    if (splitBtn.disabled) {

        showMessage(
            "Please check child lot details and quantities.",
            "danger"
        );

        return;
    }

    // Confirmation
    const confirmed = window.confirm(
        "Are you sure you want to split this parent lot? This action will change the parent lot status to consumed."
    );

    if (!confirmed) return;

    const splitData = {

        child_lots: childLots,

        reason: document.getElementById("reason").value.trim() || null

    };

    splitBtn.disabled = true;

    splitBtn.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2"></span>
        Splitting...
    `;

    try {

        const response = await fetch(
            `${API_URL}/${encodeURIComponent(parentLotId)}/split`,
            {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(splitData)

            }
        );

        const result = await response.json().catch(() => ({}));

        if (!response.ok) {

            throw new Error(
                result.error ||
                result.message ||
                "Unable to split lot."
            );

        }

        showMessage(
            result.message || "Lot split successfully!",
            "success"
        );

        // Display created child lots
        if (Array.isArray(result.child_lots)) {

            const createdNumbers = result.child_lots
                .map(lot => lot.lot_number)
                .join(", ");

            showMessage(
                `Lot split successfully! Created child lots: ${createdNumbers}`,
                "success"
            );

        }

        // Prevent accidental duplicate submission
        splitLotForm.querySelectorAll("input, textarea").forEach(input => {
            input.disabled = true;
        });

        addChildBtn.disabled = true;
        splitBtn.disabled = true;

        splitBtn.innerHTML = `
            <i class="bi bi-check-circle me-2"></i>
            Split Completed
        `;

    } catch (error) {

        console.error("Split Lot Error:", error);

        showMessage(error.message, "danger");

        splitBtn.disabled = false;

        splitBtn.innerHTML = `
            <i class="bi bi-scissors me-2"></i>
            Split Lot
        `;

        updateQuantitySummary();

    }

});


// ==========================================
// INITIALIZE PAGE
// ==========================================

loadParentLot();


 // ==========================================
 // TRACEFLOW - VIEW LOTS
 // Frontend API Integration
 // ==========================================

const API_URL = "http://127.0.0.1:5000/api/lots";
const HOLD_API_URL = "http://127.0.0.1:5000/api/holds/lots";

const lotsTable = document.getElementById("lotsTable");
const statusFilter = document.getElementById("statusFilter");
const lotMessage = document.getElementById("lotMessage");

// Hold modal elements
const holdModal = document.getElementById("holdModal");
const holdForm = document.getElementById("holdForm");
const selectedLotId = document.getElementById("selectedLotId");

const holdReasonInput = document.getElementById("holdReason");
const inspectionReferenceInput =
    document.getElementById("inspectionReference");

const confirmHoldButton = document.getElementById("confirmHold");

let allLots = [];
let selectedHoldLotId = null;


// ==========================================
// DISPLAY MESSAGE
// ==========================================

function showMessage(message, type) {

    lotMessage.textContent = message;
    lotMessage.className = `alert alert-${type}`;

}


// ==========================================
// DISPLAY LOTS
// ==========================================

function displayLots(lots) {

    lotsTable.innerHTML = "";

    if (lots.length === 0) {

        lotsTable.innerHTML = `
            <tr>
                <td colspan="6" class="text-center">
                    No lots found.
                </td>
            </tr>
        `;

        return;
    }

    lots.forEach(lot => {

        const row = document.createElement("tr");

        const values = [
            lot.lot_number,
            lot.item_id,
            lot.quantity,
            lot.unit,
            lot.status
        ];

        values.forEach(value => {

            const cell = document.createElement("td");
            cell.textContent = value ?? "-";
            row.appendChild(cell);

        });


        // ACTION COLUMN
        const actionCell = document.createElement("td");

        const lotId = lot.lot_id ?? lot.id;

        const validId =
            lotId !== undefined &&
            lotId !== null &&
            String(lotId).trim() !== "";

        const status = String(lot.status || "").toLowerCase();


        // ----------------------------------
        // SPLIT BUTTON
        // ----------------------------------

        const splitButton = document.createElement("button");

        splitButton.type = "button";
        splitButton.className = "btn btn-primary btn-sm me-2";

        splitButton.innerHTML = `
            <i class="bi bi-scissors me-1"></i>
            Split
        `;

        const canSplit = validId &&
            !["hold", "consumed"].includes(status);

        splitButton.disabled = !canSplit;

        splitButton.title = canSplit
            ? "Split this lot"
            : "This lot cannot be split.";

        if (canSplit) {

            splitButton.addEventListener("click", () => {

                window.location.href =
                    `split_lot.html?lot_id=${encodeURIComponent(lotId)}`;

            });

        }

        actionCell.appendChild(splitButton);


        // ----------------------------------
        // HOLD BUTTON
        // ----------------------------------

        const holdButton = document.createElement("button");

        holdButton.type = "button";
        holdButton.className = "btn btn-warning btn-sm";

        holdButton.innerHTML = `
            <i class="bi bi-pause-circle me-1"></i>
            Hold
        `;

        holdButton.disabled = !validId || status === "hold";

        holdButton.title = status === "hold"
            ? "This lot is already on hold."
            : "Place this lot on hold.";

        if (validId && status !== "hold") {

            holdButton.addEventListener("click", () => {
                openHoldModal(lotId);
            });

        }

        actionCell.appendChild(holdButton);

        row.appendChild(actionCell);

        lotsTable.appendChild(row);

    });

}


// ==========================================
// OPEN HOLD MODAL
// ==========================================

function openHoldModal(lotId) {

    selectedHoldLotId = lotId;

    selectedLotId.textContent = lotId;

    holdForm.reset();

    confirmHoldButton.disabled = false;

    confirmHoldButton.innerHTML = `
        <i class="bi bi-pause-circle me-1"></i>
        Place on Hold
    `;

    holdModal.classList.add("active");
    holdModal.setAttribute("aria-hidden", "false");

    holdReasonInput.focus();

}


// ==========================================
// CLOSE HOLD MODAL
// ==========================================

function closeHoldModal() {

    holdModal.classList.remove("active");
    holdModal.setAttribute("aria-hidden", "true");

    selectedHoldLotId = null;

    holdForm.reset();

    confirmHoldButton.disabled = false;

    confirmHoldButton.innerHTML = `
        <i class="bi bi-pause-circle me-1"></i>
        Place on Hold
    `;

}


// Close icon
document.getElementById("closeHoldModal")
    .addEventListener("click", closeHoldModal);


// Cancel button
document.getElementById("cancelHold")
    .addEventListener("click", closeHoldModal);


// Click outside modal
holdModal.addEventListener("click", event => {

    if (event.target === holdModal) {
        closeHoldModal();
    }

});


// Escape key
document.addEventListener("keydown", event => {

    if (
        event.key === "Escape" &&
        holdModal.classList.contains("active")
    ) {
        closeHoldModal();
    }

});


// ==========================================
// SUBMIT HOLD FORM
// ==========================================

holdForm.addEventListener("submit", async event => {

    event.preventDefault();

    if (!selectedHoldLotId) return;

    const holdReason = holdReasonInput.value.trim();

    const inspectionReference =
        inspectionReferenceInput.value.trim();

    if (!holdReason || !inspectionReference) {

        showMessage(
            "Please fill in all required fields.",
            "warning"
        );

        return;

    }

    try {

        confirmHoldButton.disabled = true;

        confirmHoldButton.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2"></span>
            Processing...
        `;

        const response = await fetch(
            `${HOLD_API_URL}/${encodeURIComponent(selectedHoldLotId)}`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    hold_reason: holdReason,
                    inspection_reference: inspectionReference
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                result.error ||
                result.message ||
                "Failed to place lot on hold."
            );

        }

        // Close popup after successful request
        closeHoldModal();

        showMessage(
            result.message || "Lot placed on hold successfully.",
            "success"
        );

        // Refresh lots
        await loadLots();

    } catch (error) {

        console.error("Hold Lot Error:", error);

        showMessage(error.message, "danger");

        confirmHoldButton.disabled = false;

        confirmHoldButton.innerHTML = `
            <i class="bi bi-pause-circle me-1"></i>
            Place on Hold
        `;

    }

});


// ==========================================
// POPULATE STATUS FILTER
// ==========================================

function populateStatusFilter() {

    const previousStatus = statusFilter.value;

    const statuses = [
        ...new Set(
            allLots
                .map(lot => lot.status)
                .filter(Boolean)
        )
    ];

    statusFilter.innerHTML = `
        <option value="all">All Lots</option>
    `;

    statuses.forEach(status => {

        const option = document.createElement("option");

        option.value = status;

        option.textContent =
            status.charAt(0).toUpperCase() + status.slice(1);

        statusFilter.appendChild(option);

    });

    if (
        previousStatus === "all" ||
        statuses.includes(previousStatus)
    ) {

        statusFilter.value = previousStatus;

    }

}


// ==========================================
// STATUS FILTER
// ==========================================

statusFilter.addEventListener("change", () => {

    const selectedStatus = statusFilter.value;

    const filteredLots = selectedStatus === "all"
        ? allLots
        : allLots.filter(
            lot => lot.status === selectedStatus
        );

    displayLots(filteredLots);

});


// ==========================================
// FETCH LOTS FROM BACKEND
// ==========================================

async function loadLots() {

    showMessage("Loading lots...", "info");

    try {

        const response = await fetch(API_URL);

        const data = await response.json();

        if (!response.ok) {

            throw new Error(
                data.message || data.error || "Failed to load lots."
            );

        }

        if (!Array.isArray(data)) {

            throw new Error("Unexpected API response.");

        }

        allLots = data;

        populateStatusFilter();

        const selectedStatus = statusFilter.value;

        const filteredLots = selectedStatus === "all"
            ? allLots
            : allLots.filter(
                lot => lot.status === selectedStatus
            );

        displayLots(filteredLots);

        lotMessage.className = "alert d-none";

    } catch (error) {

        console.error("Load Lots Error:", error);

        showMessage(error.message, "danger");

    }

}


// ==========================================
// INITIALIZE
// ==========================================

loadLots();

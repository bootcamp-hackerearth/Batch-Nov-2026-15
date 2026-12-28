
// ==========================================
// TRACEFLOW - VIEW LOTS
// Frontend API Integration
// ==========================================

const API_URL = "http://127.0.0.1:5000/api/lots";
const HOLD_API_URL = "http://127.0.0.1:5000/api/holds/lots";
const HOLD_HISTORY_API_URL = "http://127.0.0.1:5000/api/holds/lots";
const RELEASE_API_URL = "http://127.0.0.1:5000/api/holds";

const lotsTable = document.getElementById("lotsTable");
const statusFilter = document.getElementById("statusFilter");
const lotMessage = document.getElementById("lotMessage");

// ==========================================
// HOLD MODAL ELEMENTS
// ==========================================

const holdModal = document.getElementById("holdModal");
const holdForm = document.getElementById("holdForm");
const selectedLotId = document.getElementById("selectedLotId");
const holdReasonInput = document.getElementById("holdReason");
const inspectionReferenceInput =
    document.getElementById("inspectionReference");
const confirmHoldButton = document.getElementById("confirmHold");

// ==========================================
// RELEASE MODAL ELEMENTS
// ==========================================

const releaseModal = document.getElementById("releaseModal");
const releaseForm = document.getElementById("releaseForm");
const selectedHoldId = document.getElementById("selectedHoldId");

const qualityApprovalReferenceInput =
    document.getElementById("qualityApprovalReference");

const releaseReasonInput =
    document.getElementById("releaseReason");

const confirmReleaseButton =
    document.getElementById("confirmRelease");

let allLots = [];
let selectedHoldLotId = null;
let selectedReleaseHoldId = null;

// ==========================================
// DISPLAY MESSAGE
// ==========================================

function showMessage(message, type) {
    lotMessage.textContent = message;
    lotMessage.className = `alert alert-${type}`;
}

// ==========================================
// GET ACTIVE HOLD ID
// ==========================================

function getActiveHoldId(lot) {
    return (
        lot.active_hold_id ??
        lot.hold_id ??
        lot.active_hold?.hold_id ??
        lot.hold?.hold_id ??
        null
    );
}

// ==========================================
// FETCH ACTIVE HOLD ID FOR EACH HELD LOT
// ==========================================

async function attachActiveHoldIds(lots) {

    return Promise.all(
        lots.map(async lot => {

            const status = String(lot.status || "").toLowerCase();

            if (status !== "hold") {
                return lot;
            }

            const lotId = lot.lot_id ?? lot.id;

            if (!lotId) {
                return {
                    ...lot,
                    active_hold_id: null
                };
            }

            try {

                const response = await fetch(
                    `${HOLD_HISTORY_API_URL}/${encodeURIComponent(lotId)}`
                );

                const history = await response.json();

                if (!response.ok) {
                    throw new Error(
                        history.error || "Failed to fetch hold history."
                    );
                }

                if (!Array.isArray(history)) {
                    throw new Error("Invalid hold history response.");
                }

                // Find the latest hold that has not been released
                const activeHold = history.find(
                    hold => hold.released_at == null
                );

                console.log("Lot ID:", lotId);
                console.log("Active Hold:", activeHold);

                return {
                    ...lot,
                    active_hold_id: activeHold?.hold_id ?? null
                };

            } catch (error) {

                console.error(
                    `Failed to retrieve hold for lot ${lotId}:`,
                    error
                );

                return {
                    ...lot,
                    active_hold_id: null
                };
            }
        })
    );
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
        const holdId = getActiveHoldId(lot);

        // SPLIT BUTTON
        const splitButton = document.createElement("button");

        splitButton.type = "button";
        splitButton.className = "btn btn-primary btn-sm me-2";

        splitButton.innerHTML = `
            <i class="bi bi-scissors me-1"></i>
            Split
        `;

        const canSplit =
            validId &&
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

        // HOLD BUTTON
        if (status !== "hold") {

            const holdButton = document.createElement("button");

            holdButton.type = "button";
            holdButton.className = "btn btn-warning btn-sm";

            holdButton.innerHTML = `
                <i class="bi bi-pause-circle me-1"></i>
                Hold
            `;

            holdButton.disabled = !validId;

            if (validId) {
                holdButton.addEventListener("click", () => {
                    openHoldModal(lotId);
                });
            }

            actionCell.appendChild(holdButton);
        }

        // RELEASE BUTTON
        if (status === "hold") {

            const releaseButton = document.createElement("button");

            releaseButton.type = "button";
            releaseButton.className = "btn btn-success btn-sm";

            releaseButton.innerHTML = `
                <i class="bi bi-check-circle me-1"></i>
                Release
            `;

            releaseButton.disabled = !holdId;

            releaseButton.title = holdId
                ? "Release this lot from hold."
                : "Active hold ID could not be retrieved.";

            if (holdId) {
                releaseButton.addEventListener("click", () => {
                    openReleaseModal(holdId);
                });
            }

            actionCell.appendChild(releaseButton);
        }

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

document.getElementById("closeHoldModal")
    .addEventListener("click", closeHoldModal);

document.getElementById("cancelHold")
    .addEventListener("click", closeHoldModal);

holdModal.addEventListener("click", event => {
    if (event.target === holdModal) {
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
        showMessage("Please fill in all required fields.", "warning");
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

        closeHoldModal();

        showMessage(
            result.message || "Lot placed on hold successfully.",
            "success"
        );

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
// OPEN RELEASE MODAL
// ==========================================

function openReleaseModal(holdId) {

    selectedReleaseHoldId = holdId;
    selectedHoldId.textContent = holdId;

    releaseForm.reset();

    confirmReleaseButton.disabled = false;

    confirmReleaseButton.innerHTML = `
        <i class="bi bi-check-circle me-1"></i>
        Release Lot
    `;

    releaseModal.classList.add("active");
    releaseModal.setAttribute("aria-hidden", "false");

    qualityApprovalReferenceInput.focus();
}

// ==========================================
// CLOSE RELEASE MODAL
// ==========================================

function closeReleaseModal() {

    releaseModal.classList.remove("active");
    releaseModal.setAttribute("aria-hidden", "true");

    selectedReleaseHoldId = null;

    releaseForm.reset();
    confirmReleaseButton.disabled = false;

    confirmReleaseButton.innerHTML = `
        <i class="bi bi-check-circle me-1"></i>
        Release Lot
    `;
}

document.getElementById("closeReleaseModal")
    .addEventListener("click", closeReleaseModal);

document.getElementById("cancelRelease")
    .addEventListener("click", closeReleaseModal);

releaseModal.addEventListener("click", event => {
    if (event.target === releaseModal) {
        closeReleaseModal();
    }
});

// ==========================================
// SUBMIT RELEASE FORM
// ==========================================

releaseForm.addEventListener("submit", async event => {

    event.preventDefault();

    if (!selectedReleaseHoldId) return;

    const approvalReference =
        qualityApprovalReferenceInput.value.trim();

    const releaseReason =
        releaseReasonInput.value.trim();

    if (!approvalReference || !releaseReason) {

        showMessage(
            "Please provide quality approval reference and release reason.",
            "warning"
        );

        return;
    }

    try {

        confirmReleaseButton.disabled = true;

        confirmReleaseButton.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2"></span>
            Releasing...
        `;

        const response = await fetch(
            `${RELEASE_API_URL}/${encodeURIComponent(selectedReleaseHoldId)}/release`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    quality_approval_reference: approvalReference,
                    release_reason: releaseReason
                })
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.error ||
                result.message ||
                "Failed to release lot."
            );
        }

        closeReleaseModal();

        showMessage(
            result.message || "Lot hold released successfully.",
            "success"
        );

        await loadLots();

    } catch (error) {

        console.error("Release Lot Error:", error);
        showMessage(error.message, "danger");

        confirmReleaseButton.disabled = false;

        confirmReleaseButton.innerHTML = `
            <i class="bi bi-check-circle me-1"></i>
            Release Lot
        `;
    }
});

// ==========================================
// ESCAPE KEY - CLOSE MODALS
// ==========================================

document.addEventListener("keydown", event => {

    if (event.key === "Escape") {

        if (holdModal.classList.contains("active")) {
            closeHoldModal();
        }

        if (releaseModal.classList.contains("active")) {
            closeReleaseModal();
        }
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
                data.message ||
                data.error ||
                "Failed to load lots."
            );
        }

        if (!Array.isArray(data)) {
            throw new Error("Unexpected API response.");
        }

        // IMPORTANT: Fetch active hold IDs
        allLots = await attachActiveHoldIds(data);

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


// ==========================================
// TRACEFLOW - VIEW LOTS
// Frontend API Integration
// ==========================================

const API_URL = "http://127.0.0.1:5000/api/lots";

const lotsTable = document.getElementById("lotsTable");
const statusFilter = document.getElementById("statusFilter");
const lotMessage = document.getElementById("lotMessage");

let allLots = [];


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

        const splitButton = document.createElement("button");

        splitButton.type = "button";
        splitButton.className = "btn btn-primary btn-sm";

        splitButton.innerHTML = `
            <i class="bi bi-scissors me-1"></i>
            Split
        `;


        // Support both lot_id and id
        const lotId = lot.lot_id ?? lot.id;

        // Disable split for invalid IDs and unavailable statuses
        const canSplit = (
            lotId !== undefined &&
            lotId !== null &&
            String(lotId).trim() !== "" &&
            !["hold", "consumed"].includes(
                String(lot.status).toLowerCase()
            )
        );

        splitButton.disabled = !canSplit;

        if (!canSplit) {

            splitButton.title = "This lot cannot be split.";

        } else {

            splitButton.addEventListener("click", () => {

                window.location.href =
                    `split_lot.html?lot_id=${encodeURIComponent(lotId)}`;

            });

        }

        actionCell.appendChild(splitButton);

        row.appendChild(actionCell);

        lotsTable.appendChild(row);

    });

}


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

    // Preserve previous filter if still available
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
        : allLots.filter(lot => lot.status === selectedStatus);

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

        // Apply currently selected filter
        const selectedStatus = statusFilter.value;

        const filteredLots = selectedStatus === "all"
            ? allLots
            : allLots.filter(lot => lot.status === selectedStatus);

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

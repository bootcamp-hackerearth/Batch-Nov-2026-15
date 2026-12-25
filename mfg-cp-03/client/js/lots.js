console.log("LOTS.JS LOADED");
const API_URL = "http://127.0.0.1:5000/api/v1/lots";

const PAGE_SIZE = 20;

let currentPage = 1;
let totalPages = 1;
let currentLots = [];
let currentSearch = null;

// Store the IDs of selected lots
let selectedLotIds = new Set();

const splitButton = document.getElementById("openSplitButton");
const mergeButton = document.getElementById("openMergeButton");

// Disable both buttons initially
splitButton.disabled = true;
mergeButton.disabled = true;

// Keep frontend-only status changes during this page session.
const statusOverrides = {};

// HTML elements
const lotsTableBody = document.getElementById("lotsTableBody");
const totalLots = document.getElementById("totalLots");
const pageInfo = document.getElementById("pageInfo");
const pageMessage = document.getElementById("pageMessage");

const searchField = document.getElementById("searchField");
const searchInput = document.getElementById("searchInput");

const previousPageButton =
    document.getElementById("previousPageButton");

const nextPageButton =
    document.getElementById("nextPageButton");


// Show messages
function showMessage(element, message, color = "black") {
    element.textContent = message;
    element.style.color = color;
}


// Load lots from Flask API
async function loadLots() {

    lotsTableBody.innerHTML = `
        <tr>
            <td colspan="11">Loading lots...</td>
        </tr>
    `;

    showMessage(pageMessage, "");

    const params = new URLSearchParams({
        page: currentPage,
        per_page: PAGE_SIZE
    });

    let url = `${API_URL}/?${params}`;

    // If searching, use the search endpoint.
    if (currentSearch) {
        const searchParams = new URLSearchParams({
            ...Object.fromEntries(params),
            [currentSearch.field]: currentSearch.value
        });

        url = `${API_URL}/search?${searchParams}`;
    }

    try {

        const response = await fetch(url);
        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.message || result.error || "Unable to load lots."
            );
        }

        currentLots = result.lots.map(lot => ({
            ...lot,
            status: statusOverrides[lot.lot_id] ?? lot.status
        }));

        totalPages = Math.max(result.total_pages, 1);

        renderLots();

        totalLots.textContent =
            `Total Lots: ${result.total}`;

        pageInfo.textContent =
            `Page ${result.page} of ${totalPages}`;

        previousPageButton.disabled = currentPage <= 1;
        nextPageButton.disabled = currentPage >= totalPages;

    } catch (error) {

        lotsTableBody.innerHTML = `
            <tr>
                <td colspan="10">Failed to load lots.</td>
            </tr>
        `;

        showMessage(pageMessage, error.message, "red");

        totalLots.textContent = "Unable to load lots.";
        pageInfo.textContent = "";
        
        console.error("Load lots error:", error);
    }
}


// Display lots in the table

function renderLots() {

    lotsTableBody.innerHTML = "";

    if (currentLots.length === 0) {
        lotsTableBody.innerHTML = `
            <tr>
                <td colspan="11">No lots found.</td>
            </tr>
        `;
        return;
    }

    currentLots.forEach(lot => {

        const row = document.createElement("tr");

        // Checkbox column
        const checkboxCell = document.createElement("td");
        const checkbox = document.createElement("input");

        checkbox.type = "checkbox";
        checkbox.checked = selectedLotIds.has(lot.lot_id);
        checkbox.setAttribute("aria-label", `Select lot ${lot.lot_number}`);

        checkbox.addEventListener("change", function () {

            if (this.checked) {
                selectedLotIds.add(lot.lot_id);
            } else {
                selectedLotIds.delete(lot.lot_id);
            }

            updateSelectionButtons();
        });

        checkboxCell.appendChild(checkbox);
        row.appendChild(checkboxCell);

        // Existing lot details
        const values = [
            lot.lot_id,
            lot.lot_number,
            lot.item_id,
            lot.quantity,
            lot.unit,
            lot.status,
            lot.supplier_id,
            lot.supplier_lot_no,
            lot.received_at
                ? new Date(lot.received_at).toLocaleString()
                : "-"
        ];

        values.forEach((value, index) => {

            const cell = document.createElement("td");

            // Status column
            if (index === 5) {

                const statusBadge = document.createElement("span");
                const status = (value || "unknown").toLowerCase();

                statusBadge.className = `status-badge status-${status}`;
                statusBadge.textContent = value || "-";

                cell.appendChild(statusBadge);

            } else {

                cell.textContent =
                    value === null || value === undefined || value === ""
                        ? "-"
                        : String(value);
            }

            row.appendChild(cell);
        });

        // Existing Actions button
        const actionCell = document.createElement("td");
        const actionButton = document.createElement("button");

        actionButton.textContent = "⋮";
        actionButton.className = "btn btn-light";
        actionButton.title = "View lot details";

        actionButton.addEventListener("click", () => {
            openLotDetails(lot);
        });

        actionCell.appendChild(actionButton);
        row.appendChild(actionCell);

        lotsTableBody.appendChild(row);
    });

    updateSelectionButtons();
}

// Enable or disable Split and Merge buttons
function updateSelectionButtons() {

    const selectedCount = selectedLotIds.size;

    splitButton.disabled = selectedCount !== 1;
    mergeButton.disabled = selectedCount < 2;
}



// Search lots
document.getElementById("searchButton")
    .addEventListener("click", function () {

        const field = searchField.value;
        const value = searchInput.value.trim();

        if (!value) {
            showMessage(
                pageMessage,
                "Please enter a value to search.",
                "red"
            );
            return;
        }

        currentSearch = {
            field: field,
            value: value
        };

        currentPage = 1;

        loadLots();
    });


// Search when Enter is pressed
searchInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {
        document.getElementById("searchButton").click();
    }
});


// Clear search
document.getElementById("clearSearchButton")
    .addEventListener("click", function () {

        searchInput.value = "";
        currentSearch = null;
        currentPage = 1;

        loadLots();
    });


// Previous page
previousPageButton.addEventListener("click", function () {

    if (currentPage > 1) {
        currentPage--;
        loadLots();
    }
});


// Next page
nextPageButton.addEventListener("click", function () {

    if (currentPage < totalPages) {
        currentPage++;
        loadLots();
    }
});


// Open popup
function openModal(modalId) {
    document.getElementById(modalId).classList.remove("hidden");
}


// Close popup
function closeModal(modalId) {
    document.getElementById(modalId).classList.add("hidden");
}


// Close buttons
document.querySelectorAll("[data-close]").forEach(button => {

    button.addEventListener("click", function () {
        closeModal(button.dataset.close);
    });
});


// Open New Lot popup
document.getElementById("newLotButton")
    .addEventListener("click", function () {
        openModal("newLotModal");
    });


// Open Split Lot popup for the selected lot
document.getElementById("openSplitButton")
    .addEventListener("click", function () {

        if (selectedLotIds.size !== 1) {
            return;
        }

        const selectedLotId = [...selectedLotIds][0];

        const lot = currentLots.find(
            item => item.lot_id === selectedLotId
        );

        if (!lot) {
            showMessage(
                pageMessage,
                "Please select a lot from the current page.",
                "red"
            );
            return;
        }

        // Store the selected parent lot
        splitParentLot = lot;

        // Display lot details
        document.getElementById("splitLotDetails").innerHTML = `
            <p><strong>Lot Number:</strong> ${lot.lot_number}</p>
            <p><strong>Item ID:</strong> ${lot.item_id}</p>
            <p><strong>Quantity:</strong> ${lot.quantity} ${lot.unit}</p>
            <p><strong>Status:</strong> ${lot.status}</p>
            <p><strong>Supplier:</strong> ${lot.supplier_id || "-"}</p>
        `;

        // Reset split form
        document.getElementById("splitQuantitySummary").textContent =
            "Enter the quantity for each child lot.";

        document.getElementById("splitLotButton").disabled = true;

        showMessage(
            document.getElementById("splitResponseMessage"),
            ""
        );

        openModal("splitLotModal");
    });


// Open Merge Lots popup
document.getElementById("openMergeButton")
    .addEventListener("click", function () {
        openModal("mergeLotModal");
    });


// Open lot details
let selectedLot = null;
let splitParentLot = null;


// Generate quantity fields based on the selected split count
function generateSplitQuantityFields() {

    if (!splitParentLot) {
        return;
    }

    const splitCount = Number(
        document.getElementById("splitCount").value
    );

    const container = document.getElementById(
        "splitQuantitiesContainer"
    );

    container.innerHTML = "";

    // Split count must be at least 2
    if (!Number.isInteger(splitCount) || splitCount < 2 || splitCount > 10) {
        document.getElementById("splitQuantitySummary").textContent =
            "Enter a valid split count (minimum 2, maximum 10).";

        document.getElementById("splitLotButton").disabled = true;
        return;
    }

    // Backend quantity supports 3 decimal places
    const totalMilli = Math.round(
        Number(splitParentLot.quantity) * 1000
    );

    // Divide quantity as evenly as possible
    const baseQuantity = Math.floor(totalMilli / splitCount);
    const remainder = totalMilli % splitCount;

    for (let i = 0; i < splitCount; i++) {

        const quantityMilli =
            baseQuantity + (i < remainder ? 1 : 0);

        const quantity = (quantityMilli / 1000).toFixed(3);

        const label = document.createElement("label");
        label.textContent = `Child Lot ${i + 1} Quantity`;

        const input = document.createElement("input");
        input.type = "number";
        input.className = "split-quantity-input";
        input.min = "0.001";
        input.step = "0.001";
        input.value = quantity;
        input.required = true;

        container.appendChild(label);
        container.appendChild(input);
    }

    document.getElementById("splitQuantitySummary").textContent =
        `Parent quantity: ${splitParentLot.quantity} ${splitParentLot.unit}. Adjust the child quantities as needed.`;
    // Validate whenever a quantity field changes
    container.querySelectorAll(".split-quantity-input").forEach(input => {
        input.addEventListener("input", validateSplitQuantities);
    });

    validateSplitQuantities();
}

function validateSplitQuantities() {

    if (!splitParentLot) {
        return;
    }

    const inputs = document.querySelectorAll(
        ".split-quantity-input"
    );

    const summary = document.getElementById(
        "splitQuantitySummary"
    );

    const splitButton = document.getElementById(
        "splitLotButton"
    );

    const parentMilli = Math.round(
        Number(splitParentLot.quantity) * 1000
    );

    let childTotalMilli = 0;
    let valid = true;

    inputs.forEach(input => {

        const value = input.value;

        if (
            value === "" ||
            !Number.isFinite(Number(value)) ||
            Number(value) <= 0 ||
            !/^\d+(\.\d{1,3})?$/.test(value)
        ) {
            valid = false;
            return;
        }

        childTotalMilli += Math.round(
            Number(value) * 1000
        );
    });

    const difference = childTotalMilli - parentMilli;

    if (!valid) {

        summary.textContent =
            "Enter a valid positive quantity (maximum 3 decimal places).";

    } else if (difference !== 0) {

        summary.textContent =
            `Total: ${(childTotalMilli / 1000).toFixed(3)} ${splitParentLot.unit}. ` +
            `Parent quantity: ${splitParentLot.quantity}. ` +
            "The quantities must match exactly.";

    } else {

        summary.textContent =
            `Valid! Total quantity: ${(childTotalMilli / 1000).toFixed(3)} ${splitParentLot.unit}.`;

    }

    splitButton.disabled = !valid || difference !== 0;
}

// Generate fields when split count changes
document.getElementById("splitCount").addEventListener(
    "input",
    generateSplitQuantityFields
);


function openLotDetails(lot) {

    selectedLot = lot;
    const holdLotButton = document.getElementById("holdLotButton");

    if (lot.status === "hold") {
        holdLotButton.textContent = "Release Hold";
        holdLotButton.disabled = false;

    } else if (lot.status === "consumed") {
        holdLotButton.textContent = "Cannot Hold";
        holdLotButton.disabled = true;

    } else {
        holdLotButton.textContent = "Put on Hold";
        holdLotButton.disabled = false;
    }

    const detailsContent = document.getElementById("lotDetailsContent");

    detailsContent.innerHTML = "";

    const fields = [
        ["Lot ID", lot.lot_id],
        ["Lot Number", lot.lot_number],
        ["Item ID", lot.item_id],
        ["Quantity", lot.quantity],
        ["Unit", lot.unit],
        ["Status", lot.status],
        ["Supplier ID", lot.supplier_id],
        ["Supplier Lot Number", lot.supplier_lot_no],
        ["Received At", lot.received_at]
    ];

    fields.forEach(([label, value]) => {

        const detailRow = document.createElement("div");
        detailRow.className = "detail-row";

        const detailLabel = document.createElement("span");
        detailLabel.className = "detail-label";
        detailLabel.textContent = label;

        const detailValue = document.createElement("span");
        detailValue.className = "detail-value";
        detailValue.textContent =
            value === null || value === undefined || value === ""
                ? "-"
                : String(value);

        detailRow.appendChild(detailLabel);
        detailRow.appendChild(detailValue);

        detailsContent.appendChild(detailRow);
    });

    openModal("lotDetailsModal");
}
// Hold or release the selected lot
document.getElementById("holdLotButton")
    .addEventListener("click", async function () {

        if (!selectedLot) {
            return;
        }

        const lotId = selectedLot.lot_id;
        const lotNumber = selectedLot.lot_number;
        const currentStatus = selectedLot.status;

        // A consumed lot cannot be held or released
        if (currentStatus === "consumed") {
            return;
        }

        let endpoint = "";
        let requestBody = {};
        let actionMessage = "";
        let successMessage = "";
        let newStatus = "";

        // If the lot is already on hold, release it
        if (currentStatus === "hold") {
            
            const approvalRef = prompt(
                "Enter the quality approval reference:"
            );

            if (!approvalRef || !approvalRef.trim()) {
                return;
            }

            endpoint = "release";
            requestBody = {
                quality_approval_ref: approvalRef.trim()
            };

            actionMessage = `Are you sure you want to release lot ${lotNumber}?`;
            successMessage = `Lot ${lotNumber} successfully released.`;
            newStatus = "released";

        } else {

            endpoint = "hold";
            requestBody = {};

            actionMessage = `Are you sure you want to put lot ${lotNumber} on hold?`;
            successMessage = `Lot ${lotNumber} successfully placed on hold.`;
            newStatus = "hold";
        }

        const confirmed = confirm(actionMessage);

        if (!confirmed) {
            return;
        }

        try {
            const response = await fetch(
                `${API_URL}/${lotId}/${endpoint}`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(requestBody)
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.message || result.error || "Lot status update failed."
                );
            }

            showMessage(
                pageMessage,
                successMessage,
                "green"
            );

            selectedLot.status = newStatus;

            closeModal("lotDetailsModal");

            selectedLot = null;

            await loadLots();

        } catch (error) {

            showMessage(
                pageMessage,
                error.message,
                "red"
            );
        }
    });
// Create a new lot
document.getElementById("lotForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const lotData = {
            item_id: document.getElementById("item_id").value.trim(),
            lot_number: document.getElementById("lot_number").value.trim(),
            quantity: document.getElementById("quantity").value,
            unit: document.getElementById("unit").value,
            supplier_id:
                document.getElementById("supplier_id").value.trim() || null,
            supplier_lot_no:
                document.getElementById("supplier_lot_no").value.trim() || null
        };

        try {

            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(lotData)
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.message || result.error || "Failed to create lot."
                );
            }
            console.log("Lot created:", result);

            showMessage(
                pageMessage,
                "Lot registered successfully!",
                "green"
            );

            this.reset();

            closeModal("newLotModal");

            currentSearch = null;
            searchInput.value = "";
            currentPage = 1;

            await loadLots();

        } catch (error) {

            showMessage(
                document.getElementById("responseMessage"),
                error.message,
                "red"
            );

            console.error("Create lot error:", error);
        }
    });


// Split an existing lot

document.getElementById("splitLotButton")
    .addEventListener("click", async function () {

        if (!splitParentLot) {
            showMessage(
                document.getElementById("splitResponseMessage"),
                "Please select a parent lot.",
                "red"
            );
            return;
        }

        // Read all dynamically generated child quantities
        const quantityInputs = document.querySelectorAll(
            ".split-quantity-input"
        );

        const parts = Array.from(quantityInputs).map(input => ({
            quantity: Number(input.value)
        }));

        // Validate before sending the request
        if (parts.length < 2 || parts.length > 10) {
            showMessage(
                document.getElementById("splitResponseMessage"),
                "Split must contain between 2 and 10 child lots.",
                "red"
            );
            return;
        }

        // Run quantity validation again
        validateSplitQuantities();

        if (this.disabled) {
            showMessage(
                document.getElementById("splitResponseMessage"),
                "Child quantities must equal the parent quantity.",
                "red"
            );
            return;
        }

        const confirmed = confirm(
            `Split lot ${splitParentLot.lot_number} into ${parts.length} child lots?`
        );

        if (!confirmed) {
            return;
        }

        try {

            const response = await fetch(
                `${API_URL}/${splitParentLot.lot_id}/split`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ parts })
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.message || result.error || "Failed to split lot."
                );
            }

            showMessage(
                document.getElementById("splitResponseMessage"),
                "Lot split successfully!",
                "green"
            );

            console.log("Lot split:", result);

            // Clear the selection
            selectedLotIds.clear();
            updateSelectionButtons();

            // Close popup and refresh lots
            closeModal("splitLotModal");
            splitParentLot = null;

            await loadLots();

        } catch (error) {

            showMessage(
                document.getElementById("splitResponseMessage"),
                error.message,
                "red"
            );

            console.error("Split lot error:", error);
        }
    });

// Load the first page when the page opens.
loadLots();

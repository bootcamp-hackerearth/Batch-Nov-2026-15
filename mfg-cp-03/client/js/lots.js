console.log("LOTS.JS LOADED");
const API_URL = "http://127.0.0.1:5000/api/v1/lots";

const PAGE_SIZE = 20;

let currentPage = 1;
let totalPages = 1;
let currentLots = [];
let currentSearch = null;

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
            <td colspan="10">Loading lots...</td>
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
    
        console.log("Clearing search. Previous search:");
    lotsTableBody.innerHTML = "";

    if (currentLots.length === 0) {

        lotsTableBody.innerHTML = `
            <tr>
                <td colspan="10">No lots found.</td>
            </tr>
        `;

        return;
    }

    currentLots.forEach(lot => {

        const row = document.createElement("tr");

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

            // Special styling for Status column (index 5)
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

        // Actions button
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


// Open Split Lot popup
document.getElementById("openSplitButton")
    .addEventListener("click", function () {
        openModal("splitLotModal");
    });


// Open Merge Lots popup
document.getElementById("openMergeButton")
    .addEventListener("click", function () {
        openModal("mergeLotModal");
    });


// Open lot details
let selectedLot = null;

function openLotDetails(lot) {

    selectedLot = lot;

    const detailsContent =
        document.getElementById("lotDetailsContent");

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

// Load the first page when the page opens.
loadLots();

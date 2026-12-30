
// =====================================
// 1. API CONFIGURATION
// =====================================

const SHIPMENT_API_URL = "http://127.0.0.1:5000/api/shipments";


// =====================================
// 2. GET HTML ELEMENTS
// =====================================

const serialShipmentForm = document.getElementById("serialShipmentForm");

const bulkShipmentForm = document.getElementById("bulkShipmentForm");

const shipmentTable = document.getElementById("shipmentTable");

const shipmentMessage = document.getElementById("shipmentMessage");

const shipmentCount = document.getElementById("shipmentCount");

const shipmentDetails = document.getElementById("shipmentDetails");

const shipmentDetailsContent = document.getElementById("shipmentDetailsContent");

const refreshShipments = document.getElementById("refreshShipments");

const closeDetails = document.getElementById("closeDetails");


// =====================================
// 3. SET DEFAULT SHIPMENT DATE
// =====================================

function getTodayDate() {

    const today = new Date();

    const year = today.getFullYear();

    const month = String(today.getMonth() + 1).padStart(2, "0");

    const day = String(today.getDate()).padStart(2, "0");

    return `${year}-${month}-${day}`;
}

document.getElementById("serialShipDate").value = getTodayDate();

document.getElementById("bulkShipDate").value = getTodayDate();


// =====================================
// 4. DISPLAY STATUS MESSAGE
// =====================================

function showMessage(message, type = "success") {

    shipmentMessage.textContent = message;

    shipmentMessage.className = `alert alert-${type}`;

    shipmentMessage.scrollIntoView({
        behavior: "smooth",
        block: "center"
    });

}

function hideMessage() {

    shipmentMessage.className = "alert d-none";

    shipmentMessage.textContent = "";

}


// =====================================
// 5. SAFE HTML OUTPUT
// =====================================

function escapeHTML(value) {

    return String(value ?? "").replace(/[&<>"']/g, function (character) {

        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];

    });

}


// =====================================
// 6. API RESPONSE HANDLER
// =====================================

async function readResponse(response) {

    const result = await response.json().catch(() => null);

    if (!response.ok) {

        throw new Error(
            result?.error ||
            result?.message ||
            `Request failed with status ${response.status}`
        );

    }

    if (result === null) {

        throw new Error("Invalid response received from server");

    }

    return result;

}


// =====================================
// 7. LOAD ALL SHIPMENTS
// =====================================

async function loadShipments() {

    shipmentTable.innerHTML = `
        <tr>
            <td colspan="6" class="text-center py-4">
                <div class="spinner-border spinner-border-sm text-primary"></div>
                Loading shipments...
            </td>
        </tr>
    `;

    try {

        const response = await fetch(SHIPMENT_API_URL);

        const shipments = await readResponse(response);

        displayShipments(shipments);

    } catch (error) {

        shipmentTable.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-danger py-4">
                    ${escapeHTML(error.message)}
                </td>
            </tr>
        `;

        shipmentCount.textContent = "0 Shipments";

    }

}


// =====================================
// 8. DISPLAY SHIPMENT TABLE
// =====================================

function displayShipments(shipments) {

    if (!Array.isArray(shipments)) {

        throw new Error("Invalid shipment data received");

    }

    shipmentCount.textContent =
        `${shipments.length} Shipments`;

    if (shipments.length === 0) {

        shipmentTable.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-muted py-4">
                    <i class="bi bi-box-seam fs-3 d-block mb-2"></i>
                    No shipments found.
                </td>
            </tr>
        `;

        return;

    }

    shipmentTable.innerHTML = shipments.map(shipment => {

        const lines = Array.isArray(shipment.lines)
            ? shipment.lines
            : [];

        const isSerial = lines.some(line => line.serial_no);

        const shipmentType = isSerial
            ? "Serial"
            : "Bulk Lot";

        const badgeClass = isSerial
            ? "serial-type"
            : "bulk-type";

        return `

            <tr>

                <td>
                    <span class="shipment-id">
                        ${escapeHTML(shipment.ship_id)}
                    </span>
                </td>

                <td>
                    ${escapeHTML(shipment.customer_id)}
                </td>

                <td>
                    ${escapeHTML(shipment.ship_date)}
                </td>

                <td>
                    <span class="shipment-type ${badgeClass}">
                        ${shipmentType}
                    </span>
                </td>

                <td>
                    ${lines.length}
                </td>

                <td>

                    <button
                        type="button"
                        class="btn btn-sm btn-outline-primary view-shipment"
                        data-id="${escapeHTML(shipment.ship_id)}">

                        <i class="bi bi-eye"></i>
                        View

                    </button>

                </td>

            </tr>

        `;

    }).join("");

}


// =====================================
// 9. CREATE SERIAL SHIPMENT
// =====================================

serialShipmentForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    hideMessage();

    const customerId = document.getElementById("serialCustomer").value.trim();

    const serialInput = document.getElementById("serialNumbers").value;

    const shipDate = document.getElementById("serialShipDate").value;

    const serialNumbers = serialInput
        .split(/[,\n]+/)
        .map(serial => serial.trim())
        .filter(Boolean);

    if (serialNumbers.length === 0) {

        showMessage("Enter at least one serial number.", "warning");

        return;

    }

    if (new Set(serialNumbers).size !== serialNumbers.length) {

        showMessage("Duplicate serial numbers are not allowed.", "warning");

        return;

    }

    const button = document.getElementById("serialSubmitBtn");

    button.disabled = true;

    button.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2"></span>
        Creating Shipment...
    `;

    try {

        const response = await fetch(`${SHIPMENT_API_URL}/serial`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                customer_id: customerId,

                serial_numbers: serialNumbers,

                ship_date: shipDate

            })

        });

        const result = await readResponse(response);

        serialShipmentForm.reset();

        document.getElementById("serialShipDate").value = getTodayDate();

        showMessage(
            result.message || "Serial shipment created successfully!",
            "success"
        );

        await loadShipments();

        shipmentDetails.hidden = true;

    } catch (error) {

        showMessage(error.message, "danger");

    } finally {

        button.disabled = false;

        button.innerHTML = `
            <i class="bi bi-truck me-1"></i>
            Create Serial Shipment
        `;

    }

});


// =====================================
// 10. CREATE BULK LOT SHIPMENT
// =====================================

bulkShipmentForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    hideMessage();

    const customerId = document.getElementById("bulkCustomer").value.trim();

    const lotId = document.getElementById("bulkLotId").value.trim();

    const quantity = document.getElementById("bulkQuantity").value;

    const shipDate = document.getElementById("bulkShipDate").value;

    if (!Number.isFinite(Number(quantity)) || Number(quantity) <= 0) {

        showMessage("Enter a valid shipment quantity.", "warning");

        return;

    }

    const button = document.getElementById("bulkSubmitBtn");

    button.disabled = true;

    button.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2"></span>
        Creating Shipment...
    `;

    try {

        const response = await fetch(`${SHIPMENT_API_URL}/bulk-lot`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                customer_id: customerId,

                lot_id: lotId,

                quantity: quantity,

                ship_date: shipDate

            })

        });

        const result = await readResponse(response);

        bulkShipmentForm.reset();

        document.getElementById("bulkShipDate").value = getTodayDate();

        showMessage(
            result.message || "Bulk lot shipment created successfully!",
            "success"
        );

        await loadShipments();

        shipmentDetails.hidden = true;

    } catch (error) {

        showMessage(error.message, "danger");

    } finally {

        button.disabled = false;

        button.innerHTML = `
            <i class="bi bi-truck me-1"></i>
            Create Bulk Shipment
        `;

    }

});


// =====================================
// 11. GET SHIPMENT DETAILS
// =====================================

async function viewShipment(shipId) {

    hideMessage();

    shipmentDetails.hidden = false;

    shipmentDetailsContent.innerHTML = `
        <div class="text-center py-4">
            <div class="spinner-border text-primary"></div>
            <p class="mt-2">Loading shipment details...</p>
        </div>
    `;

    shipmentDetails.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

    try {

        const response = await fetch(
            `${SHIPMENT_API_URL}/${encodeURIComponent(shipId)}`
        );

        const shipment = await readResponse(response);

        displayShipmentDetails(shipment);

    } catch (error) {

        shipmentDetailsContent.innerHTML = `
            <div class="alert alert-danger">
                ${escapeHTML(error.message)}
            </div>
        `;

    }

}


// =====================================
// 12. DISPLAY SHIPMENT DETAILS
// =====================================

function displayShipmentDetails(shipment) {

    const lines = Array.isArray(shipment.lines)
        ? shipment.lines
        : [];

    let lineRows = "";

    lines.forEach((line, index) => {

        lineRows += `

            <tr>

                <td>${index + 1}</td>

                <td>
                    ${escapeHTML(line.serial_no || "-")}
                </td>

                <td>
                    ${escapeHTML(line.lot_id || "-")}
                </td>

                <td>
                    ${escapeHTML(line.qty)}
                </td>

            </tr>

        `;

    });

    shipmentDetailsContent.innerHTML = `

        <div class="details-grid">

            <div class="detail-item">

                <small>Shipment ID</small>

                <strong>
                    ${escapeHTML(shipment.ship_id)}
                </strong>

            </div>

            <div class="detail-item">

                <small>Customer ID</small>

                <strong>
                    ${escapeHTML(shipment.customer_id)}
                </strong>

            </div>

            <div class="detail-item">

                <small>Shipment Date</small>

                <strong>
                    ${escapeHTML(shipment.ship_date)}
                </strong>

            </div>

        </div>


        <h6 class="fw-bold mb-3">Shipment Line Items</h6>

        <div class="table-responsive">

            <table class="table table-bordered align-middle">

                <thead class="table-light">

                    <tr>
                        <th>#</th>
                        <th>Serial Number</th>
                        <th>Lot ID</th>
                        <th>Quantity</th>
                    </tr>

                </thead>

                <tbody>

                    ${lineRows || `
                        <tr>
                            <td colspan="4" class="text-center">
                                No shipment lines found.
                            </td>
                        </tr>
                    `}

                </tbody>

            </table>

        </div>

    `;

}


// =====================================
// 13. VIEW BUTTON EVENT
// =====================================

shipmentTable.addEventListener("click", function (event) {

    const button = event.target.closest(".view-shipment");

    if (!button) {
        return;
    }

    const shipId = button.dataset.id;

    viewShipment(shipId);

});


// =====================================
// 14. REFRESH SHIPMENTS
// =====================================

refreshShipments.addEventListener("click", function () {

    hideMessage();

    loadShipments();

});


// =====================================
// 15. CLOSE SHIPMENT DETAILS
// =====================================

closeDetails.addEventListener("click", function () {

    shipmentDetails.hidden = true;

});


// =====================================
// 16. INITIALIZE PAGE
// =====================================

loadShipments();


// =============================================
// TRACEFLOW - SERIAL TRACKING
// =============================================

// =============================================
// 1. API CONFIGURATION
// =============================================

const SERIAL_API_URL = "http://127.0.0.1:5000/api/serials";


// =============================================
// 2. GET HTML ELEMENTS
// =============================================

const serialForm = document.getElementById("serialForm");
const statusMessage = document.getElementById("statusMessage");

const serialTableBody = document.getElementById("serialTableBody");
const serialCount = document.getElementById("serialCount");
const recordCount = document.getElementById("recordCount");

const submitButton = document.getElementById("submitButton");

const serialSearch = document.getElementById("serialSearch");
const searchButton = document.getElementById("searchButton");
const clearSearchButton = document.getElementById("clearSearchButton");
const refreshButton = document.getElementById("refreshButton");

const registerForm = document.getElementById("registerForm");

const serialDetails = document.getElementById("serialDetails");

const apiStatus = document.getElementById("apiStatus");
const apiStatusText = document.getElementById("apiStatusText");


// =============================================
// 3. COMMON API REQUEST HANDLER
// =============================================

async function apiRequest(url, options = {}) {

    const response = await fetch(url, {

        ...options,

        headers: {
            "Accept": "application/json",

            ...(options.body
                ? { "Content-Type": "application/json" }
                : {}),

            ...options.headers
        }

    });

    const responseText = await response.text();

    let result = {};

    if (responseText.trim()) {

        try {

            result = JSON.parse(responseText);

        } catch (error) {

            console.error("Invalid API response:", responseText);

            throw new Error("Invalid JSON response from Flask server.");

        }

    }

    if (!response.ok) {

        throw new Error(
            result.error ||
            result.message ||
            `Request failed with status ${response.status}`
        );

    }

    return result;

}


// =============================================
// 4. DISPLAY STATUS MESSAGE
// =============================================

function showMessage(message, type = "info") {

    if (!statusMessage) return;

    statusMessage.textContent = message;

    statusMessage.className = `alert alert-${type}`;

    statusMessage.hidden = false;

}


// =============================================
// 5. UPDATE API CONNECTION STATUS
// =============================================

function updateApiStatus(connected) {

    if (!apiStatus || !apiStatusText) return;

    if (connected) {

        apiStatus.textContent = "Connected";

        apiStatusText.textContent =
            "Flask API responding successfully";

    } else {

        apiStatus.textContent = "Offline";

        apiStatusText.textContent =
            "Unable to reach Flask API";

    }

}


// =============================================
// 6. CLEAR SERIAL TABLE
// =============================================

function clearSerialTable() {

    if (!serialTableBody) return;

    serialTableBody.innerHTML = "";

    const row = document.createElement("tr");

    const cell = document.createElement("td");

    cell.colSpan = 4;

    cell.className = "empty-message";

    cell.textContent = "No serial numbers found.";

    row.appendChild(cell);

    serialTableBody.appendChild(row);

    updateSerialCount(0);

}


// =============================================
// 7. UPDATE SERIAL COUNTS
// =============================================

function updateSerialCount(count) {

    if (serialCount) {

        serialCount.textContent = count;

    }

    if (recordCount) {

        recordCount.textContent = count;

    }

}


// =============================================
// 8. DISPLAY SERIAL RECORDS
// =============================================

function displaySerials(serials) {

    if (!serialTableBody) return;

    serialTableBody.innerHTML = "";

    updateSerialCount(serials.length);

    if (!serials.length) {

        clearSerialTable();

        return;

    }

    serials.forEach(serial => {

        const row = document.createElement("tr");

        // Serial Number
        const serialCell = document.createElement("td");

        serialCell.textContent = serial.serial_no || "-";

        // Production Order
        const poCell = document.createElement("td");

        poCell.textContent = serial.po_id ?? "-";

        // Product / Item
        const itemCell = document.createElement("td");

        itemCell.textContent = serial.item_id ?? "-";

        // Status
        const statusCell = document.createElement("td");

        const badge = document.createElement("span");

        badge.className = "serial-status";

        badge.textContent = serial.status || "Unknown";

        statusCell.appendChild(badge);

        // Append cells
        row.appendChild(serialCell);

        row.appendChild(poCell);

        row.appendChild(itemCell);

        row.appendChild(statusCell);

        // Click row to view details
        row.style.cursor = "pointer";

        row.setAttribute("title", "Click to view serial details");

        row.addEventListener("click", () => {

            getSerialByNumber(serial.serial_no);

        });

        serialTableBody.appendChild(row);

    });

}


// =============================================
// 9. GENERATE SERIALS - POST
// =============================================

if (serialForm) {

    serialForm.addEventListener("submit", async event => {

        event.preventDefault();

        if (!serialForm.checkValidity()) {

            serialForm.reportValidity();

            return;

        }

        // Get form values
        const poId = document.getElementById("po_id")
            .value.trim();

        const productCode = document.getElementById("product_code")
            .value.trim()
            .toUpperCase();

        const productionDate = document.getElementById("production_date")
            .value;

        const quantity = Number(
            document.getElementById("quantity").value
        );

        // Convert YYYY-MM-DD to YYYYMMDD
        const formattedDate = productionDate.replace(/-/g, "");

        // Prepare JSON
        const formData = {

            po_id: poId,

            product_code: productCode,

            production_date: formattedDate,

            quantity: quantity

        };

        // Loading state
        submitButton.disabled = true;

        submitButton.innerHTML = `
            <span class="spinner-border spinner-border-sm"
                  aria-hidden="true"></span>
            Generating...
        `;

        statusMessage.hidden = true;

        try {

            const result = await apiRequest(
                `${SERIAL_API_URL}/generate`,
                {
                    method: "POST",

                    body: JSON.stringify(formData)
                }
            );

            if (!Array.isArray(result.serials)) {

                throw new Error(
                    "Serial numbers were not returned by the server."
                );

            }

            // Display generated serials
            displaySerials(result.serials);

            // Success message
            showMessage(
                result.message || "Serials generated successfully!",
                "success"
            );

            // Reset only the form fields.
            // Do not clear the generated serial table.
            serialForm.reset();

        } catch (error) {

            console.error("Serial generation error:", error);

            showMessage(error.message, "danger");

        } finally {

            submitButton.disabled = false;

            submitButton.innerHTML = `
                <i class="bi bi-plus-circle"></i>
                Generate Serials
            `;

        }

    });

}


// =============================================
// 10. GET ALL SERIALS - GET
// =============================================

async function getAllSerials() {

    try {

        if (statusMessage) {

            statusMessage.hidden = true;

        }

        const serials = await apiRequest(SERIAL_API_URL);

        if (!Array.isArray(serials)) {

            throw new Error("Unexpected serial list response.");

        }

        displaySerials(serials);

        updateApiStatus(true);

    } catch (error) {

        console.error("Get all serials error:", error);

        updateApiStatus(false);

        showMessage(error.message, "danger");

    }

}


// =============================================
// 11. SEARCH SERIALS - GET
// =============================================

async function searchSerials() {

    if (!serialSearch) return;

    const searchTerm = serialSearch.value.trim();

    if (!searchTerm) {

        await getAllSerials();

        return;

    }

    try {

        const url =
            `${SERIAL_API_URL}/search?q=${encodeURIComponent(searchTerm)}`;

        const serials = await apiRequest(url);

        if (!Array.isArray(serials)) {

            throw new Error("Unexpected search response.");

        }

        displaySerials(serials);

        showMessage(
            `${serials.length} matching serial record(s) found.`,
            "info"
        );

    } catch (error) {

        console.error("Serial search error:", error);

        showMessage(error.message, "danger");

    }

}


// Search button
if (searchButton) {

    searchButton.addEventListener("click", searchSerials);

}


// Search using Enter key
if (serialSearch) {

    serialSearch.addEventListener("keydown", event => {

        if (event.key === "Enter") {

            event.preventDefault();

            searchSerials();

        }

    });

}


// =============================================
// 12. GET SERIAL BY NUMBER - GET
// =============================================

async function getSerialByNumber(serialNo) {

    try {

        const url =
            `${SERIAL_API_URL}/${encodeURIComponent(serialNo)}`;

        const serial = await apiRequest(url);

        if (!serial || !serial.serial_no) {

            throw new Error("Serial details were not found.");

        }

        if (serialDetails) {

            serialDetails.textContent =
                `Serial Number: ${serial.serial_no} | ` +
                `Production Order: ${serial.po_id} | ` +
                `Item: ${serial.item_id} | ` +
                `Produced At: ${serial.produced_at} | ` +
                `Status: ${serial.status} | ` +
                `Shipped: ${serial.shipped}`;

            serialDetails.hidden = false;

        }

    } catch (error) {

        console.error("Get serial details error:", error);

        showMessage(error.message, "danger");

    }

}


// =============================================
// 13. MANUAL SERIAL REGISTRATION - POST
// =============================================

if (registerForm) {

    registerForm.addEventListener("submit", async event => {

        event.preventDefault();

        if (!registerForm.checkValidity()) {

            registerForm.reportValidity();

            return;

        }

        const serialNo = document.getElementById("registerSerialNo")
            .value.trim();

        const poId = document.getElementById("registerPoId")
            .value.trim();

        const registerButton =
            registerForm.querySelector('button[type="submit"]');

        try {

            registerButton.disabled = true;

            registerButton.textContent = "Registering...";

            const result = await apiRequest(
                `${SERIAL_API_URL}/register`,
                {
                    method: "POST",

                    body: JSON.stringify({

                        serial_no: serialNo,

                        po_id: poId

                    })
                }
            );

            showMessage(
                result.message || "Serial registered successfully!",
                "success"
            );

            registerForm.reset();

            // Reload all serial records
            await getAllSerials();

        } catch (error) {

            console.error("Serial registration error:", error);

            showMessage(error.message, "danger");

        } finally {

            registerButton.disabled = false;

            registerButton.innerHTML = `
                <i class="bi bi-check2-circle"></i>
                Register Serial
            `;

        }

    });

}


// =============================================
// 14. REFRESH SERIAL RECORDS
// =============================================

if (refreshButton) {

    refreshButton.addEventListener("click", async () => {

        if (serialSearch) {

            serialSearch.value = "";

        }

        if (serialDetails) {

            serialDetails.hidden = true;

        }

        await getAllSerials();

    });

}


// =============================================
// 15. CLEAR SEARCH
// =============================================

if (clearSearchButton) {

    clearSearchButton.addEventListener("click", async () => {

        if (serialSearch) {

            serialSearch.value = "";

        }

        if (serialDetails) {

            serialDetails.hidden = true;

        }

        await getAllSerials();

    });

}


// =============================================
// 16. RESET GENERATION FORM
// =============================================

// Important:
// Resetting the form must NOT clear the serial table.

if (serialForm) {

    serialForm.addEventListener("reset", () => {

        if (statusMessage) {

            statusMessage.hidden = true;

        }

    });

}


// =============================================
// 17. LOAD SERIALS WHEN PAGE OPENS
// =============================================

document.addEventListener("DOMContentLoaded", () => {

    getAllSerials();

});

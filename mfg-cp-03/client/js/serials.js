
const API_URL = "http://127.0.0.1:5000/api/v1";

let allSerials = [];

// Fetch all serial records
async function loadSerials() {

    const tableBody = document.getElementById("serialTableBody");

    try {

        const response = await fetch(`${API_URL}/serials/`);

        if (!response.ok) {
            throw new Error("Unable to fetch serial records.");
        }

        allSerials = await response.json();

        displaySerials(allSerials);

    } catch (error) {

        console.error("Error loading serials:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-danger">
                    Failed to load serial records.
                </td>
            </tr>
        `;
    }
}


// Display serial records in table
function displaySerials(serials) {

    const tableBody = document.getElementById("serialTableBody");
    const serialCount = document.getElementById("serialCount");

    tableBody.innerHTML = "";

    if (serials.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center text-muted">
                    No serial records found.
                </td>
            </tr>
        `;

        serialCount.textContent = "Total records: 0";
        return;
    }

    serials.forEach(serial => {

        const row = document.createElement("tr");

        const serialCell = document.createElement("td");
        serialCell.textContent = serial.serial_no;

        const itemCell = document.createElement("td");
        itemCell.textContent = serial.item_id;

        const poCell = document.createElement("td");
        poCell.textContent = serial.po_id;

        const dateCell = document.createElement("td");
        dateCell.textContent = new Date(serial.produced_at).toLocaleString();

        const statusCell = document.createElement("td");
        statusCell.textContent = serial.status;

        const actionCell = document.createElement("td");
        actionCell.className = "text-center";

        const dropdown = document.createElement("div");
        dropdown.className = "dropdown";

        dropdown.innerHTML = `
            <button class="btn btn-sm btn-light"
                type="button"
                data-bs-toggle="dropdown"
                aria-expanded="false">
                &#8942;
            </button>

            <ul class="dropdown-menu dropdown-menu-end">
                <li>
                    <button class="dropdown-item view-details-btn" type="button">
                        View Details
                    </button>
                </li>
            </ul>
        `;

        dropdown.querySelector(".view-details-btn")
            .addEventListener("click", () => showSerialDetails(serial));

        actionCell.appendChild(dropdown);

        row.appendChild(serialCell);
        row.appendChild(itemCell);
        row.appendChild(poCell);
        row.appendChild(dateCell);
        row.appendChild(statusCell);
        row.appendChild(actionCell);

        tableBody.appendChild(row);
    });

    serialCount.textContent = `Total records: ${serials.length}`;
}


// Search serial records
document.getElementById("searchSerial")
    .addEventListener("input", function () {

        const searchValue = this.value.trim().toLowerCase();

        const filteredSerials = allSerials.filter(serial => {

            return (
                serial.serial_no.toLowerCase().includes(searchValue) ||
                serial.item_id.toLowerCase().includes(searchValue) ||
                serial.po_id.toLowerCase().includes(searchValue)
            );

        });

        displaySerials(filteredSerials);
    });


// Load records when page opens
loadSerials();

// Show serial details in modal
function showSerialDetails(serial) {

    document.getElementById("detailSerialNo").textContent =
        serial.serial_no;

    document.getElementById("detailItemId").textContent =
        serial.item_id;

    document.getElementById("detailPoId").textContent =
        serial.po_id;

    document.getElementById("detailProducedAt").textContent =
        new Date(serial.produced_at).toLocaleString();

    document.getElementById("detailStatus").textContent =
        serial.status;

    const detailsModal = new bootstrap.Modal(
        document.getElementById("serialDetailsModal")
    );

    detailsModal.show();
}

// Load production orders into dropdown
async function loadProductionOrders() {

    const productionOrderSelect =
        document.getElementById("productionOrder");

    try {

        const response = await fetch(
            `${API_URL}/production-orders/`
        );

        if (!response.ok) {
            throw new Error("Unable to load production orders.");
        }

        const productionOrders = await response.json();

        productionOrderSelect.innerHTML =
            '<option value="">Select Production Order</option>';

        productionOrders.forEach(order => {

            const option = document.createElement("option");

            option.value = order.po_id;
            option.textContent = order.po_id;

            // Store item ID for automatic filling
            option.dataset.itemId = order.item_id;

            productionOrderSelect.appendChild(option);
        });

    } catch (error) {

        console.error("Error loading production orders:", error);

        productionOrderSelect.innerHTML =
            '<option value="">Failed to load production orders</option>';
    }
}


// Load production orders when Register Serial is clicked
document.querySelector('[data-bs-target="#registerSerialModal"]')
    .addEventListener("click", loadProductionOrders);


    // Automatically fill Item ID when Production Order is selected
document.getElementById("productionOrder")
    .addEventListener("change", function () {

        const selectedOption = this.options[this.selectedIndex];

        document.getElementById("serialItemId").value =
            selectedOption.dataset.itemId || "";
    });



// Register a new serial
document.getElementById("registerSerialForm")
    .addEventListener("submit", async function (event) {

        event.preventDefault();

        const serialNo = document.getElementById("serialNo").value.trim();
        const poId = document.getElementById("productionOrder").value;
        const itemId = document.getElementById("serialItemId").value;

        const messageDiv = document.getElementById("registerMessage");

        messageDiv.innerHTML = "";

        try {

            const response = await fetch(`${API_URL}/serials/`, {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    serial_no: serialNo,
                    item_id: itemId,
                    po_id: poId
                })
            });

            const data = await response.json().catch(() => ({}));

            if (!response.ok) {
                throw new Error(
                    data.message || data.error || "Serial registration failed."
                );
            }

            messageDiv.innerHTML = `
                <div class="alert alert-success">
                    Serial registered successfully!
                </div>
            `;

            // Refresh the serial table
            await loadSerials();

            // Reset the form
            this.reset();

            // Clear Item ID
            document.getElementById("serialItemId").value = "";

            // Close modal after a short delay
            setTimeout(() => {

                const modalElement =
                    document.getElementById("registerSerialModal");

                bootstrap.Modal.getInstance(modalElement)?.hide();

                messageDiv.innerHTML = "";

            }, 1000);

        } catch (error) {

            messageDiv.innerHTML = `
                <div class="alert alert-danger">
                    ${error.message}
                </div>
            `;
        }
    });


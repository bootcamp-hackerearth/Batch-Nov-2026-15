
// ==========================================
// TRACEFLOW - CREATE LOT
// Frontend API Integration
// ==========================================


// HTML Elements
const lotForm = document.getElementById("lotForm");

const submitBtn = document.getElementById("submitBtn");

const responseMessage = document.getElementById("responseMessage");


// Flask Backend API URL
const API_URL = "http://127.0.0.1:5000/api/lots";


// ==========================================
// DISPLAY RESPONSE MESSAGE
// ==========================================

function showMessage(message, type) {

    responseMessage.className = `alert alert-${type}`;

    responseMessage.textContent = message;

}


// ==========================================
// CREATE LOT
// ==========================================

lotForm.addEventListener("submit", async function (event) {

    // Prevent page reload
    event.preventDefault();


    // Check HTML form validation
    if (!lotForm.reportValidity()) {
        return;
    }


    // Collect form data
    const lotData = {

        item_id: document.getElementById("itemId").value.trim(),

        lot_number: document.getElementById("lotNumber").value.trim(),

        quantity: Number(document.getElementById("quantity").value),

        unit: document.getElementById("unit").value,

        supplier_id: document.getElementById("supplierId").value.trim(),

        supplier_lot_no: document.getElementById("supplierLotNo").value.trim() || null,

        notes: document.getElementById("notes").value.trim() || null

    };


    // Additional frontend validation
    if (
        !lotData.item_id ||
        !lotData.lot_number ||
        !lotData.supplier_id ||
        !lotData.unit ||
        !Number.isFinite(lotData.quantity) ||
        lotData.quantity <= 0
    ) {

        showMessage("Please enter valid lot information.", "danger");

        return;

    }


    // Disable button while submitting
    submitBtn.disabled = true;

    submitBtn.innerHTML = `
        <span class="spinner-border spinner-border-sm me-2"></span>
        Creating Lot...
    `;


    // Hide previous messages
    responseMessage.className = "alert d-none";

    responseMessage.textContent = "";


    try {

        // Send POST request to Flask backend
        const response = await fetch(API_URL, {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify(lotData)

        });


        // Read backend response
        const result = await response.json().catch(() => ({}));


        // Check response status
        if (response.ok) {

            const createdLot = result.lot;

            const lotId = createdLot.lot_id;

            showMessage(
                lotId
                    ? `Lot created successfully! Lot ID: ${lotId}`
                    : result.message || "Lot created successfully!",
                "success"
            );

            // Reset form after successful creation
            lotForm.reset();


        } else {

            // Display backend validation error
            showMessage(
                result.message ||
                result.error ||
                "Unable to create lot. Please check your input.",
                "danger"
            );

        }


    } catch (error) {

        // Network or connection error
        console.error("Lot Creation Error:", error);

        showMessage(
            "Unable to connect to the Flask backend. Please check whether the server is running.",
            "danger"
        );


    } finally {

        // Enable button again
        submitBtn.disabled = false;

        submitBtn.innerHTML = `
            <i class="bi bi-plus-circle me-2"></i>
            Create Lot
        `;

    }

});

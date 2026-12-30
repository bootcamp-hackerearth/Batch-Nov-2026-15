
const API_URL = "http://127.0.0.1:5000/api/v1";


// Load production orders when the page opens
async function loadProductionOrders() {

    const poDropdown = document.getElementById("poId");

    try {

        const response = await fetch(
            `${API_URL}/production-orders/`
        );

        if (!response.ok) {
            throw new Error("Unable to load production orders.");
        }

        const productionOrders = await response.json();

        productionOrders.forEach(po => {

            const option = document.createElement("option");

            option.value = po.po_id;
            option.textContent = po.po_id;

            // Store the Item ID for the selected order
            option.dataset.itemId = po.item_id;

            poDropdown.appendChild(option);

        });

    } catch (error) {

        console.error(error);

        alert("Could not load production orders. Check the backend server.");
    }
}


// Automatically fill Item ID when an order is selected
document.getElementById("poId")
    .addEventListener("change", function () {

        const selectedOption = this.options[this.selectedIndex];

        const itemId = selectedOption.dataset.itemId || "";

        document.getElementById("itemId").value = itemId;

    });


// Load orders when the page starts
loadProductionOrders();


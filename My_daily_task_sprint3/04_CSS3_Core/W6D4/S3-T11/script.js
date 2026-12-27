
// Get HTML elements
const registrationForm = document.getElementById("registrationForm");
const successMessage = document.getElementById("successMessage");

// Show success message after valid submission
registrationForm.addEventListener("submit", function(event) {

    event.preventDefault();

    successMessage.hidden = false;

    registrationForm.reset();

});

// Hide success message when reset button is clicked
registrationForm.addEventListener("reset", function() {

    successMessage.hidden = true;

});

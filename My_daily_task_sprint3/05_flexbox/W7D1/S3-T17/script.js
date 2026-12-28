// =====================================
// 1. GET HTML ELEMENTS
// =====================================

const registrationForm = document.getElementById("registrationForm");

const successMessage = document.getElementById("successMessage");

const themeToggle = document.getElementById("themeToggle");


// =====================================
// 2. STUDENT REGISTRATION
// =====================================

// Show success message after valid submission

registrationForm.addEventListener("submit", function(event) {

    event.preventDefault();

    if (registrationForm.checkValidity()) {

        registrationForm.reset();

        successMessage.hidden = false;

    }

});


// =====================================
// 3. RESET FORM
// =====================================

// Hide success message when reset button is clicked

registrationForm.addEventListener("reset", function() {

    successMessage.hidden = true;

});


// =====================================
// 4. LIGHT AND DARK THEME
// =====================================

themeToggle.addEventListener("click", function() {

    document.body.classList.toggle("dark-theme");

    const isDark = document.body.classList.contains("dark-theme");

    if (isDark) {

        themeToggle.textContent = "☀️ Light Mode";

        themeToggle.setAttribute("aria-label", "Switch to light theme");

    } else {

        themeToggle.textContent = "🌙 Dark Mode";

        themeToggle.setAttribute("aria-label", "Switch to dark theme");

    }

    themeToggle.setAttribute("aria-pressed", String(isDark));

});
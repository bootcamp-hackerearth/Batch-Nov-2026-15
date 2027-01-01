
// Activate all tooltips
const tooltipElements = document.querySelectorAll(
    '[data-bs-toggle="tooltip"]'
);

tooltipElements.forEach(function (element) {
    new bootstrap.Tooltip(element);
});

// Activate all popovers
const popoverElements = document.querySelectorAll(
    '[data-bs-toggle="popover"]'
);

popoverElements.forEach(function (element) {
    new bootstrap.Popover(element);
});

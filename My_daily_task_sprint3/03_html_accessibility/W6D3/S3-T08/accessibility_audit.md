# Accessibility Audit Report

## Project
Student Registration and Results Page

## Objective
To test and improve website accessibility through keyboard navigation, colour contrast checking, and Google Lighthouse auditing.

---

## 1. Keyboard Navigation

### Test Cases
- [x] Navigate through all form fields using Tab.
- [x] Navigate backwards using Shift + Tab.
- [x] Check visible focus indicators.
- [x] Activate Register and Reset using the keyboard.
- [x] Check select dropdown keyboard navigation.

### Problems Identified
- Keyboard focus was not clearly visible initially.

### Fixes Applied
- Added visible keyboard focus indicators using CSS outline.
- Verified forward and backward keyboard navigation.
- Checked keyboard accessibility of form fields and buttons.

![alt text](screenshots/image.png)

**Result:** Keyboard navigation improved successfully.

---

## 2. Colour Contrast

### Test Results

![alt text](screenshots/image-3.png)

| Foreground | Background | Contrast Ratio | Result |
|---|---|---|---|
| #222222 | #FFFFFF | 15.9:1 | PASS (AAA) |
| #FFFFFF | #16324F | 13.09:1 | PASS (AAA) |

### WCAG Contrast Requirements
- Normal text: Minimum 4.5:1 (AA).
- Large text: Minimum 3:1 (AA).
- Normal text: Minimum 7:1 (AAA).

### Problems Identified
- No contrast issues found in the tested colour combinations.

### Fixes Applied
- No changes required for the tested combinations.
- Verified that the tested colours meet WCAG AAA requirements.

**Result:** Both tested colour combinations passed WCAG AAA.

---

## 3. Lighthouse Accessibility Audit
![alt text](screenshots/image-1.png)
### Audit Details
- Tool: Google Chrome Lighthouse
- Mode: Navigation
- Device: Desktop
- Category: Accessibility

### Before Fixes
- Accessibility Score: Not recorded.
- Initial audit score was not saved.

### After Fixes

![alt text](screenshots/image-2.png)

- Accessibility Score: 100/100.
- Result: Passed.
- Automated accessibility issues reported: None.

### Manual Accessibility Checks
Lighthouse also provided 10 additional manual checks to verify accessibility aspects that cannot be completely tested automatically.

These include:
- Keyboard focusability.
- Visible focus indicators.
- Logical reading order.
- Focus management.
- Form labels.
- Heading structure.
- Interactive element accessibility.

**Result:** Lighthouse achieved a perfect accessibility score of 100/100.

---

## 4. Summary

The Student Registration and Results page was tested for keyboard accessibility, colour contrast, and accessibility using Google Lighthouse.

The following improvements were made:
- Added visible keyboard focus indicators.
- Improved semantic HTML structure.
- Added appropriate form labels.
- Improved table accessibility using proper heading scopes.
- Verified colour contrast ratios.
- Performed a Lighthouse accessibility audit.

## 5. Conclusion

The accessibility audit helped identify and improve accessibility aspects of the student registration and results page.

The final Lighthouse accessibility score was 100/100, and both tested colour combinations passed WCAG AAA requirements.

This activity improved my understanding of accessible HTML, keyboard navigation, colour contrast, and accessibility testing.
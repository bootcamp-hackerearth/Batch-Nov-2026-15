# Accessibility & HTML Review

## 1. What is Accessibility?

Accessibility means designing a website so that everyone can use it, including people with disabilities.


**Why is it used?**
- Makes websites easier for everyone to use.
- Supports people who use screen readers or keyboards.
- Improves readability and navigation.

## 2. Important Concepts

### 1. Alt Text
- Alternative text describes an image.
- It helps screen readers explain images to visually impaired users.
- HTML attribute: `alt`.

Example:
```html
<img src="logo.png" alt="Production Traceability Logo">
```

### 2. ARIA
- ARIA stands for Accessible Rich Internet Applications.
- It provides additional information about HTML elements to assistive technologies.
- Common attributes: `aria-label`, `aria-hidden`, `aria-describedby`.

Example:
```html
<button aria-label="Close menu">X</button>
```

### 3. Keyboard Navigation
- Allows users to operate a website without a mouse.
- Common keys: Tab, Shift + Tab, Enter, Space and Arrow keys.
- Interactive elements should be reachable using a keyboard.

### 4. Colour Contrast
- Colour contrast means the difference between text colour and background colour.
- Good contrast makes text easier to read.
- Avoid using similar colours for text and backgrounds.

Example: Dark text on a light background.

### 5. Lighthouse Audit
- Lighthouse is a tool available in Chrome DevTools.
- It checks website quality, including accessibility.
- It provides an accessibility score and suggestions for improvements.

## 3. Where Will We Use These in MFG-CP-03?

| File | Accessibility application |
|---|---|
| `client/index.html` | Review page structure and navigation |
| `client/lots.html` | Check form labels and accessibility |
| `client/css/style.css` | Improve colours and contrast |
| `client/js/lots.js` | Display clear form feedback and errors |

## 4. Important HTML Elements and Attributes

| Element / Attribute | Purpose |
|---|---|
| `<header>` | Defines the page header |
| `<nav>` | Defines navigation links |
| `<main>` | Defines main page content |
| `<footer>` | Defines the footer |
| `alt` | Describes images |
| `aria-label` | Provides an accessible name |
| `required` | Makes a form field mandatory |
| `<label>` | Describes an input field |

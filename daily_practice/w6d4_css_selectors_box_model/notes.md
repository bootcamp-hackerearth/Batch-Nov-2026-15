# W6D4 Notes — CSS3 Core: Selectors & the Box Model

- **Date:** 24-12-2026
- **Task ID:** S3-T10 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
- **CSS Selectors** pick *which* HTML elements get styled (by tag, `.class`, `#id`, or attribute).
- **The Box Model** treats every element as four nested layers: **Content → Padding → Border → Margin**.

## 2. Why It Is Used
- Keeps styling in an external `.css` file so multiple pages stay consistent without copy-pasting styles.
- Setting `box-sizing: border-box` globally prevents padding and borders from accidentally making cards or inputs wider than expected.

## 3. Key Terms & Properties
- Element selector (`h1`), class selector (`.card`), ID selector (`#regCard`), attribute selector (`input[type="text"]`).
- `padding` — inner breathing room between text and border.
- `border` — visible outline around the padding box.
- `margin` — outer gap separating one box from neighbors.
- `box-sizing: border-box` — includes padding and border inside `width` and `height`.
- `rem` — font/spacing unit relative to the root `<html>` font size (usually `16px`, so `1.5rem = 24px`).
- `display: none` vs `display: block` — completely hides or shows an element (such as a success banner).

## 4. Five Quick Summary Points (Viva Prep)
1. Always start stylesheets with `*, *::before, *::after { box-sizing: border-box; }` for predictable sizing.
2. Prefer reusable class selectors (`.card`) over ID selectors for styling so specificity stays easy to manage.
3. Understand specificity order: inline styles > ID > class/attribute/pseudo-class > element.
4. Use `rem` units for typography and spacing so layouts scale nicely when users adjust browser text size.
5. Toggle visibility cleanly using a CSS state class (`.success-message.is-visible { display: block; }`) instead of inline `style` edits.

## 5. How It Applies to MFG-CP-03
In `frontend/css/styles.css`:
- Global `box-sizing: border-box` is set right at the top.
- `.app-card` uses padding (via Bootstrap utilities), a `1px` border, rounded corners, and a subtle shadow.
- `#statusAlert` toggles visibility cleanly using Bootstrap's `d-none` (`display: none`).

## 6. Doubts Cleared
- **Question:** What is the difference between `margin` and `padding`?
  - **Answer:** `padding` pushes content inward *inside* the border (background color covers it). `margin` creates empty space *outside* the border.

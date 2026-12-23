# W6D3 Notes — Accessibility & HTML Review

- **Date:** 23-12-2026
- **Task ID:** S3-T07 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
Web accessibility (a11y) makes sure everyone—including keyboard-only users, screen-reader users, and people with low vision—can understand and operate every form, table, and button without getting stuck.

## 2. Why It Is Used
- Factory floor operators and QA reviewers often navigate forms rapidly with `Tab` / `Enter` or view screens under bright lighting where weak contrast becomes unreadable.
- Clean labels, landmarks, and status announcements prevent accidental mistakes during split/hold actions.

## 3. Key Terms & Features
- **Keyboard navigation** — using `Tab`, `Shift+Tab`, `Enter`, `Space`, and `Escape` without touching a mouse.
- **Skip link** — hidden link at the top that becomes visible on focus so keyboard users jump straight to `<main>`.
- **`:focus-visible`** — clear visible outline showing which button or field currently has keyboard focus.
- **WCAG 2.1 contrast ratio** — minimum `4.5:1` for normal text (AA) and `7:1` for enhanced contrast (AAA).
- **`aria-label`** — gives icon-only or repeated row buttons a unique spoken name (for example, `Split lot iron-1` instead of just `Split`).
- **`role="status"` & `aria-live="polite"`** — tells screen readers to announce success/error banners automatically when updated by JavaScript.

## 4. Five Quick Summary Points (Viva Prep)
1. Always test every page using only `Tab`, `Shift+Tab`, `Enter`, and `Escape`—focus must stay visible and logical.
2. Check text-to-background contrast against WCAG 2.1 AA (`>= 4.5:1` for normal text).
3. Use unique `aria-label` values on repeated row action buttons (like `Split` and `Hold` in a table).
4. Move keyboard focus inside a modal when it opens, and trap/close cleanly with `Escape`.
5. Announce async `fetch()` results inside a live region (`aria-live="polite"`) so users hear whether an action succeeded or failed.

## 5. How It Applies to MFG-CP-03
In `frontend/lots.html` and `frontend/js/lots.js`:
- `#statusAlert` and `#splitSumPreview` use `aria-live="polite"`.
- Row buttons use specific names (`Split lot iron-1`, `Place lot copper-1 on hold`).
- Opening **Split** or **Hold** modals moves focus straight into the first input field; `Escape` closes the modal.
- Every lot badge color pair clears WCAG AA (`6.37:1` or higher).

## 6. Doubts Cleared
- **Question:** When is `aria-label` needed?
  - **Answer:** Use native visible `<label>` first. Add `aria-label` when visual text is identical across many rows (like ten **Split** buttons) or missing (like an icon-only close button).

# W6D1 Notes — HTML5 Document Structure & Semantic Elements

- **Date:** 21-12-2026
- **Task ID:** S3-T01 (Foundation / Learning)
- **Project:** MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. What It Is (Simple Explanation)
HTML5 gives a web page its skeleton. Instead of putting everything inside generic `<div>` tags, **semantic elements** describe *what* each part of the page means (for example, navigation menu, main content, or footer).

## 2. Why It Is Used
- Makes the layout easier to read and maintain for teammates.
- Helps screen readers and keyboard users jump directly to the main content or navigation.
- Helps search engines and validation tools (like the W3C Validator) check the page structure properly.

## 3. Key Terms & Tags
- `<!DOCTYPE html>` — tells the browser to use modern HTML5 mode.
- `<meta charset="UTF-8" />` — supports standard characters and symbols cleanly.
- `<meta name="viewport" content="width=device-width, initial-scale=1.0" />` — keeps the page scaled properly on phones and tablets.
- `<header>` — top area (brand title, intro, or main navigation).
- `<nav>` — groups major navigation links.
- `<main>` — unique primary content of that page (typically one per page).
- `<section>` — groups related content under a heading.
- `<article>` — a self-contained item or card that still makes sense on its own.
- `<footer>` — bottom area (project info, copyright, or links).
- `alt` on `<img>` — short text description shown if an image fails to load and read aloud by screen readers.

## 4. Five Quick Summary Points (Viva Prep)
1. Start every HTML5 document with `<!DOCTYPE html>`, `lang="en"`, UTF-8 charset, and a responsive viewport meta tag.
2. Put navigation links inside `<nav>` and the page's core content inside a single `<main>` landmark.
3. Use headings in order (`<h1>` once for the page title, then `<h2>`, `<h3>`) instead of jumping levels just for font size.
4. Use `<section>` for grouped topics and `<article>` for standalone cards or announcements.
5. Add meaningful `alt` text to informative images and run pages through the W3C HTML Validator to catch structural mistakes early.

## 5. How It Applies to MFG-CP-03
In `frontend/index.html` and `frontend/lots.html`:
- `<header>` and `<nav>` hold the **MFG-CP-03 Traceability** bar and links (`Overview`, `Lots`, `Serials`, `Shipments`, `Trace`, `Recall Scope`).
- `<main>` holds the primary task area (for example, receiving `iron-1` and inspecting the live lots table).
- `<article>` wraps each stakeholder card (**Quality Team**, **Customer Service**, **Regulatory Affairs**).
- `<footer>` pins the project and Pod 15 label at the bottom of the screen.

## 6. Doubts Cleared
- **Question:** Can a page have multiple `<h1>` tags?
  - **Answer:** Keeping one clear `<h1>` per page makes the outline simpler for both accessibility tools and validators.
- **Question:** When should I use `<div>` vs `<section>`?
  - **Answer:** Use `<section>` when the group represents a real topic (usually with a heading); use `<div>` only as a layout wrapper (like Bootstrap's `.row` or `.col-*`).

DAY 26 — HTML5 FORMS, ACCESSIBILITY & DAYS 1–3 LAB

CONTENTS
- index.html: home page
- trainees.html: accessible gradebook/list with View and Edit links
- trainee-detail.html: semantic single-record detail view
- trainee-create.html: create form (Assignment 1 + stretch)
- trainee-edit.html: pre-filled edit form (Assignment 2 + stretch)
- batches.html: optional stretch batch list
- style.css: shared styling and visible keyboard focus

HOW TO RUN
1. Extract the ZIP.
2. Open the extracted folder in VS Code.
3. Open index.html with Live Server (right-click > Open with Live Server).
   Alternatively, double-click index.html to open it in a browser.
4. Use the navigation links to visit all pages.

IMPORTANT
- This is the HTML front-end milestone only. The form actions point to example API routes; there is no backend connected yet, so do not expect records to be saved.
- Browser-side validation is demonstrated. The real API must repeat validation on the server.
- Every page starts with a skip link, uses semantic landmarks, has visible keyboard focus, and marks the active navigation link with aria-current.
- Contrast choice: #172B4D text on #FFFFFF white. Approximate contrast ratio is 14:1, above WCAG AA's 4.5:1 requirement for normal text.
- Test keyboard access: click the browser page, press Tab repeatedly without using the mouse, and confirm the skip link is first and focus remains visible.

GIT — DAY 28 BRANCH
If your repository already contains the earlier Day 26/27 work, copy these files into that project rather than creating a separate unrelated repository.

  git switch day28
  git add .
  git commit -m "feat(html): complete trainee portal forms and accessibility lab"

REFLECTIONS
Reflection comments are included in the relevant HTML files. Review and adjust them after testing the pages yourself so they accurately describe your observations.

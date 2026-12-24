# Accessibility & HTML Review — Personal Notes

## 1. What is Web Accessibility?

Web accessibility means designing websites so that everyone, including people with disabilities, can access and use them.

**Main goal:** Make websites usable for everyone.

### Why is accessibility important?

- Helps people using screen readers.
- Supports users with visual or hearing disabilities.
- Makes websites easier to navigate.
- Improves the overall user experience.

---

## 2. Semantic HTML

Semantic HTML uses meaningful tags to describe webpage content.

| Element | Purpose |
|---|---|
| `<header>` | Introductory content |
| `<nav>` | Navigation links |
| `<main>` | Main content |
| `<section>` | Groups related content |
| `<article>` | Independent content |
| `<aside>` | Additional information |
| `<footer>` | Footer information |

**Remember:** Prefer semantic elements over using `<div>` everywhere.

---

## 3. Images and Alternative Text

The `alt` attribute describes an image.

Example:

```html
<img src="college.jpg" alt="College campus building">
```

Important points:

- Write meaningful alt text for informative images.
- Use `alt=""` for purely decorative images.
- Avoid descriptions such as "image123".
- Do not repeat unnecessary information.

---

## 4. Headings and Page Structure

HTML provides six heading levels:

```html
<h1>Main Heading</h1>
<h2>Section Heading</h2>
<h3>Subsection Heading</h3>
```

Best practices:

- Use a meaningful `<h1>` for the main page heading.
- Organize content logically using headings.
- Do not choose headings just to change text size.
- Avoid skipping heading levels unnecessarily.

---

## 5. Accessible Forms

Forms should be easy to understand and operate.

Example:

```html
<label for="email">Email:</label>
<input type="email" id="email" name="email" required>
```

Best practices:

- Associate every form control with a `<label>`.
- Use appropriate input types.
- Include helpful error messages.
- Use `required` for mandatory fields.
- Group related controls using `<fieldset>` and `<legend>`.

---

## 6. Keyboard Accessibility

Some users navigate websites without a mouse.

Important keys:

| Key | Purpose |
|---|---|
| Tab | Move to the next interactive element |
| Shift + Tab | Move to the previous element |
| Enter | Activate links and buttons |
| Space | Activate buttons and checkboxes |
| Arrow keys | Navigate certain controls |

**Remember:** All interactive elements should be usable with a keyboard.

---

## 7. Color Contrast and Readability

Text should have sufficient contrast against its background.

Recommended WCAG contrast ratios:

- Normal text: At least 4.5:1.
- Large text: At least 3:1.

Best practices:

- Avoid using color alone to communicate information.
- Use readable font sizes.
- Maintain clear spacing.
- Provide visible keyboard focus indicators.

---

## 8. ARIA Attributes

ARIA stands for Accessible Rich Internet Applications.

It provides additional accessibility information when native HTML is not sufficient.

Example:

```html
<button aria-label="Close menu">X</button>
```

Important ARIA attributes:

- `aria-label` — provides an accessible name.
- `aria-hidden` — hides content from assistive technology.
- `aria-expanded` — indicates whether content is expanded.
- `aria-describedby` — connects an element to a description.

**Remember:** Use semantic HTML first. Add ARIA only when necessary.

---

## 9. HTML Review Checklist

Before submitting an HTML page, check:

- [ ] Correct HTML5 document structure.
- [ ] Proper `lang` attribute.
- [ ] Meaningful page title.
- [ ] Correct heading hierarchy.
- [ ] Semantic HTML elements.
- [ ] Images have appropriate alt text.
- [ ] Forms have associated labels.
- [ ] Links have meaningful text.
- [ ] Keyboard navigation works.
- [ ] Tables have proper headings.
- [ ] No unnecessary or invalid HTML elements.
- [ ] HTML validation completed.

---

## 10. Quick Revision

| Concept | Remember |
|---|---|
| Accessibility | Website usable by everyone |
| Semantic HTML | Meaningful HTML elements |
| Alt text | Describes images |
| Keyboard navigation | Use website without a mouse |
| Contrast | Difference between text and background |
| ARIA | Additional accessibility information |
| Screen reader | Reads webpage content aloud |
| WCAG | Web Content Accessibility Guidelines |

**My takeaway:** Accessibility is not an extra feature. It is an important part of building a good website. Semantic HTML, meaningful alt text, proper labels and keyboard support make websites more accessible.
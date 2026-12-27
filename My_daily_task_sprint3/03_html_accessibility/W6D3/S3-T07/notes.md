# HTML Day – Accessibility & HTML 

## 1. What is Web Accessibility?

Web accessibility means designing websites so that everyone, including people with disabilities, can easily access and use them.

**Goal:** Make websites usable for everyone.

### Four Principles of Accessibility (POUR)

1. **Perceivable** – Users must be able to see or hear the content.
2. **Operable** – Users must be able to navigate and operate the website.
3. **Understandable** – Content should be clear and easy to understand.
4. **Robust** – Content should work with different browsers and assistive technologies.

## 2. Semantic HTML

Semantic HTML uses meaningful HTML elements to describe the purpose of content.

| Element | Purpose |
|---|---|
| `<header>` | Defines the header section |
| `<nav>` | Defines navigation links |
| `<main>` | Defines the main content |
| `<section>` | Groups related content |
| `<article>` | Defines independent content |
| `<footer>` | Defines the footer section |

**Benefits:**
- Improves accessibility.
- Helps search engines understand content.
- Makes code easier to read and maintain.

## 3. Important Accessibility Concepts

### Alt Text
The `alt` attribute describes images for screen reader users.

```html
<img src="puppy.jpg" alt="A small brown puppy playing">
```

### Labels in Forms
Every form input should have a properly associated label.

```html
<label for="email">Email:</label>
<input type="email" id="email" name="email">
```

### Keyboard Accessibility
- Users should be able to navigate using the keyboard.
- `Tab` moves between interactive elements.
- `Enter` or `Space` activates controls.
- Always maintain visible focus indicators.

### ARIA Attributes
ARIA (Accessible Rich Internet Applications) provides additional accessibility information to assistive technologies.

Example:

```html
<button aria-label="Close menu">X</button>
```

## 4. HTML Accessibility Best Practices

1. Use semantic HTML elements.
2. Add meaningful alt text to images.
3. Maintain proper heading order (`h1` to `h6`).
4. Provide labels for all form fields.
5. Maintain sufficient colour contrast.
6. Use descriptive link text.
7. Ensure keyboard navigation works.
8. Use table headings (`th`) with appropriate `scope`.
9. Set the page language using the `lang` attribute.
10. Provide meaningful page titles.

## 5. HTML Review – Core Concepts

| Concept | Purpose |
|---|---|
| HTML | Structures web pages |
| HTML5 | Modern HTML standard |
| Semantic HTML | Gives meaning to content |
| Forms | Collect user information |
| Tables | Display structured data |
| CSS | Styles web pages |
| Attributes | Provide additional element information |
| DOM | Represents HTML as a document tree |
| Hyperlinks | Connect different pages |
| Validation | Checks HTML correctness |

## 6. Basic HTML5 Structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Website</title>
</head>
<body>

    <header>
        <h1>Welcome</h1>
    </header>

    <nav>
        <a href="index.html">Home</a>
    </nav>

    <main>
        <section>
            <h2>About Us</h2>
            <p>This is my website.</p>
        </section>
    </main>

    <footer>
        <p>Copyright 2026</p>
    </footer>

</body>
</html>
```

## 7. Accessibility Testing Tools

- **WAVE** – Identifies accessibility issues.
- **Lighthouse** – Checks accessibility and website quality.
- **axe DevTools** – Detects accessibility problems.
- **Screen Readers** – Help visually impaired users access website content.

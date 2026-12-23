# HTML5 Document Structure & Semantic Elements

## 1. HTML5 Document Structure

HTML5 provides a standard structure for creating web pages.

### Basic HTML5 Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Web Page</title>
</head>
<body>
    <h1>Welcome</h1>
    <p>This is my web page.</p>
</body>
</html>
```

### Important Tags

- `<!DOCTYPE html>` – Declares that the document uses HTML5.
- `<html>` – Root element of the HTML page.
- `<head>` – Contains metadata and page information.
- `<title>` – Defines the browser tab title.
- `<meta charset="UTF-8">` – Defines character encoding.
- `<body>` – Contains the visible content of the webpage.

## 2. Semantic Elements

Semantic elements clearly describe the meaning and purpose of their content.

### Common Semantic Elements

| Element | Purpose |
|---|---|
| `<header>` | Defines introductory content or page header. |
| `<nav>` | Contains navigation links. |
| `<main>` | Contains the main content of the page. |
| `<section>` | Groups related content. |
| `<article>` | Represents independent content. |
| `<aside>` | Contains additional or related information. |
| `<footer>` | Defines footer information. |
| `<figure>` | Represents images or illustrations. |
| `<figcaption>` | Provides a caption for a figure. |

### Example

```html
<body>
    <header>
        <h1>My Blog</h1>
        <nav>
            <a href="/">Home</a>
            <a href="/about">About</a>
        </nav>
    </header>

    <main>
        <article>
            <h2>Learning HTML5</h2>
            <p>Semantic elements give meaning to content.</p>
        </article>

        <aside>
            <p>Related information</p>
        </aside>
    </main>

    <footer>
        <p>Copyright 2026 My Blog</p>
    </footer>
</body>
```

## 3. Benefits of Semantic HTML

- **Accessibility:** Helps screen readers understand webpage structure.
- **SEO:** Helps search engines understand webpage content.
- **Readability:** Makes code easier to understand.
- **Maintainability:** Makes HTML code easier to manage and update.

## 4. Semantic vs Non-Semantic Elements

**Semantic Elements:**
- Clearly describe their purpose.
- Examples: `<header>`, `<footer>`, `<article>`, `<nav>`.

**Non-Semantic Elements:**
- Do not describe the meaning of their content.
- Mainly used for grouping and styling.
- Examples: `<div>`, `<span>`.



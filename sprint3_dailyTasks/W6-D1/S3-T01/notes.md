# HTML5 Document Structure & Semantic Elements

## 1. HTML5 Document Structure

HTML5 provides the standard structure for creating web pages.

### Basic HTML5 Boilerplate

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Web Page</title>
</head>
<body>
    <h1>Hello World!</h1>
    <p>Welcome to my website.</p>
</body>
</html>
```

### Important tags

- `<!DOCTYPE html>` – Declares that the document uses HTML5.
- `<html>` – Root element of the HTML page.
- `<head>` – Contains page information and metadata.
- `<title>` – Sets the browser tab title.
- `<meta>` – Provides metadata such as character encoding.
- `<body>` – Contains all visible webpage content.

## 2. Semantic Elements

Semantic elements clearly describe the purpose of the content they contain.

Instead of using `<div>` everywhere, HTML5 provides meaningful tags.

### Important semantic tags

| Tag | Purpose |
|---|---|
| `<header>` | Introductory content or page heading |
| `<nav>` | Navigation links |
| `<main>` | Main content of the page |
| `<section>` | Groups related content |
| `<article>` | Independent, self-contained content |
| `<aside>` | Related or additional information |
| `<footer>` | Footer information |
| `<figure>` | Groups images, diagrams or illustrations |
| `<figcaption>` | Caption for a figure |

## 3. Example of Semantic HTML

```html
<body>

    <header>
        <h1>My Website</h1>
    </header>

    <nav>
        <a href="/">Home</a>
        <a href="/about">About</a>
    </nav>

    <main>
        <section>
            <h2>About HTML</h2>
            <p>HTML structures web pages.</p>
        </section>

        <article>
            <h2>HTML5 Features</h2>
            <p>HTML5 introduced semantic elements.</p>
        </article>

        <aside>
            <p>Related information</p>
        </aside>
    </main>

    <footer>
        <p>Copyright 2026</p>
    </footer>

</body>
```

## 4. Why use Semantic HTML?

1. **Readability:** Makes code easier to understand.
2. **Accessibility:** Helps screen readers understand page structure.
3. **SEO:** Helps search engines understand content.
4. **Maintainability:** Makes code easier to manage.

## 5. Semantic vs Non-Semantic Elements

| Semantic | Non-semantic |
|---|---|
| `<header>` | `<div>` |
| `<footer>` | `<span>` |
| `<article>` | `<div>` |
| `<nav>` | `<div>` |
| `<section>` | `<div>` |

- Semantic elements describe their meaning.
- Non-semantic elements do not describe their content's purpose.

## 6. Important Points to Remember

- HTML is used to structure web content.
- HTML5 uses `<!DOCTYPE html>`.
- `<head>` contains metadata; `<body>` contains visible content.
- `<main>` represents the primary content of the page.
- A page should generally have one main content area.
- Semantic tags improve accessibility and code readability.
- Use `<div>` when no more meaningful semantic element fits.

**My understanding:** HTML provides the structure of a webpage, while semantic elements make that structure meaningful and easier for browsers, developers and assistive technologies to understand.
# S3-T13 – CSS Typography, Positioning & Variables

## 1. CSS Typography

Typography is used to control how text looks on a webpage.

Some important properties:
- `font-family` – changes the font.
- `font-size` – changes the text size.
- `font-weight` – makes text bold or normal.
- `color` – changes text color.
- `text-align` – aligns text.
- `line-height` – controls spacing between lines.

In MFG-CP-03, typography is used to make page headings, table data, buttons and messages easy to read.

## 2. CSS Positioning

Positioning is used to control where elements appear on a webpage.

Important values:
- `static` – default position.
- `relative` – positions an element relative to its normal position.
- `absolute` – positions an element relative to its nearest positioned parent.
- `fixed` – keeps an element in the same screen position.
- `sticky` – keeps an element stuck while scrolling.

In MFG-CP-03, positioning can be used for dropdown menus, modals and action buttons.

## 3. CSS Variables

CSS variables are reusable values that help us avoid repeating the same CSS values.

We define them using `--` and access them using `var()`.

Example:

```css
:root {
    --primary-color: #1e3a5f;
    --background-color: #f4f7fb;
    --text-color: #263445;
}
```

Usage:

```css
h1 {
    color: var(--primary-color);
}
```
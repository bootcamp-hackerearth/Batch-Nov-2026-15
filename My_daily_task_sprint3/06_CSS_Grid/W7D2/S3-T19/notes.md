# CSS Grid Layouts – Personal Notes

## 1. Introduction to CSS Grid
- CSS Grid is a two-dimensional layout system.
- It helps arrange elements into rows and columns.
- It is useful for creating complex and responsive web layouts.
- Grid works with both horizontal and vertical alignment.

## 2. Grid Container and Grid Items
- **Grid Container:** Parent element with `display: grid`.
- **Grid Items:** Direct child elements inside the grid container.

```css
.container {
    display: grid;
}
```

## 3. Defining Rows and Columns

- `grid-template-columns`: Defines column sizes.
- `grid-template-rows`: Defines row sizes.
- `gap`: Adds space between rows and columns.

```css
.container {
    display: grid;
    grid-template-columns: 200px 1fr 1fr;
    grid-template-rows: 100px auto;
    gap: 20px;
}
```

## 4. Important Grid Properties

| Property | Purpose |
|---|---|
| `display: grid` | Creates a grid container |
| `grid-template-columns` | Defines columns |
| `grid-template-rows` | Defines rows |
| `gap` | Adds spacing |
| `grid-column` | Controls column placement |
| `grid-row` | Controls row placement |
| `justify-items` | Aligns items horizontally |
| `align-items` | Aligns items vertically |
| `place-items` | Aligns items in both directions |

## 5. Fractional Unit (fr)
- `fr` represents a fraction of the available space.
- It distributes remaining space proportionally.

```css
.container {
    grid-template-columns: 1fr 2fr 1fr;
}
```

## 6. Repeat Function
- `repeat()` reduces repetitive column or row definitions.

```css
.container {
    grid-template-columns: repeat(3, 1fr);
}
```

## 7. Responsive Grid Layout
- CSS Grid helps create responsive layouts.
- `auto-fit` and `auto-fill` automatically arrange columns.
- `minmax()` defines minimum and maximum column sizes.

```css
.container {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
}
```

## 8. Grid Template Areas
- `grid-template-areas` helps create named layout sections.
- It makes page structures easier to understand.

```css
.container {
    display: grid;
    grid-template-areas:
        "header header"
        "sidebar content"
        "footer footer";
    grid-template-columns: 200px 1fr;
}

.header {
    grid-area: header;
}

.sidebar {
    grid-area: sidebar;
}

.content {
    grid-area: content;
}

.footer {
    grid-area: footer;
}
```

## 9. CSS Grid vs Flexbox

| CSS Grid | Flexbox |
|---|---|
| Two-dimensional layout | One-dimensional layout |
| Works with rows and columns | Works with a row or column |
| Best for complete page layouts | Best for component alignment |


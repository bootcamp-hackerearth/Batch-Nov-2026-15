# CSS Typography, Positioning & Variables

## 1. CSS Typography
- Typography controls how text appears on a webpage.
- `font-family` defines the font style.
- `font-size` controls text size.
- `font-weight` controls text thickness.
- `line-height` manages spacing between lines.
- `letter-spacing` adjusts spacing between characters.
- `text-align` aligns text (left, center, right).

## 2. CSS Positioning
CSS positioning controls where elements appear on a webpage.

- `static`: Default position of an element.
- `relative`: Positions an element relative to its normal position.
- `absolute`: Positions an element relative to its nearest positioned ancestor.
- `fixed`: Keeps an element fixed on the screen while scrolling.
- `sticky`: Makes an element stick when reaching a specified scroll position.
- `z-index`: Controls the stacking order of elements.

## 3. CSS Variables
- CSS variables store reusable values such as colors, spacing, and font sizes.
- They are declared using `--variable-name`.
- They are accessed using `var()`.

Example:

```css
:root {
    --primary-color: #2563eb;
    --text-color: #1e293b;
    --spacing: 1rem;
}

.heading {
    color: var(--primary-color);
    margin-bottom: var(--spacing);
}
```
## 5. Font Units
CSS provides different units to control text size.

- `px`: Fixed pixel size.
- `em`: Relative to the parent element's font size.
- `rem`: Relative to the root element's font size.
- `%`: Relative to the parent element.

Example:
```css
h1 {
    font-size: 2rem;
}
```

## 6. Text Decoration and Transformation
- `text-decoration`: Adds underline, overline, or line-through.
- `text-transform`: Changes text to uppercase, lowercase, or capitalize.
- `text-indent`: Adds indentation to the first line.
- `white-space`: Controls how whitespace is handled.

## 7. Positioning Properties
Important properties used with CSS positioning:

- `top`: Sets distance from the top.
- `bottom`: Sets distance from the bottom.
- `left`: Sets distance from the left.
- `right`: Sets distance from the right.
- `z-index`: Controls which element appears in front.

## 8. CSS Variables – Scope
- Global variables are declared inside `:root`.
- Local variables are declared inside a selector.
- Variables can be reused throughout stylesheets.
- `var(--name, fallback)` provides a fallback value.

## 9. CSS Inheritance
- Some CSS properties are inherited from parent elements.
- Text properties like `color` and `font-family` are commonly inherited.
- Properties like `margin`, `padding`, and `border` are not normally inherited.

## Best Practices
- Use consistent font sizes and spacing.
- Prefer `rem` for scalable typography and spacing.
- Use CSS variables for reusable colors and values.
- Avoid unnecessary absolute positioning.
- Maintain readable contrast between text and background.
- Use responsive layouts for different screen sizes.
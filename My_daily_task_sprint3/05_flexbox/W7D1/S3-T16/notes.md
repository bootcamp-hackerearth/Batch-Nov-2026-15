# CSS Flexbox Layouts

## 1. What is Flexbox?
- Flexbox (Flexible Box Layout) is a CSS layout model used to arrange elements in rows or columns.
- It helps create flexible and responsive layouts.
- It distributes available space between elements.
- Flexbox works with a parent container and its child elements.

## 2. Important Flexbox Properties

### Container Properties (Parent)

| Property | Purpose |
|---|---|
| `display: flex` | Enables Flexbox |
| `flex-direction` | Sets row or column direction |
| `justify-content` | Aligns items along the main axis |
| `align-items` | Aligns items along the cross axis |
| `flex-wrap` | Allows items to move to the next line |
| `align-content` | Aligns multiple flex lines |
| `gap` | Adds space between items |

### Item Properties (Children)

| Property | Purpose |
|---|---|
| `flex-grow` | Allows an item to grow |
| `flex-shrink` | Allows an item to shrink |
| `flex-basis` | Sets the initial item size |
| `flex` | Shorthand for grow, shrink and basis |
| `align-self` | Aligns an individual item |
| `order` | Changes the display order |

## 3. Flex Direction

- `row` – Items arranged horizontally (default).
- `row-reverse` – Items arranged horizontally in reverse.
- `column` – Items arranged vertically.
- `column-reverse` – Items arranged vertically in reverse.

## 4. Justify Content

Controls alignment along the main axis.

- `flex-start` – Aligns items at the start.
- `flex-end` – Aligns items at the end.
- `center` – Centers items.
- `space-between` – Equal space between items.
- `space-around` – Space around each item.
- `space-evenly` – Equal spacing everywhere.

## 5. Align Items

Controls alignment along the cross axis.

- `stretch` – Stretches items (default).
- `flex-start` – Aligns items at the start.
- `flex-end` – Aligns items at the end.
- `center` – Centers items.
- `baseline` – Aligns text baselines.

## 6. Flex Wrap

- `nowrap` – Keeps all items on one line (default).
- `wrap` – Moves items to the next line when needed.
- `wrap-reverse` – Wraps items in reverse order.

## 7. Simple Flexbox Example

```css
.container {
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}

.item {
    flex: 1 1 12rem;
}
```

## 8. Real-World Applications

1. **Navbar:** Align navigation links horizontally.
2. **Cards:** Arrange multiple cards in a row.
3. **Sidebar:** Create sidebar and main content layouts.
4. **Hero Section:** Center content vertically and horizontally.
5. **Responsive Layout:** Adjust elements based on available screen space.

## 9. Flexbox vs Grid

| Flexbox | CSS Grid |
|---|---|
| One-dimensional layout | Two-dimensional layout |
| Works with rows or columns | Works with rows and columns |
| Best for navbars and cards | Best for complex page layouts |
| Content-focused | Layout-focused |

## 10. Key Takeaways

- `display: flex` activates Flexbox.
- `justify-content` controls main-axis alignment.
- `align-items` controls cross-axis alignment.
- `flex-wrap` helps create responsive layouts.
- `gap` provides consistent spacing.
- Flexbox reduces the need for floats and complicated positioning.

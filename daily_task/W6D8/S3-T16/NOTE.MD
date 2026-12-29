# S3-T16 – Flexbox Layouts

## What is Flexbox?

Flexbox is a CSS layout system used to arrange elements inside a container.

It helps us arrange items horizontally or vertically and control their spacing and alignment.

## Important terms

- Flex container: The parent element where we apply `display: flex`.
- Flex items: The child elements inside the flex container.
- Main axis: The direction in which flex items are arranged.
- Cross axis: The direction perpendicular to the main axis.

## Important CSS properties

1. `display: flex` – activates Flexbox.
2. `flex-direction` – controls row or column direction.
3. `justify-content` – controls alignment along the main axis.
4. `align-items` – controls alignment along the cross axis.
5. `gap` – adds space between items.
6. `flex-wrap` – allows items to move to another line.

## Practical example

In MFG-CP-03, we can use Flexbox on the Lots Management page to arrange the page heading and action buttons.

```css
.page-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.action-buttons {
    display: flex;
    gap: 10px;
}
```

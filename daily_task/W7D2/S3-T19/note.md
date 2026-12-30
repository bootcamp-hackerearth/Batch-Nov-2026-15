# S3-T19 – CSS Grid Layouts

## What is CSS Grid?

CSS Grid is a CSS layout system used to arrange webpage elements in rows and columns. It helps create structured and organised layouts.

## Why do we use it?

- To arrange elements in rows and columns.
- To create dashboard layouts.
- To control the size and position of elements.
- To make layouts responsive and easier to maintain.

## Important concepts

- `display: grid` – enables Grid layout.
- `grid-template-columns` – defines columns.
- `grid-template-rows` – defines rows.
- `gap` – adds space between grid items.
- `fr` – divides available space into fractions.
- Grid container – parent element.
- Grid item – child element.

## Example

```css
.container {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}
```

This creates two equal columns with 20px spacing.

## Application in MFG-CP-03

CSS Grid can be used to arrange dashboard cards, production summaries and different information sections in the Production Traceability application.

For example, lot statistics and production order summaries can be displayed in a neat grid layout.

## Difference between Grid and Flexbox

Flexbox is mainly used for arranging elements in one direction, either a row or a column. CSS Grid is used when we need to control both rows and columns.

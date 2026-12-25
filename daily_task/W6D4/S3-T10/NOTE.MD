# S3-T10 – CSS3 Core: Selectors & the Box Model

## 1. What is CSS?

CSS stands for Cascading Style Sheets. It is used to style HTML pages.

It helps us control colors, fonts, spacing, sizes, borders and layouts.

## 2. CSS Selectors

Selectors are used to target HTML elements and apply styles.

- Element selector: Selects elements using their tag name.
- Class selector: Selects elements using a class name. It starts with a dot.
- ID selector: Selects an element using its ID. It starts with #.
- Universal selector: Selects all elements using *.
- Group selector: Applies the same styles to multiple selectors.

## 3. CSS Box Model

Every HTML element is treated as a rectangular box.

The Box Model contains four parts:

1. Content – Actual text or content inside the element.
2. Padding – Space between content and border.
3. Border – Line around the element.
4. Margin – Space outside the border.

## 4. Box-sizing

- content-box: Width and height apply to the content only.
- border-box: Width and height include content, padding and border.

We commonly use `box-sizing: border-box` to make element sizing easier.

## 5. Application in MFG-CP-03

In our Production Traceability project, CSS selectors and the Box Model are used to style:

- Lot management tables.
- Search boxes and buttons.
- Status badges such as Available, Hold and Consumed.
- Modal popups for registering and splitting lots.
- Spacing between different sections.

## 6. What I understood

CSS selectors help us choose which HTML elements to style.

The Box Model helps us understand the space occupied by each element.

Both concepts are important for creating a clean and properly arranged frontend.
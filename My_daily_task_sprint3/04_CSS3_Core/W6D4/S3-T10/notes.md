# CSS3 Core – Selectors & The Box Model

## 1. Introduction to CSS3

CSS (Cascading Style Sheets) is used to style HTML elements and control the appearance of web pages.

CSS helps to:
- Change text colors and font styles.
- Add backgrounds and borders.
- Control spacing and layouts.
- Make websites responsive.
- Improve the overall user experience.

### CSS Syntax

```css
selector {
    property: value;
}
```

Example:

```css
h1 {
    color: blue;
    font-size: 24px;
}
```

- Selector: Targets the HTML element.
- Property: Defines what to style.
- Value: Defines how the property should look.

## 2. CSS Selectors

CSS selectors are used to target specific HTML elements for styling.

### 2.1 Universal Selector

Selects all HTML elements.

```css
* {
    margin: 0;
    padding: 0;
}
```

### 2.2 Element Selector

Selects elements based on their tag name.

```css
p {
    color: green;
}
```

### 2.3 Class Selector

Selects elements using a class name. It starts with a dot (`.`).

```html
<p class="description">Welcome to CSS</p>
```

```css
.description {
    color: blue;
}
```

### 2.4 ID Selector

Selects an element using its unique ID. It starts with a hash (`#`).

```html
<h1 id="heading">Welcome</h1>
```

```css
#heading {
    color: red;
}
```

### 2.5 Grouping Selector

Applies the same styles to multiple selectors.

```css
h1, h2, p {
    font-family: Arial, sans-serif;
}
```

### 2.6 Descendant Selector

Selects elements inside another element, at any nesting level.

```css
div p {
    color: purple;
}
```

### 2.7 Child Selector

Selects only direct children of an element.

```css
div > p {
    color: orange;
}
```

### 2.8 Attribute Selector

Selects elements based on their attributes.

```css
input[type="text"] {
    border: 1px solid gray;
}
```

### 2.9 Pseudo-class Selector

Styles an element based on its state or position.

```css
button:hover {
    background-color: blue;
    color: white;
}
```

Other examples:
- `:focus` – When an element receives focus.
- `:first-child` – Selects the first child.
- `:last-child` – Selects the last child.
- `:nth-child()` – Selects elements based on their position.

### 2.10 Pseudo-element Selector

Styles a specific part of an element.

```css
p::first-letter {
    font-size: 25px;
}
```

Other examples:
- `::before`
- `::after`
- `::first-line`
- `::selection`

## 3. CSS Specificity

Specificity determines which CSS rule is applied when multiple rules target the same element.

Priority from highest to lowest:

1. Inline styles
2. ID selectors
3. Class, attribute and pseudo-class selectors
4. Element and pseudo-element selectors

Example:

```css
p {
    color: green;
}

.text {
    color: blue;
}

#content {
    color: red;
}
```

If the paragraph has both the class `text` and ID `content`, the text appears red because the ID selector has higher specificity.

### !important

`!important` gives a declaration priority over normal declarations in the cascade.

```css
p {
    color: red !important;
}
```

It should be used carefully because it makes CSS harder to maintain.

## 4. CSS Cascade

The cascade determines which CSS declaration wins when multiple rules apply.

The main factors are:

- Origin and importance.
- Specificity.
- Scoping proximity.
- Source order.

If two declarations have equal priority and specificity, the rule written last generally wins.

Example:

```css
p {
    color: red;
}

p {
    color: blue;
}
```

The paragraph appears blue because the second rule comes later.

## 5. CSS Box Model

The CSS Box Model explains how every HTML element is represented as a rectangular box.

It consists of four main parts:

1. Content
2. Padding
3. Border
4. Margin

### 5.1 Content

The actual text, image or other content inside an element.

```css
.box {
    width: 200px;
    height: 100px;
}
```

### 5.2 Padding

Space between the content and the border.

```css
.box {
    padding: 20px;
}
```

### 5.3 Border

A line surrounding the padding and content.

```css
.box {
    border: 2px solid black;
}
```

### 5.4 Margin

Space outside the border, separating an element from other elements.

```css
.box {
    margin: 15px;
}
```

## 6. Box Model Calculation

By default, CSS uses `content-box`.

Example:

```css
.box {
    width: 200px;
    padding: 20px;
    border: 5px solid black;
    margin: 10px;
}
```

Total width calculation:

- Content width = 200px
- Left and right padding = 40px
- Left and right border = 10px
- Left and right margin = 20px

Total occupied width = 270px.

## 7. Box-sizing Property

The `box-sizing` property controls how the width and height of an element are calculated.

### content-box

Width and height apply only to the content.

```css
.box {
    box-sizing: content-box;
}
```

### border-box

Width and height include content, padding and border.

```css
* {
    box-sizing: border-box;
}
```

I prefer using `border-box` because it makes element sizing easier and more predictable.

## 8. Margin vs Padding

| Margin | Padding |
|---|---|
| Space outside the border | Space inside the border |
| Separates elements | Creates space around content |
| Background does not extend into margin | Background extends into padding |

## 9. Important CSS Units

| Unit | Meaning |
|---|---|
| px | Pixels |
| % | Percentage of a reference dimension |
| em | Relative to the element's font size (for font-size) |
| rem | Relative to the root element's font size |
| vw | Viewport width |
| vh | Viewport height |

Example:

```css
.container {
    width: 80%;
    padding: 1rem;
    margin: 2rem auto;
}
```
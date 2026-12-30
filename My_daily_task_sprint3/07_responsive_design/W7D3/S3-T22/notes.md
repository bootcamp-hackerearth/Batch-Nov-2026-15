# Responsive Design & Media Queries

## 1. What is Responsive Web Design?

Responsive Web Design (RWD) is an approach to designing websites that automatically adjust their layout and content according to different screen sizes and devices.

**Goal:** Make websites user-friendly on mobiles, tablets, laptops, and desktops.

### Key Principles
- Flexible layouts
- Responsive images
- CSS media queries
- Mobile-first design
- Flexible typography

## 2. Viewport

The viewport is the visible area of a web page on a device.

Add this meta tag inside the HTML `<head>`:

```html
<meta name="viewport" content="width=device-width, initial-scale=1.0">
```

- `width=device-width` – Matches the screen width.
- `initial-scale=1.0` – Sets the initial zoom level.

## 3. Media Queries

Media queries allow us to apply different CSS styles based on screen size, orientation, and device characteristics.

### Syntax

```css
@media (max-width: 768px) {
    body {
        background-color: lightblue;
    }
}
```

The styles apply when the viewport width is 768px or less.

### Common Breakpoints

| Device | Breakpoint |
|---|---|
| Mobile | 480px |
| Tablet | 768px |
| Laptop | 1024px |
| Desktop | 1200px |

*Breakpoints should be selected based on when the content needs a layout change, not just device names.*

## 4. Types of Media Queries

**Max-width:** Applies styles below or at a specified width.

```css
@media (max-width: 600px) {
    .container {
        width: 100%;
    }
}
```

**Min-width:** Applies styles above or at a specified width.

```css
@media (min-width: 768px) {
    .container {
        width: 80%;
    }
}
```

**Orientation:** Changes styles based on screen orientation.

```css
@media (orientation: landscape) {
    body {
        background-color: lightgray;
    }
}
```

## 5. Mobile-First Design

Mobile-first design means designing for smaller screens first and gradually adding styles for larger screens.

```css
/* Mobile */
.container {
    width: 100%;
}

/* Tablet and above */
@media (min-width: 768px) {
    .container {
        width: 80%;
    }
}

/* Desktop and above */
@media (min-width: 1024px) {
    .container {
        width: 70%;
    }
}
```

**Benefits:**
- Better mobile experience.
- Cleaner CSS.
- Improved performance.
- Easier responsive development.

## 6. Flexible Layouts

Use flexible CSS units instead of fixed pixel values wherever possible.

| Unit | Purpose |
|---|---|
| `%` | Relative to parent element |
| `vw` | Viewport width |
| `vh` | Viewport height |
| `rem` | Relative to root font size |
| `em` | Relative to parent font size |

Example:

```css
.container {
    width: 90%;
    max-width: 1200px;
    margin: auto;
}
```

## 7. Responsive Images

Images should resize according to their container.

```css
img {
    max-width: 100%;
    height: auto;
}
```

- `max-width: 100%` prevents images from overflowing.
- `height: auto` maintains the original aspect ratio.

## 8. Responsive Grid and Flexbox

CSS Grid and Flexbox help create flexible layouts.

**Flexbox:**

```css
.container {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
}
```

**CSS Grid:**

```css
.container {
    display: grid;
    grid-template-columns: repeat(
        auto-fit,
        minmax(250px, 1fr)
    );
    gap: 20px;
}
```

These layouts automatically adjust based on available space.

## 9. Testing Responsive Design

Test websites using:
- Chrome Developer Tools.
- Device Toolbar.
- Different screen resolutions.
- Mobile, tablet, and desktop devices.

Check for:
- Horizontal scrolling.
- Text overflow.
- Image distortion.
- Navigation issues.
- Proper spacing and alignment.

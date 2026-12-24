# HTML Forms & Tables — Personal Notes

## 1. HTML Forms

**What is a form?**

An HTML form collects information from users, such as names, email addresses, passwords and feedback.

### Basic form structure

```html
<form action="/submit" method="post">
    <label for="username">Name:</label>
    <input type="text" id="username" name="username">

    <button type="submit">Submit</button>
</form>
```

### Important form elements

| Element | Purpose |
|---|---|
| `<form>` | Creates a form |
| `<label>` | Provides a description for an input |
| `<input>` | Accepts user input |
| `<textarea>` | Accepts multiple lines of text |
| `<select>` | Creates a dropdown |
| `<option>` | Defines a dropdown option |
| `<button>` | Creates a clickable button |
| `<fieldset>` | Groups related form controls |
| `<legend>` | Provides a title for a fieldset |

### Common input types

```html
<input type="text">
<input type="email">
<input type="password">
<input type="number">
<input type="date">
<input type="radio">
<input type="checkbox">
<input type="file">
<input type="submit">
```

**Remember:**
- `id` uniquely identifies an element.
- `name` identifies the submitted form data.
- `placeholder` displays a temporary hint.
- `required` makes a field mandatory.
- `value` specifies an input's value.

### GET vs POST

| GET | POST |
|---|---|
| Sends data through the URL | Sends data in the request body |
| Suitable for searches | Suitable for submitting data |
| Data appears in URL parameters | Data does not appear in URL parameters |

**Important:** POST does not automatically encrypt data. HTTPS is needed to protect data during transmission.

### Form validation

HTML provides built-in validation attributes:

```html
<input type="email" required>
<input type="number" min="1" max="100">
<input type="text" minlength="3" maxlength="20">
```

These attributes help ensure users enter valid information.

---

## 2. HTML Tables

**What is a table?**

An HTML table displays information in rows and columns.

### Basic table structure

```html
<table>
    <tr>
        <th>Name</th>
        <th>Age</th>
    </tr>

    <tr>
        <td>Arun</td>
        <td>21</td>
    </tr>
</table>
```

### Important table elements

| Element | Purpose |
|---|---|
| `<table>` | Creates a table |
| `<caption>` | Provides a table title |
| `<tr>` | Creates a table row |
| `<th>` | Defines a header cell |
| `<td>` | Defines a data cell |
| `<thead>` | Groups header rows |
| `<tbody>` | Groups main data rows |
| `<tfoot>` | Groups footer rows |

### Semantic table example

```html
<table>
    <caption>Student Details</caption>

    <thead>
        <tr>
            <th scope="col">Name</th>
            <th scope="col">Department</th>
            <th scope="col">Age</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <td>Arun</td>
            <td>ECE</td>
            <td>21</td>
        </tr>
        <tr>
            <td>Priya</td>
            <td>CSE</td>
            <td>22</td>
        </tr>
    </tbody>
</table>
```

### colspan and rowspan

These attributes help merge table cells.

**colspan:** Merges cells horizontally.

```html
<td colspan="2">Combined Cell</td>
```

**rowspan:** Merges cells vertically.

```html
<td rowspan="2">Combined Cell</td>
```

---

## 3. Accessibility Best Practices

- Always associate `<label>` with form inputs using `for` and `id`.
- Use meaningful input types such as `email` and `date`.
- Use `<th>` for table headings.
- Use `scope="col"` or `scope="row"` to identify table headers.
- Add `<caption>` to describe the purpose of a table.
- Do not use tables merely to arrange webpage layouts.

---

## 4. Quick Revision

| Concept | Remember |
|---|---|
| Form | Collects user information |
| Input | Accepts user data |
| Label | Describes an input |
| Required | Makes input mandatory |
| GET | Sends data in URL |
| POST | Sends data in request body |
| Table | Displays rows and columns |
| TR | Table row |
| TH | Table heading |
| TD | Table data |
| Colspan | Merges columns |
| Rowspan | Merges rows |

**My takeaway:** Forms are used to collect information from users, whereas tables are used to organize and display information in rows and columns.
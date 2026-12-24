# HTML Day 2 – Forms & Tables

## 1. HTML Forms

HTML forms are used to collect user information and submit it to a server.

### Important Form Elements

- `<form>` – Creates an HTML form.
- `<label>` – Provides a name or description for an input.
- `<input>` – Accepts user input.
- `<textarea>` – Accepts multi-line text.
- `<select>` – Creates a dropdown list.
- `<option>` – Defines dropdown options.
- `<button>` – Creates a clickable button.

### Important Input Types

| Input Type | Purpose |
|---|---|
| text | Accepts text |
| email | Accepts email address |
| password | Accepts password |
| number | Accepts numbers |
| date | Selects a date |
| radio | Selects one option |
| checkbox | Selects multiple options |
| submit | Submits the form |

### Important Attributes

- `action` – Specifies where form data is submitted.
- `method` – Specifies how data is submitted (GET or POST).
- `name` – Identifies form data when submitted.
- `id` – Uniquely identifies an element.
- `required` – Makes an input mandatory.
- `placeholder` – Displays hint text.
- `value` – Specifies an input's value.
- `for` – Connects a label to an input using its ID.

### Example

```html
<form action="/submit" method="post">
    <label for="name">Name:</label>
    <input type="text" id="name" name="name" required>

    <label for="email">Email:</label>
    <input type="email" id="email" name="email" required>

    <button type="submit">Submit</button>
</form>
```

## 2. HTML Tables

HTML tables are used to display structured data in rows and columns.

### Important Table Elements

- `<table>` – Creates a table.
- `<caption>` – Provides a table title.
- `<thead>` – Contains table headings.
- `<tbody>` – Contains the main table data.
- `<tfoot>` – Contains summary information.
- `<tr>` – Creates a table row.
- `<th>` – Creates a header cell.
- `<td>` – Creates a data cell.

### Important Attributes

- `scope="col"` – Identifies a column header.
- `scope="row"` – Identifies a row header.
- `colspan` – Combines multiple columns.
- `rowspan` – Combines multiple rows.

### Example

```html
<table>
    <caption>Student Marks</caption>

    <thead>
        <tr>
            <th scope="col">Name</th>
            <th scope="col">Marks</th>
        </tr>
    </thead>

    <tbody>
        <tr>
            <td>Arun</td>
            <td>90</td>
        </tr>
        <tr>
            <td>Priya</td>
            <td>95</td>
        </tr>
    </tbody>

    <tfoot>
        <tr>
            <td>Average</td>
            <td>92.5</td>
        </tr>
    </tfoot>
</table>
```

## 3. Accessibility

Accessibility makes websites usable for everyone, including people using screen readers.

Important practices:

- Always use `<label>` with form inputs.
- Use meaningful labels and input names.
- Use `<caption>` to describe tables.
- Use `<th>` for table headings.
- Use `scope` to identify header relationships.
- Use semantic HTML elements.
- Do not use tables for page layout; use CSS Flexbox or Grid instead.

## 4. Difference Between Forms and Tables

| Forms | Tables |
|---|---|
| Collect user information | Display structured information |
| Use input elements | Use rows and columns |
| Submit data | Present data |
| Example: Registration form | Example: Student gradebook |
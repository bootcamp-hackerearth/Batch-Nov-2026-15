# Dunder (Magic) Methods

![alt text](image.png)

Dunder methods are special methods in Python that begin and end with double underscores (`__`). They allow objects to work with built-in operations and functions.

### Money Class

- Used `__str__()` to display objects in a readable format.
- Used `__repr__()` to provide a developer-friendly representation.
- Used `__eq__()` to compare two objects for equality (`==`).
- Used `__lt__()` to compare objects using less than (`<`) and support sorting.

### Vector Class

- Used `__add__()` for vector addition (`+`).
- Used `__sub__()` for vector subtraction (`-`).
- Used `__mul__()` for scalar multiplication (`*`).

### Playlist Class

- Used `__len__()` with the `len()` function to get the number of songs.
- Used `__iter__()` to make the playlist iterable.
- Used `__contains__()` with the `in` keyword to check whether a song exists in the playlist.
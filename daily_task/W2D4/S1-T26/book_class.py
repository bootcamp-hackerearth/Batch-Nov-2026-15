
"""Demonstrate class attributes, class methods and static methods."""


class Book:
    """Represent a book with its basic details."""

    # Class attribute shared by all Book objects.
    book_count = 0

    def __init__(self, title, author, year):
        self.title = title
        self.author = author
        self.year = year

        # Increase the count whenever a Book is created.
        Book.book_count += 1

    def display_details(self):
        """Display the book's information."""
        print(f"Title: {self.title}")
        print(f"Author: {self.author}")
        print(f"Year: {self.year}")

    @classmethod
    def from_string(cls, book_string):
        """Create a Book object from a pipe-separated string."""

        title, author, year = book_string.split("|")

        return cls(title, author, int(year))

    @staticmethod
    def is_valid_year(year):
        """Check whether a publication year is valid."""

        return isinstance(year, int) and 0 < year <= 2026


# Create Book objects normally.
book1 = Book("Python Basics", "John Smith", 2022)
book2 = Book("Clean Code", "Robert Martin", 2008)

# Create another Book using the class method.
book3 = Book.from_string("Learning OOP|David Miller|2024")

print("--- Book Details ---")
book1.display_details()
print()
book2.display_details()
print()
book3.display_details()

# Display total number of books created.
print("\nTotal books:", Book.book_count)

# Test the static method.
print("\n--- Year Validation ---")
print("2024:", Book.is_valid_year(2024))
print("2030:", Book.is_valid_year(2030))
print("-5:", Book.is_valid_year(-5))

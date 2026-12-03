class Book:
    book_count = 0

    def __init__(self, title, year):
        self.title = title
        self.year = year
        Book.book_count += 1

    @classmethod
    def from_string(cls, data):
        title, year = data.split(",")
        return cls(title, int(year))

    @staticmethod
    def validate_year(year):
        return year > 0
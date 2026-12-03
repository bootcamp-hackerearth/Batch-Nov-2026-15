
class Book:

    def __init__(self, title, author, year, price):
        self.title = title
        self.author = author
        self.year = year
        self.price = price

    def display_details(self):
        print(f"Title: {self.title}")
        print(f"Author: {self.author}")
        print(f"Year: {self.year}")
        print(f"Price: Rs.{self.price}")
        print("--------------------")


# Creating objects

book1 = Book("Atomic Habits", "James Clear", 2018, 450)
book2 = Book("The Alchemist", "Paulo Coelho", 1988, 350)
book3 = Book("Wings of Fire", "A.P.J. Abdul Kalam", 1999, 300)

# Displaying details

book1.display_details()
book2.display_details()
book3.display_details()

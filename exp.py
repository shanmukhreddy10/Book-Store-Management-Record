import json
import os
from typing import Dict, Any

# --- 1. Book Class (The Data Model) ---

class Book:
    """
    Represents a single book title, tracking inventory, sales, financial details, 
    physical location (Bookshelf Number), and upcoming status.
    """
    
    def __init__(self, title: str, cost_price: float, selling_price: float, stock_quantity: int, 
                 bookshelf_no: str, sold_quantity: int = 0, is_upcoming: bool = False):
        self.title = title
        self.cost_price = cost_price
        self.selling_price = selling_price
        self.stock_quantity = stock_quantity
        self.bookshelf_no = bookshelf_no
        self.sold_quantity = sold_quantity
        self.is_upcoming = is_upcoming

    def calculate_profit(self) -> float:
        """Calculates the total profit/loss for this specific book title."""
        # Profit/Loss = (Selling Price - Cost Price) * Units Sold
        return (self.selling_price - self.cost_price) * self.sold_quantity

    def add_stock(self, quantity: int):
        """Increases the current stock quantity (for buying new inventory)."""
        self.stock_quantity += quantity
        # If stock is added, it's no longer just an upcoming book placeholder
        self.is_upcoming = False
        print(f"Stock for '{self.title}' increased by {quantity}. New stock: {self.stock_quantity}")

    def sell(self, quantity: int) -> bool:
        """Decreases stock and increases sold quantity (for selling a book)."""
        if self.is_upcoming:
            print(f"Error: '{self.title}' is currently marked as an UPCOMING title and has no physical stock to sell.")
            return False
        
        if quantity <= self.stock_quantity:
            self.stock_quantity -= quantity
            self.sold_quantity += quantity
            print(f"Sale successful: {quantity} unit(s) of '{self.title}' sold.")
            return True
        else:
            print(f"Error: Not enough stock! ({self.stock_quantity} available)")
            return False

    def display_details(self):
        """Prints a detailed report for this book title."""
        status = "UPCOMING (No Stock)" if self.is_upcoming else "IN STOCK"
        
        print(f"\n--- Book Title: {self.title} ({status}) ---")
        print(f"  Location: Bookshelf No. {self.bookshelf_no}")
        print(f"  Cost Price (Bought At): ${self.cost_price:.2f}")
        print(f"  Selling Price (Sold At): ${self.selling_price:.2f}")
        print(f"  Current Stock: {self.stock_quantity}")
        print(f"  Total Units Sold: {self.sold_quantity}")
        print(f"  Profit/Loss from Sales: ${self.calculate_profit():.2f}")

    def to_dict(self) -> Dict[str, Any]:
        """Converts the book object to a dictionary for JSON saving."""
        return {
            'title': self.title,
            'cost_price': self.cost_price,
            'selling_price': self.selling_price,
            'stock_quantity': self.stock_quantity,
            'bookshelf_no': self.bookshelf_no,
            'sold_quantity': self.sold_quantity,
            'is_upcoming': self.is_upcoming
        }

# --- 2. Bookstore Manager Class (The Logic Handler) ---

class BooksellManager:
    """Manages the collection of books, transactions, and financial reports for Booksell."""
    
    FILE_NAME = 'booksell_data.json'

    def __init__(self):
        # Inventory stored by book title (unique key)
        self.inventory: Dict[str, Book] = {} 
        self.load_data()

    def load_data(self):
        """Loads book data from the JSON file."""
        if os.path.exists(self.FILE_NAME):
            try:
                with open(self.FILE_NAME, 'r') as f:
                    data = json.load(f)
                    for title, book_data in data.items():
                        # Unpack dictionary keys directly into Book constructor
                        self.inventory[title] = Book(**book_data) 
                print(f"[System] {len(self.inventory)} book titles loaded successfully for Booksell.")
            except Exception as e:
                print(f"[System Error] Could not load data for Booksell: {e}")
        else:
            print("[System] Data file not found. Starting Booksell with empty inventory.")

    def save_data(self):
        """Saves current inventory data to the JSON file."""
        data_to_save = {title: book.to_dict() for title, book in self.inventory.items()}
        try:
            with open(self.FILE_NAME, 'w') as f:
                json.dump(data_to_save, f, indent=4)
            print("[System] Data successfully saved.")
        except Exception as e:
            print(f"[System Error] Unable to save data: {e}")

    # --- Menu Operations ---

    def entry_buying_book(self):
        """Adds stock to an existing title or creates a new entry."""
        print("\n--- 1. Enter Buying Book (Add Stock/New Title) ---")
        title = input("Enter Book Title: ").strip()
        
        try:
            quantity = int(input("Enter Quantity to Buy: "))
            if quantity <= 0: raise ValueError
        except ValueError:
            print("Invalid quantity. Must be a positive whole number.")
            return

        # Restock Existing Book
        if title in self.inventory:
            self.inventory[title].add_stock(quantity)
        
        # Add New Book
        else:
            print("New book title. Please enter full details.")
            try:
                cost_price = float(input("Enter Cost Price (Store's Purchase Price): $"))
                selling_price = float(input("Enter Selling Price (Customer Price): $"))
                bookshelf_no = input("Enter Bookshelf Number (e.g., A3, 12, Fiction): ").strip()
                if cost_price <= 0 or selling_price <= 0: raise ValueError
            except ValueError:
                print("Invalid price. Must be a positive number.")
                return

            new_book = Book(title, cost_price, selling_price, quantity, bookshelf_no)
            self.inventory[title] = new_book
            print(f"Successfully added new book '{title}' to Bookshelf No. {bookshelf_no} with {quantity} units.")
            
        self.save_data()

    def entry_selling_book(self):
        """Records a sale transaction."""
        print("\n--- 2. Enter Selling Book (Record Sale) ---")
        title = input("Enter Title of Book to Sell: ").strip()
        
        if title not in self.inventory:
            print(f"Error: Book '{title}' not found in inventory.")
            return

        try:
            quantity = int(input(f"Enter quantity of '{title}' sold: "))
            if quantity <= 0: raise ValueError
        except ValueError:
            print("Invalid quantity. Must be a positive whole number.")
            return

        if self.inventory[title].sell(quantity):
            self.save_data()

    def check_book_availability(self):
        """Option 5: Checks and displays stock availability for a specific book."""
        print("\n--- 5. Check Book Availability ---")
        title = input("Enter Book Title to Check: ").strip()
        
        if title in self.inventory:
            book = self.inventory[title]
            
            if book.is_upcoming:
                print(f"\n'{title}' is marked as UPCOMING (Bookshelf {book.bookshelf_no}). Estimated delivery soon.")
            
            print(f"'{title}' (Bookshelf No. {book.bookshelf_no})")
            print(f"Current Stock: **{book.stock_quantity} unit(s)**")
            if book.stock_quantity == 0 and not book.is_upcoming:
                 print("Status: Currently OUT OF STOCK.")
            elif book.stock_quantity > 0:
                 print("Status: Available for immediate sale.")
                 
        else:
            print(f"Error: Book '{title}' not found in the Booksell system.")

    def mark_upcoming_book(self):
        """Option 6: Adds a book title with zero stock as an upcoming release."""
        print("\n--- 6. Mark Upcoming Book ---")
        title = input("Enter Title of Upcoming Book: ").strip()
        
        if title in self.inventory:
            print(f"Error: Book '{title}' already exists. Use Option 1 to add stock.")
            return
            
        print("Please enter pricing details for tracking.")
        try:
            cost_price = float(input("Enter Estimated Cost Price: $"))
            selling_price = float(input("Enter Estimated Selling Price: $"))
            bookshelf_no = input("Enter Planned Bookshelf Number: ").strip()
            if cost_price <= 0 or selling_price <= 0: raise ValueError
        except ValueError:
            print("Invalid price. Must be a positive number.")
            return
            
        # Create a book with 0 stock and set is_upcoming to True
        new_book = Book(title, cost_price, selling_price, 0, bookshelf_no, is_upcoming=True)
        self.inventory[title] = new_book
        print(f"Successfully marked '{title}' as an UPCOMING book (Bookshelf {bookshelf_no}).")
        self.save_data()

    def display_inventory(self):
        """Option 3: Displays all current inventory details."""
        if not self.inventory:
            print("\nInventory is empty.")
            return

        print("\n=============== CURRENT BOOKSELL INVENTORY ===============")
        # Display books sorted by title
        sorted_books = sorted(self.inventory.values(), key=lambda book: book.title)

        for book in sorted_books:
            book.display_details()
            print("-" * 35)
        print("========================================================\n")

    def calculate_store_profit(self):
        """Option 4: Calculates and displays the overall financial report."""
        if not self.inventory:
            print("\nNo sales data available. Inventory is empty.")
            return
            
        overall_profit = sum(book.calculate_profit() for book in self.inventory.values())
        
        print("\n=============== FINANCIAL REPORT ===============")
        print(f"Total Book Titles in System: {len(self.inventory)}")
        print(f"Overall Store Profit/Loss: ${overall_profit:.2f}")
        
        if overall_profit >= 0:
            print("Status: Booksell is **PROFITABLE**.")
        else:
            print("Status: Booksell is currently running at a **LOSS**.")
        print("================================================\n")


# --- 3. Main Application Loop ---

def display_menu():
    print("\n=============================================")
    print("      📚 Booksell Management System 📚")
    print("=============================================")
    print("1. Enter Buying Book (Add Stock/New Title)")
    print("2. Enter Selling Book (Record Sale)")
    print("3. Display Current Inventory (Stock & Sales)")
    print("4. Calculate Store Profit/Loss")
    print("5. Check Book Availability")
    print("6. Mark Upcoming Book")
    print("7. Save & Exit")
    print("Enter your choice (1-7): ", end="")

def main():
    manager = BooksellManager()
    
    while True:
        display_menu()
        choice = input()
        
        if choice == '1':
            manager.entry_buying_book()
        elif choice == '2':
            manager.entry_selling_book()
        elif choice == '3':
            manager.display_inventory()
        elif choice == '4':
            manager.calculate_store_profit()
        elif choice == '5':
            manager.check_book_availability()
        elif choice == '6':
            manager.mark_upcoming_book()
        elif choice == '7':
            manager.save_data() 
            print("\nExiting Booksell System. Goodbye!")
            break
        else:
            print("\nInvalid choice. Please enter a number between 1 and 7.")
            
if __name__ == "__main__":
    main()
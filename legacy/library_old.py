# ============================================================
# LEGACY LIBRARY MANAGEMENT SYSTEM - BEFORE RE-ENGINEERING
# Console-based, no design patterns, no architecture
# This is the "before" version for comparison purposes
# ============================================================

import datetime

# Global variables (bad practice - no encapsulation)
books = []
members = []
issued_books = []

def add_book():
    print("Enter book title: ", end="")
    title = input()
    print("Enter author: ", end="")
    author = input()
    print("Enter ISBN: ", end="")
    isbn = input()
    print("Enter quantity: ", end="")
    qty = int(input())
    
    # No validation, no error handling
    books.append({'title': title, 'author': author, 'isbn': isbn, 'qty': qty})
    print("Book added!")

def add_member():
    print("Enter member name: ", end="")
    name = input()
    print("Enter member ID: ", end="")
    mid = input()
    
    members.append({'name': name, 'id': mid})
    print("Member added!")

def issue_book():
    print("Enter ISBN: ", end="")
    isbn = input()
    print("Enter Member ID: ", end="")
    mid = input()
    
    # No proper lookup, no validation
    for b in books:
        if b['isbn'] == isbn:
            if b['qty'] > 0:
                b['qty'] -= 1
                issued_books.append({'isbn': isbn, 'member_id': mid, 'date': str(datetime.date.today())})
                print("Book issued!")
                return
    print("Book not found or not available!")

def return_book():
    print("Enter ISBN: ", end="")
    isbn = input()
    print("Enter Member ID: ", end="")
    mid = input()
    
    for i in issued_books:
        if i['isbn'] == isbn and i['member_id'] == mid:
            issued_books.remove(i)
            for b in books:
                if b['isbn'] == isbn:
                    b['qty'] += 1
            print("Book returned!")
            return
    print("Record not found!")

def show_books():
    print("\n--- All Books ---")
    for b in books:
        print(f"Title: {b['title']}, Author: {b['author']}, ISBN: {b['isbn']}, Qty: {b['qty']}")

def main():
    while True:
        print("\n1. Add Book\n2. Add Member\n3. Issue Book\n4. Return Book\n5. Show Books\n6. Exit")
        choice = input("Enter choice: ")
        if choice == '1': add_book()
        elif choice == '2': add_member()
        elif choice == '3': issue_book()
        elif choice == '4': return_book()
        elif choice == '5': show_books()
        elif choice == '6': break

if __name__ == "__main__":
    main()

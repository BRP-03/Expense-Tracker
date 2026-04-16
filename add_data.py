import random
from database import database_file # Aapki class import ho rahi hai

# Object create karna jaisa aapne bola
obj = database_file()

# 1. Categories Add Karna (6-7 Categories)
categories = ["Food", "Transport", "Rent", "Utilities", "Entertainment", "Shopping", "Health"]
for cat in categories:
    obj.add_category(cat)

print("Categories added successfully!")

# 2. Expenses Data Generate Karna (Jan to Dec)
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
year = "26"

notes = ["Lunch", "Petrol", "Electricity Bill", "Movie night", "Grocery", "Gym fees", "Medicine", "Internet", "New shirt", "Dinner with friends"]

print("Starting to add expenses... please wait.")

count = 0
for m in months:
    # Har mahine mein 35 random expenses
    for day in range(1, 31): 
        # Date format: "DD MMM YY" (e.g., "05 Apr 26")
        date_str = f"{str(day).zfill(2)} {m} {year}"
        
        # Random data pick karna
        cat = random.choice(categories)
        note = random.choice(notes)
        
        # Amount logic: Rent bada hoga, baki random
        if cat == "Rent":
            amount = random.randint(8000, 12000)
        elif cat == "Food":
            amount = random.randint(100, 800)
        else:
            amount = random.randint(50, 2000)
            
        # Aapka function: add_expense(self, data, note, category, amount)
        # Note: 'data' parameter yahan date ke liye hai
        obj.add_expense(date_str, note, cat, amount)
        count += 1

print(f"Total {count} expenses added from Jan to Dec!")
# Expense Tracker Desktop Application

A modern desktop-based Expense Tracker built with Python and CustomTkinter for managing personal expenses, visualizing spending patterns, and analyzing financial habits through interactive reports and charts.

---

## Overview

This application helps users record, organize, and analyze their expenses through a clean desktop dashboard interface. It provides detailed spending insights, category-based reports, and trend analysis to help users better understand their financial behavior.

---

## Features

### Dashboard

* View total expenses at a glance
* Monthly expense summary
* Top spending category display
* Average monthly spending analytics
* Recent transactions overview
![Dashboard Screenshot](D:\expense_tracker\screenshots\dashboard.png)

### Expense Management

* Add new expenses with date, note, category, and amount
* Edit existing expenses
* Delete expenses
* View all expenses in tabular format
* Load More / Pagination support for large datasets
![Add Expense](D:\expense_tracker\screenshots\add_expense.png)
![View Expense](D:\expense_tracker\screenshots\view_expense.png)

### Category Management

* Add custom categories
* Delete categories
* Organize expenses by category

### Reports & Analytics

* Category-wise Pie Chart
* Monthly Expense Bar Chart
* Spending Trend Line Chart
* Top Expenses Analysis
* Visual Financial Insights Dashboard
![Report](D:\expense_tracker\screenshots\report1.png)
![Report](D:\expense_tracker\screenshots\report2.png)
![Report](D:\expense_tracker\screenshots\report3.png)

### Search & Filtering

* Search expenses by keyword
* Filter by category
* Filter by date range
* Sort by amount/date

### Data Export

* Export data to CSV
* Export data to Excel

---

## Tech Stack

* **Python**
* **CustomTkinter / Tkinter** – GUI Development
* **SQLite** – Local Database Storage
* **Matplotlib** – Charts & Data Visualization
* **OpenPyXL / CSV** – Data Export

---

## Project Structure

```text
ExpenseTracker/
│
├── gui.py
├── backend.py
├── database.py
│
├── data/
    └── expenses.db
```

---

## Architecture

The project follows a layered architecture:

```text
GUI Layer        → User Interface
Backend Layer    → Business Logic / Validation
Database Layer   → SQLite Operations
```

This separation improves maintainability and scalability.

---

## Learning Objectives / Purpose

This project was built as a practice project to strengthen and refresh programming skills while learning to work with:

* Desktop GUI development
* Database integration with SQLite
* Layered software architecture
* CRUD operations
* Data visualization with charts
* Real-world project structuring
* Debugging complex UI/Data flow issues

---

## Current Limitations

* Some edge-case bugs may still exist
* Budget management is not implemented
* AI/Smart Summary feature is not included
* Settings/configuration is limited
* Single-user local desktop application only

---

## Future Scope

* Add monthly budget tracking
* Implement AI-based expense summary
* Add recurring expense support
* Introduce backup/restore functionality
* Add cloud synchronization
* Build web/mobile version

---

## Installation

1. Clone the repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python main.py
```

---

## Author

Developed by **Bhavesh Rajpurohit**

---

## Note

This project was developed primarily for learning and skill enhancement purposes.
It represents a practical implementation of GUI development, database integration, and software architecture concepts in Python.
**The code of gui is made structured by using claude ai.**

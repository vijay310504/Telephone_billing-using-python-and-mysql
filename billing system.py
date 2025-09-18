# File: telephone_billing_system.py

import mysql.connector as sqlt
import random
import pandas as pd
import matplotlib.pyplot as plt

# Database connection
mydb = sqlt.connect(
    host="localhost",
    user="root",
    password="12345678",  # Updated MySQL password
    database="telephone_billing"  # Database for the telephone billing system
)

def create_tables():
    """
    Create necessary tables for the telephone billing system if not already existing.
    """
    try:
        mycursor = mydb.cursor()
        # Create the 'customers' table
        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                CustomerID INT PRIMARY KEY, 
                FullName VARCHAR(50) NOT NULL, 
                PhoneNumber BIGINT UNIQUE NOT NULL, 
                Address VARCHAR(255), 
                Email VARCHAR(100) UNIQUE
            )
        """)

        # Create the 'call_logs' table
        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS call_logs (
                CallID INT PRIMARY KEY,
                CustomerID INT,
                CallDate DATE,
                Duration INT
            )
        """)

        # Create the 'billing' table
        mycursor.execute("""
            CREATE TABLE IF NOT EXISTS billing (
                BillID INT PRIMARY KEY,
                CustomerID INT,
                TotalDuration INT,
                AmountDue DECIMAL(10, 2),
                BillDate DATE
            )
        """)
        print("Tables created successfully!")
    except Exception as e:
        print(f"Error creating tables: {e}")
    finally:
        mycursor.close()

# Admin Functions
def add_customer():
    """
    Add a new customer to the database.
    """
    try:
        mycursor = mydb.cursor()
        CustomerId = random.randint(1, 1000)
        FullName = input("Enter the full name of the customer: ")
        PhoneNumber = int(input("Enter the customer's phone number: "))
        Address = input("Enter the customer's address: ")
        Email = input("Enter the customer's email: ")

        query = "INSERT INTO customers (CustomerID, FullName, PhoneNumber, Address, Email) VALUES (%s, %s, %s, %s, %s)"
        mycursor.execute(query, (CustomerId, FullName, PhoneNumber, Address, Email))
        mydb.commit()
        print("Customer added successfully!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

def view_customers():
    """
    View all customers in the database.
    """
    try:
        mycursor = mydb.cursor()
        mycursor.execute('SELECT * FROM customers')
        customers = mycursor.fetchall()
        if customers:
            df = pd.DataFrame(customers, columns=['CustomerID', 'FullName', 'PhoneNumber', 'Address', 'Email'])
            pd.set_option('max_colwidth', None)
            pd.set_option('max_columns', None)
            print(df)
        else:
            print("No customers found.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

def delete_customer():
    """
    Delete a customer by CustomerID.
    """
    try:
        view_customers()
        mycursor = mydb.cursor()
        CustomerID = int(input("Enter the customer ID to delete: "))
        query = "DELETE FROM customers WHERE CustomerID = %s"
        mycursor.execute(query, (CustomerID,))
        mydb.commit()
        if mycursor.rowcount > 0:
            print("Customer deleted successfully!")
        else:
            print("Customer not found.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

# Billing and Call Log Functions
def add_call_log():
    """
    Add a call log for a customer.
    """
    try:
        view_customers()
        mycursor = mydb.cursor()
        callid = random.randint(1, 1000)
        CustomerID = int(input("Enter the customer ID: "))
        CallDate = input("Enter the call date (YYYY-MM-DD): ")
        Duration = int(input("Enter the call duration in minutes: "))
        query = "INSERT INTO call_logs (CallID, CustomerID, CallDate, Duration) VALUES (%s, %s, %s, %s)"
        mycursor.execute(query, (callid, CustomerID, CallDate, Duration))
        mydb.commit()
        print("Call log added successfully!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

def generate_bill():
    """
    Generate a bill for a customer based on call logs.
    """
    try:
        view_customers()
        mycursor = mydb.cursor()
        BillID = random.randint(1, 1000)
        CustomerID = int(input("Enter the customer ID: "))
        RatePerMinute = float(input("Enter the rate per minute: "))

        # Calculate total duration and amount due
        query = 'SELECT SUM(Duration) FROM call_logs WHERE CustomerID = %s'
        mycursor.execute(query, (CustomerID,))
        total_duration = mycursor.fetchone()[0] or 0
        amount_due = total_duration * RatePerMinute

        # Insert bill into the billing table
        query = "INSERT INTO billing (BillID, CustomerID, TotalDuration, AmountDue, BillDate) VALUES (%s, %s, %s, %s, CURDATE())"
        mycursor.execute(query, (BillID, CustomerID, total_duration, amount_due))
        mydb.commit()
        print(f"Bill generated successfully! Total amount due: {amount_due:.2f}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

def view_bills():
    """
    View all bills and generate summary charts.
    """
    try:
        mycursor = mydb.cursor()
        mycursor.execute("SELECT * FROM billing")
        bills = mycursor.fetchall()

        if not bills:
            print("No bills found.")
            return

        df = pd.DataFrame(bills, columns=['BillID', 'CustomerID', 'TotalDuration', 'AmountDue', 'BillDate'])
        print(df)

        # Generate a bar chart for total billing amount per customer
        customer_bills = df.groupby('CustomerID')['AmountDue'].sum()
        customer_bills.plot(kind='bar', color='blue', title='Total Billing Amount per Customer', xlabel='Customer ID', ylabel='Total Amount Due (INR)')
        plt.show()
    except Exception as e:
        print(f"Error: {e}")
    finally:
        mycursor.close()

# Main Functionality
def admin_module():
    """
    Admin menu for managing customers, call logs, and bills.
    """
    while True:
        print("\nAdmin Menu")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Delete Customer")
        print("4. Add Call Log")
        print("5. Generate Bill")
        print("6. View Bills and Graphs")
        print("7. Exit")
        choice = int(input("Enter your choice: "))
        if choice == 1:
            add_customer()
        elif choice == 2:
            view_customers()
        elif choice == 3:
            delete_customer()
        elif choice == 4:
            add_call_log()
        elif choice == 5:
            generate_bill()
        elif choice == 6:
            view_bills()
        elif choice == 7:
            break
        else:
            print("Invalid choice.")

def main():
    """
    Main menu for the Telephone Billing System.
    """
    create_tables()
    while True:
        print("\nWelcome to Telephone Billing System")
        print("1. Admin")
        print("2. Exit")
        choice = int(input("Enter your choice: "))
        if choice == 1:
            admin_module()
        elif choice == 2:
            print("Exiting system. Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()

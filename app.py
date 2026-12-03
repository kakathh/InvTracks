
import tkinter as tk
from tkinter import messagebox
import mysql.connector
import db
from ui import InventoryApp

def main():
    try:
        db.initialize_database()
        root = tk.Tk()
        InventoryApp(root)
        root.mainloop()

    except mysql.connector.Error as error:
        messagebox.showerror(
            "Database Error",
            "Cannot connect to MySQL.\n\n"
            "Please start MySQL in XAMPP.\n\n"
            + str(error)
        )

if __name__ == "__main__":
    main()

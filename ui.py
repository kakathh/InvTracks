
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import db

BG = "#F1F5F9"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
PURPLE = "#7C3AED"
GREEN = "#059669"
RED = "#DC2626"
ORANGE = "#EA580C"
WHITE = "#FFFFFF"
DARK = "#1E293B"
MUTED = "#64748B"

class InventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Management System")
        self.root.geometry("1200x720")
        self.root.minsize(950, 600)
        self.root.configure(bg=BG)
        self.current_user = None
        self.selected_id = None

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            background=WHITE,
            foreground=DARK,
            rowheight=32,
            fieldbackground=WHITE,
            font=("Arial", 10)
        )
        self.style.configure(
            "Treeview.Heading",
            background=SIDEBAR,
            foreground=WHITE,
            font=("Arial", 10, "bold"),
            padding=9
        )
        self.style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", DARK)]
        )

        self.show_login()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()
        self.root.geometry("900x600")
        self.root.configure(bg=SIDEBAR)

        container = tk.Frame(self.root, bg=SIDEBAR)
        container.pack(expand=True, fill="both")

        panel = tk.Frame(container, bg=WHITE, padx=55, pady=45)
        panel.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            panel,
            text="INVENTORY SYSTEM",
            bg=WHITE,
            fg=PRIMARY,
            font=("Arial", 24, "bold")
        ).pack(pady=(0, 8))

        tk.Label(
            panel,
            text="Administrator Login",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 12)
        ).pack(pady=(0, 25))

        tk.Label(
            panel,
            text="USERNAME",
            bg=WHITE,
            fg=DARK,
            font=("Arial", 9, "bold")
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            panel,
            font=("Arial", 12),
            width=30,
            relief="solid",
            bd=1
        )
        self.username_entry.pack(ipady=9, pady=(6, 16))
        self.username_entry.insert(0, "admin")

        tk.Label(
            panel,
            text="PASSWORD",
            bg=WHITE,
            fg=DARK,
            font=("Arial", 9, "bold")
        ).pack(anchor="w")

        self.password_entry = tk.Entry(
            panel,
            font=("Arial", 12),
            width=30,
            show="*",
            relief="solid",
            bd=1
        )
        self.password_entry.pack(ipady=9, pady=(6, 22))
        self.password_entry.bind("<Return>", lambda event: self.authenticate())

        tk.Button(
            panel,
            text="LOGIN",
            bg=PRIMARY,
            fg=WHITE,
            activebackground=SIDEBAR,
            activeforeground=WHITE,
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.authenticate
        ).pack(fill="x", ipady=10)

        tk.Label(
            panel,
            text="Inventory Management System",
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 9)
        ).pack(pady=(20, 0))

        self.username_entry.focus_set()

    def authenticate(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Enter your username and password."
            )
            return

        try:
            user = db.login(username, password)

            if user:
                self.current_user = user
                self.show_dashboard()
            else:
                messagebox.showerror(
                    "Login Failed",
                    "Incorrect username or password."
                )
                self.password_entry.delete(0, tk.END)

        except Exception as error:
            messagebox.showerror("Login Error", str(error))

    def show_dashboard(self):
        self.clear_window()
        self.root.geometry("1200x720")
        self.root.configure(bg=BG)

        header = tk.Frame(self.root, bg=SIDEBAR, height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="📦 INVENTORY MANAGEMENT",
            bg=SIDEBAR,
            fg=WHITE,
            font=("Arial", 19, "bold")
        ).pack(side="left", padx=25)

        tk.Label(
            header,
            text=f"ADMIN: {self.current_user['username'].upper()}",
            bg=SIDEBAR,
            fg="#BFDBFE",
            font=("Arial", 10, "bold")
        ).pack(side="right", padx=25)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=18)

        self.create_summary_cards(body)

        content = tk.Frame(body, bg=BG)
        content.pack(fill="both", expand=True, pady=(18, 0))

        form_panel = tk.Frame(content, bg=WHITE, padx=18, pady=18)
        form_panel.pack(side="left", fill="y", padx=(0, 15))

        tk.Label(
            form_panel,
            text="PRODUCT DETAILS",
            bg=WHITE,
            fg=SIDEBAR,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(0, 15))

        self.entries = {}

        fields = [
            ("SKU", "sku"),
            ("Product Name", "name"),
            ("Category", "category"),
            ("Price", "price"),
            ("Initial Quantity", "quantity"),
            ("Reorder Level", "reorder")
        ]

        for label, key in fields:
            tk.Label(
                form_panel,
                text=label,
                bg=WHITE,
                fg=DARK,
                font=("Arial", 9, "bold")
            ).pack(anchor="w", pady=(5, 3))

            entry = tk.Entry(
                form_panel,
                font=("Arial", 10),
                width=27,
                relief="solid",
                bd=1
            )
            entry.pack(ipady=6, pady=(0, 5))
            self.entries[key] = entry

        self.make_button(form_panel, "ADD PRODUCT", GREEN, self.add_product).pack(fill="x", pady=(12, 5))
        self.make_button(form_panel, "UPDATE PRODUCT", PRIMARY, self.update_product).pack(fill="x", pady=5)
        self.make_button(form_panel, "DELETE PRODUCT", RED, self.delete_product).pack(fill="x", pady=5)
        self.make_button(form_panel, "CLEAR FORM", MUTED, self.clear_form).pack(fill="x", pady=5)

        right = tk.Frame(content, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        search_bar = tk.Frame(right, bg=WHITE, padx=12, pady=12)
        search_bar.pack(fill="x", pady=(0, 12))

        tk.Label(
            search_bar,
            text="SEARCH:",
            bg=WHITE,
            fg=DARK,
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(0, 8))

        self.search_entry = tk.Entry(
            search_bar,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.search_entry.bind("<KeyRelease>", lambda event: self.refresh_data())

        self.make_button(
            search_bar,
            "REFRESH",
            PRIMARY,
            self.refresh_data
        ).pack(side="left", padx=(8, 0))

        table_panel = tk.Frame(right, bg=WHITE, padx=10, pady=10)
        table_panel.pack(fill="both", expand=True)

        columns = (
            "id", "sku", "name", "category",
            "price", "quantity", "reorder", "status"
        )

        self.tree = ttk.Treeview(
            table_panel,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "ID",
            "sku": "SKU",
            "name": "PRODUCT",
            "category": "CATEGORY",
            "price": "PRICE",
            "quantity": "STOCK",
            "reorder": "REORDER",
            "status": "STATUS"
        }

        widths = {
            "id": 40,
            "sku": 85,
            "name": 140,
            "category": 110,
            "price": 75,
            "quantity": 65,
            "reorder": 75,
            "status": 90
        }

        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_panel,
            orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.select_product)

        actions = tk.Frame(right, bg=BG)
        actions.pack(fill="x", pady=(12, 0))

        self.make_button(actions, "STOCK IN", GREEN, lambda: self.adjust_stock("IN")).pack(side="left", padx=(0, 8))
        self.make_button(actions, "STOCK OUT", ORANGE, lambda: self.adjust_stock("OUT")).pack(side="left", padx=8)
        self.make_button(actions, "HISTORY", PURPLE, self.show_history).pack(side="left", padx=8)
        self.make_button(actions, "CHANGE PASSWORD", SIDEBAR, self.change_password).pack(side="left", padx=8)
        self.make_button(actions, "LOGOUT", RED, self.logout).pack(side="right")

        self.refresh_data()

    def make_button(self, parent, text, color, command):
        return tk.Button(
            parent,
            text=text,
            bg=color,
            fg=WHITE,
            activebackground=SIDEBAR,
            activeforeground=WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            cursor="hand2",
            command=command,
            padx=10,
            pady=8
        )

    def create_summary_cards(self, parent):
        cards = tk.Frame(parent, bg=BG)
        cards.pack(fill="x")

        self.summary_labels = {}

        card_data = [
            ("TOTAL PRODUCTS", "products", PRIMARY),
            ("TOTAL STOCK", "stock", GREEN),
            ("LOW STOCK", "low", ORANGE),
            ("INVENTORY VALUE", "value", PURPLE)
        ]

        for title, key, color in card_data:
            card = tk.Frame(cards, bg=color, padx=18, pady=15)
            card.pack(side="left", fill="both", expand=True, padx=5)

            tk.Label(
                card,
                text=title,
                bg=color,
                fg=WHITE,
                font=("Arial", 9, "bold")
            ).pack(anchor="w")

            label = tk.Label(
                card,
                text="0",
                bg=color,
                fg=WHITE,
                font=("Arial", 23, "bold")
            )
            label.pack(anchor="w", pady=(7, 0))
            self.summary_labels[key] = label

    def get_form_values(self):
        sku = self.entries["sku"].get().strip()
        name = self.entries["name"].get().strip()
        category = self.entries["category"].get().strip()

        if not sku or not name:
            raise ValueError("SKU and Product Name are required.")

        try:
            price = float(self.entries["price"].get() or 0)
            quantity = int(self.entries["quantity"].get() or 0)
            reorder = int(self.entries["reorder"].get() or 5)
        except ValueError:
            raise ValueError("Enter valid numbers for price and quantities.")

        if price < 0 or quantity < 0 or reorder < 0:
            raise ValueError("Values cannot be negative.")

        return sku, name, category, price, quantity, reorder

    def add_product(self):
        try:
            sku, name, category, price, quantity, reorder = self.get_form_values()

            db.add_product(
                sku, name, category, price, quantity, reorder
            )

            messagebox.showinfo(
                "Success",
                "Product added successfully."
            )
            self.clear_form()
            self.refresh_data()

        except Exception as error:
            messagebox.showerror("Add Product Error", str(error))

    def select_product(self, event=None):
        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(selected[0], "values")
        self.selected_id = int(values[0])

        keys = ["sku", "name", "category", "price", "quantity", "reorder"]

        for key, value in zip(keys, values[1:7]):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, value)

    def update_product(self):
        if not self.selected_id:
            messagebox.showwarning("Select Product", "Select a product first.")
            return

        try:
            sku, name, category, price, quantity, reorder = self.get_form_values()

            db.update_product(
                self.selected_id,
                sku,
                name,
                category,
                price,
                reorder
            )

            messagebox.showinfo(
                "Success",
                "Product updated successfully."
            )
            self.clear_form()
            self.refresh_data()

        except Exception as error:
            messagebox.showerror("Update Error", str(error))

    def delete_product(self):
        if not self.selected_id:
            messagebox.showwarning("Select Product", "Select a product first.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this product?"
        )

        if not confirm:
            return

        try:
            db.delete_product(self.selected_id)
            messagebox.showinfo("Success", "Product deleted successfully.")
            self.clear_form()
            self.refresh_data()

        except Exception as error:
            messagebox.showerror(
                "Delete Error",
                "This product may have stock movement history and cannot be deleted.\n\n"
                + str(error)
            )

    def adjust_stock(self, movement_type):
        if not self.selected_id:
            messagebox.showwarning("Select Product", "Select a product first.")
            return

        amount = simpledialog.askinteger(
            "Stock Adjustment",
            "Enter quantity:",
            parent=self.root,
            minvalue=1
        )

        if amount is None:
            return

        note = simpledialog.askstring(
            "Stock Note",
            "Enter a note (optional):",
            parent=self.root
        ) or ""

        try:
            db.adjust_stock(
                self.selected_id,
                movement_type,
                amount,
                note
            )

            messagebox.showinfo(
                "Success",
                f"Stock {movement_type.lower()} completed."
            )
            self.refresh_data()

        except Exception as error:
            messagebox.showerror("Stock Error", str(error))

    def refresh_data(self):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)

            search = self.search_entry.get().strip()
            products = db.get_products(search)

            for product in products:
                status = (
                    "LOW STOCK"
                    if product["quantity"] <= product["reorder_level"]
                    else "AVAILABLE"
                )

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        product["id"],
                        product["sku"],
                        product["name"],
                        product["category"] or "",
                        f"{float(product['price']):.2f}",
                        product["quantity"],
                        product["reorder_level"],
                        status
                    ),
                    tags=(status,)
                )

            self.tree.tag_configure("LOW STOCK", foreground=RED)
            self.tree.tag_configure("AVAILABLE", foreground=GREEN)

            summary = db.get_summary()

            self.summary_labels["products"].config(
                text=summary["total_products"]
            )
            self.summary_labels["stock"].config(
                text=summary["total_stock"]
            )
            self.summary_labels["low"].config(
                text=summary["low_stock"]
            )
            self.summary_labels["value"].config(
                text=f"₱{float(summary['inventory_value']):,.2f}"
            )

        except Exception as error:
            messagebox.showerror("Refresh Error", str(error))

    def clear_form(self):
        self.selected_id = None

        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.tree.selection_remove(self.tree.selection())

    def show_history(self):
        try:
            history = db.get_history()

            window = tk.Toplevel(self.root)
            window.title("Stock Movement History")
            window.geometry("850x450")
            window.configure(bg=BG)

            tk.Label(
                window,
                text="STOCK MOVEMENT HISTORY",
                bg=SIDEBAR,
                fg=WHITE,
                font=("Arial", 16, "bold"),
                pady=15
            ).pack(fill="x")

            frame = tk.Frame(window, bg=WHITE, padx=10, pady=10)
            frame.pack(fill="both", expand=True, padx=15, pady=15)

            columns = (
                "id", "sku", "name", "type",
                "quantity", "note", "date"
            )

            tree = ttk.Treeview(
                frame,
                columns=columns,
                show="headings"
            )

            headings = [
                "ID", "SKU", "PRODUCT",
                "TYPE", "QUANTITY", "NOTE", "DATE"
            ]

            for column, heading in zip(columns, headings):
                tree.heading(column, text=heading)
                tree.column(column, width=110, anchor="center")

            for record in history:
                tree.insert(
                    "",
                    "end",
                    values=(
                        record["id"],
                        record["sku"],
                        record["name"],
                        record["movement_type"],
                        record["quantity"],
                        record["note"] or "",
                        str(record["created_at"])
                    )
                )

            tree.pack(fill="both", expand=True)

        except Exception as error:
            messagebox.showerror("History Error", str(error))

    def change_password(self):
        old_password = simpledialog.askstring(
            "Change Password",
            "Enter current password:",
            parent=self.root,
            show="*"
        )

        if old_password is None:
            return

        user = db.login(self.current_user["username"], old_password)

        if not user:
            messagebox.showerror(
                "Password Error",
                "Current password is incorrect."
            )
            return

        new_password = simpledialog.askstring(
            "Change Password",
            "Enter new password (at least 8 characters):",
            parent=self.root,
            show="*"
        )

        if new_password is None:
            return

        if len(new_password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 8 characters."
            )
            return

        confirm = simpledialog.askstring(
            "Confirm Password",
            "Re-enter your new password:",
            parent=self.root,
            show="*"
        )

        if new_password != confirm:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )
            return

        try:
            db.change_password(
                self.current_user["username"],
                new_password
            )

            messagebox.showinfo(
                "Success",
                "Password changed successfully."
            )

        except Exception as error:
            messagebox.showerror("Password Error", str(error))

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.current_user = None
            self.show_login()

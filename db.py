
import mysql.connector
import hashlib
import secrets

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="inventory_db",
        port=3306
    )

def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()
    return salt, hashed

def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            sku VARCHAR(50) NOT NULL UNIQUE,
            name VARCHAR(150) NOT NULL,
            category VARCHAR(100),
            price DECIMAL(10,2) NOT NULL DEFAULT 0,
            quantity INT NOT NULL DEFAULT 0,
            reorder_level INT NOT NULL DEFAULT 5,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_movements (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT NOT NULL,
            movement_type ENUM('IN', 'OUT') NOT NULL,
            quantity INT NOT NULL,
            note VARCHAR(255),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
            ON DELETE RESTRICT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password_hash VARCHAR(64) NOT NULL,
            salt VARCHAR(32) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    admin = cursor.fetchone()

    if not admin:
        salt, hashed = hash_password("Admin@12345")
        cursor.execute(
            """
            INSERT INTO users (username, password_hash, salt, role)
            VALUES (%s, %s, %s, 'admin')
            """,
            ("admin", hashed, salt)
        )

    conn.commit()
    cursor.close()
    conn.close()

def login(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE username = %s",
        (username,)
    )
    user = cursor.fetchone()

    cursor.close()
    conn.close()

    if not user:
        return None

    salt, hashed = hash_password(password, user["salt"])

    if secrets.compare_digest(hashed, user["password_hash"]):
        return user

    return None

def change_password(username, new_password):
    salt, hashed = hash_password(new_password)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE users
        SET password_hash = %s, salt = %s
        WHERE username = %s
        """,
        (hashed, salt, username)
    )

    conn.commit()
    cursor.close()
    conn.close()

def get_products(search=""):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT * FROM products
        WHERE sku LIKE %s OR name LIKE %s
        ORDER BY id DESC
        """,
        (f"%{search}%", f"%{search}%")
    )

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def add_product(sku, name, category, price, quantity, reorder_level):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO products
        (sku, name, category, price, quantity, reorder_level)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (sku, name, category, price, quantity, reorder_level)
    )

    product_id = cursor.lastrowid

    if quantity > 0:
        cursor.execute(
            """
            INSERT INTO stock_movements
            (product_id, movement_type, quantity, note)
            VALUES (%s, 'IN', %s, 'Initial stock')
            """,
            (product_id, quantity)
        )

    conn.commit()
    cursor.close()
    conn.close()

def update_product(product_id, sku, name, category, price, reorder_level):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE products
        SET sku = %s, name = %s, category = %s,
            price = %s, reorder_level = %s
        WHERE id = %s
        """,
        (sku, name, category, price, reorder_level, product_id)
    )

    conn.commit()
    cursor.close()
    conn.close()

def delete_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM products WHERE id = %s",
        (product_id,)
    )

    conn.commit()
    cursor.close()
    conn.close()

def adjust_stock(product_id, movement_type, amount, note=""):
    if amount <= 0:
        raise ValueError("Quantity must be greater than zero.")

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "SELECT quantity FROM products WHERE id = %s FOR UPDATE",
            (product_id,)
        )
        product = cursor.fetchone()

        if not product:
            raise ValueError("Product not found.")

        current_quantity = product[0]

        if movement_type == "OUT" and amount > current_quantity:
            raise ValueError("Not enough stock available.")

        if movement_type == "IN":
            new_quantity = current_quantity + amount
        else:
            new_quantity = current_quantity - amount

        cursor.execute(
            "UPDATE products SET quantity = %s WHERE id = %s",
            (new_quantity, product_id)
        )

        cursor.execute(
            """
            INSERT INTO stock_movements
            (product_id, movement_type, quantity, note)
            VALUES (%s, %s, %s, %s)
            """,
            (product_id, movement_type, amount, note)
        )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()

def get_summary():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            COUNT(*) AS total_products,
            COALESCE(SUM(quantity), 0) AS total_stock,
            COALESCE(SUM(quantity * price), 0) AS inventory_value,
            COALESCE(SUM(
                CASE WHEN quantity <= reorder_level THEN 1 ELSE 0 END
            ), 0) AS low_stock
        FROM products
    """)

    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def get_history():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            stock_movements.id,
            products.sku,
            products.name,
            stock_movements.movement_type,
            stock_movements.quantity,
            stock_movements.note,
            stock_movements.created_at
        FROM stock_movements
        JOIN products ON products.id = stock_movements.product_id
        ORDER BY stock_movements.id DESC
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

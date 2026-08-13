import sqlite3
import hashlib
import os


DATABASE_NAME = "gym.db"


# ============================================================
# Database Connection
# ============================================================

def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    return connection


# ============================================================
# Create Users Table
# ============================================================

def create_users_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            phone TEXT,
            status TEXT DEFAULT 'active'
        )
    """)

    connection.commit()
    connection.close()


# ============================================================
# Create Members Table
# ============================================================

def create_members_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            gender TEXT,
            date_joined TEXT NOT NULL,
            membership_start TEXT NOT NULL,
            membership_end TEXT NOT NULL,
            status TEXT DEFAULT 'active'
        )
    """)

    connection.commit()
    connection.close()


# ============================================================
# Create Attendance Table
# ============================================================

def create_attendance_table():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            check_in TEXT NOT NULL,
            check_out TEXT,
            status TEXT DEFAULT 'Present',
            UNIQUE(member_id, attendance_date)
        )
    """)

    connection.commit()
    connection.close()


# ============================================================
# Password Hashing
# ============================================================

def hash_password(password):

    salt = os.urandom(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        100000
    )

    return salt.hex() + ":" + password_hash.hex()


# ============================================================
# Verify Password
# ============================================================

def verify_password(password, stored_password):

    try:

        salt_hex, stored_hash_hex = stored_password.split(":")

        salt = bytes.fromhex(salt_hex)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            100000
        )

        return password_hash.hex() == stored_hash_hex

    except (ValueError, TypeError):

        return False


# ============================================================
# Create User
# ============================================================

def create_user(username, password, role, phone):

    connection = get_connection()
    cursor = connection.cursor()

    hashed_password = hash_password(password)

    try:

        cursor.execute("""
            INSERT INTO users
            (username, password, role, phone)
            VALUES (?, ?, ?, ?)
        """, (
            username,
            hashed_password,
            role,
            phone
        ))

        connection.commit()

        print("User created successfully!")

    except sqlite3.IntegrityError:

        print("Username already exists!")

    finally:

        connection.close()


# ============================================================
# DATABASE SETUP
# ============================================================
def create_employees_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            position TEXT NOT NULL,
            salary REAL DEFAULT 0,
            join_date TEXT NOT NULL,
            status TEXT DEFAULT 'active'
        )
    """)

    connection.commit()
    connection.close()

    print("Employees table is ready.")
def create_trainers_table():
    
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trainers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trainer_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            specialization TEXT NOT NULL,
            experience INTEGER DEFAULT 0,
            join_date TEXT NOT NULL,
            status TEXT DEFAULT 'active'
        )
    """)

    connection.commit()
    connection.close()

    print("Trainers table is ready.")
def create_equipment_table():
    
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER DEFAULT 0,
            condition TEXT DEFAULT 'Good',
            status TEXT DEFAULT 'Available'
        )
    """)

    connection.commit()
    connection.close()

    print("Equipment table is ready.")
def create_payments_table():
    
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payment_id TEXT UNIQUE NOT NULL,
            member_id TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_type TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            status TEXT DEFAULT 'Paid'
        )
    """)

    connection.commit()
    connection.close()

    print("Payments table is ready.")
def setup_database():
    
    create_users_table()
    create_members_table()
    create_attendance_table()
    create_employees_table()
    create_trainers_table()
    create_equipment_table()
    create_payments_table()

    print("All database tables are ready.")
# ============================================================
# RUN DATABASE SETUP
# ============================================================

if __name__ == "__main__":

    setup_database()
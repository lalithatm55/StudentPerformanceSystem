import sqlite3

connection = sqlite3.connect("database.db")

cursor = connection.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    department TEXT,
    semester INTEGER,
    attendance REAL DEFAULT 0
)
""")

# Create marks table
cursor.execute("""
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT NOT NULL,
    marks REAL NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id)
)
""")

# Add demo users
users = [
    ("admin", "admin123", "admin"),
    ("faculty", "faculty123", "faculty"),
    ("student", "student123", "student")
]

for user in users:
    try:
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            user
        )
    except sqlite3.IntegrityError:
        pass

# Add demo students
students = [
    ("Rahul", "rahul@example.com", "AI & DS", 6, 92),
    ("Priya", "priya@example.com", "AI & DS", 6, 85),
    ("Arun", "arun@example.com", "AI & DS", 6, 78)
]

for student in students:
    cursor.execute("""
        INSERT INTO students
        (name, email, department, semester, attendance)
        VALUES (?, ?, ?, ?, ?)
    """, student)

connection.commit()
connection.close()

print("Database created successfully!")
print("Demo users added successfully!")
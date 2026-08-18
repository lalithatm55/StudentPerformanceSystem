import sqlite3

connection = sqlite3.connect("database.db")

# Add student_id column to users table
try:
    connection.execute(
        "ALTER TABLE users ADD COLUMN student_id INTEGER"
    )
    print("student_id column added successfully.")
except sqlite3.OperationalError:
    print("student_id column already exists.")

# Connect the existing student login
# to the first student in the students table
connection.execute(
    """
    UPDATE users
    SET student_id = (
        SELECT id
        FROM students
        ORDER BY id
        LIMIT 1
    )
    WHERE role = 'student'
    """
)

connection.commit()

print("Student login connected successfully.")

connection.close()
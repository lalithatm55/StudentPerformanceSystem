import sqlite3

# Connect to the existing database
connection = sqlite3.connect("database.db")
connection.row_factory = sqlite3.Row

print("\n===== STUDENT LOGIN SETUP =====\n")

# Get all students
students = connection.execute(
    """
    SELECT id, name, email
    FROM students
    ORDER BY id
    """
).fetchall()

if not students:
    print("No students found in the database.")
    print("Please add students first.")
    connection.close()
    exit()

print("Students found:\n")

for student in students:
    print(
        "ID:",
        student["id"],
        "| Name:",
        student["name"],
        "| Email:",
        student["email"]
    )

print("\nCreating student login accounts...\n")


# ==========================================
# CREATE LOGIN FOR EACH STUDENT
# ==========================================

for student in students:

    student_id = student["id"]
    student_name = student["name"]

    # Create username from student's name
    username = student_name.lower().replace(" ", "")

    # Simple password
    password = username + "123"

    # Check whether login already exists
    existing_user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE username = ?
        """,
        (username,)
    ).fetchone()

    if existing_user:

        # Update existing student's login
        connection.execute(
            """
            UPDATE users
            SET password = ?,
                role = 'student',
                student_id = ?
            WHERE username = ?
            """,
            (
                password,
                student_id,
                username
            )
        )

        print(
            "Updated:",
            username,
            "| Password:",
            password,
            "| Student ID:",
            student_id
        )

    else:

        # Create new student login
        connection.execute(
            """
            INSERT INTO users
            (username, password, role, student_id)
            VALUES (?, ?, 'student', ?)
            """,
            (
                username,
                password,
                student_id
            )
        )

        print(
            "Created:",
            username,
            "| Password:",
            password,
            "| Student ID:",
            student_id
        )


# Save changes
connection.commit()


# ==========================================
# DISPLAY FINAL STUDENT LOGINS
# ==========================================

print("\n===== STUDENT LOGIN DETAILS =====\n")

student_users = connection.execute(
    """
    SELECT
        users.id,
        users.username,
        users.password,
        users.role,
        users.student_id,
        students.name AS student_name
    FROM users
    LEFT JOIN students
    ON users.student_id = students.id
    WHERE users.role = 'student'
    ORDER BY users.id
    """
).fetchall()


for user in student_users:

    print(
        "Username:",
        user["username"],
        "| Password:",
        user["password"],
        "| Student:",
        user["student_name"],
        "| Student ID:",
        user["student_id"]
    )


connection.close()

print("\n===== SETUP COMPLETED SUCCESSFULLY =====")
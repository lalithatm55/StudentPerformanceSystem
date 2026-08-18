from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)

app.secret_key = "student-performance-secret-key"


# ==============================
# DATABASE CONNECTION
# ==============================

def get_database():
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    return connection


# ==============================
# LOGIN
# ==============================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        role = request.form.get("role", "").strip().lower()

        print("LOGIN ATTEMPT:")
        print("Username:", username)
        print("Password:", password)
        print("Role:", role)

        connection = get_database()

        user = connection.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            AND password = ?
            AND role = ?
            """,
            (username, password, role)
        ).fetchone()

        connection.close()

        print("DATABASE RESULT:", user)

        if user:

            # ADMIN LOGIN
            if role == "admin":

                session["username"] = username
                session["role"] = "admin"

                return redirect(url_for("admin_dashboard"))

            # FACULTY LOGIN
            elif role == "faculty":

                session["username"] = username
                session["role"] = "faculty"

                return redirect(url_for("faculty_dashboard"))

            # STUDENT LOGIN
            elif role == "student":

                session["username"] = username
                session["role"] = "student"

                # Get student_id from users table
                session["student_id"] = user["student_id"]

                return redirect(url_for("student_dashboard"))

        return """
        <h2>Invalid Login</h2>
        <p>Please check username, password and role.</p>
        <a href="/">Try Again</a>
        """

    return render_template("login.html")


# ==============================
# ADMIN DASHBOARD
# ==============================
@app.route("/admin")
def admin_dashboard():

    search = request.args.get("search", "").strip()

    connection = get_database()

    if search:

        students = connection.execute(
            """
            SELECT *
            FROM students
            WHERE name LIKE ?
            ORDER BY name
            """,
            ("%" + search + "%",)
        ).fetchall()

        marks = connection.execute(
            """
            SELECT
                marks.id,
                students.name AS student_name,
                marks.subject,
                marks.marks
            FROM marks
            JOIN students
            ON marks.student_id = students.id
            WHERE students.name LIKE ?
            ORDER BY students.name
            """,
            ("%" + search + "%",)
        ).fetchall()

    else:

        students = connection.execute(
            """
            SELECT *
            FROM students
            ORDER BY name
            """
        ).fetchall()

        marks = connection.execute(
            """
            SELECT
                marks.id,
                students.name AS student_name,
                marks.subject,
                marks.marks
            FROM marks
            JOIN students
            ON marks.student_id = students.id
            ORDER BY students.name
            """
        ).fetchall()

    total_students = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    average_attendance = connection.execute(
        "SELECT AVG(attendance) FROM students"
    ).fetchone()[0]

    average_marks = connection.execute(
        "SELECT AVG(marks) FROM marks"
    ).fetchone()[0]

    connection.close()

    if average_attendance is None:
        average_attendance = 0

    if average_marks is None:
        average_marks = 0

    return render_template(
        "admin_dashboard.html",
        students=students,
        marks=marks,
        total_students=total_students,
        average_attendance=round(average_attendance, 2),
        average_marks=round(average_marks, 2),
        search=search
    )


# ==============================
# ADD STUDENT
# ==============================

@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        semester = request.form["semester"]
        attendance = request.form["attendance"]

        connection = get_database()

        connection.execute(
            """
            INSERT INTO students
            (name, email, department, semester, attendance)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                name,
                email,
                department,
                semester,
                attendance
            )
        )

        connection.commit()
        connection.close()

        return redirect(url_for("admin_dashboard"))

    return render_template("add_student.html")


# ==============================
# EDIT STUDENT
# ==============================

@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):

    connection = get_database()

    student = connection.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        department = request.form["department"]
        semester = request.form["semester"]
        attendance = request.form["attendance"]

        connection.execute(
            """
            UPDATE students
            SET name = ?,
                email = ?,
                department = ?,
                semester = ?,
                attendance = ?
            WHERE id = ?
            """,
            (
                name,
                email,
                department,
                semester,
                attendance,
                student_id
            )
        )

        connection.commit()
        connection.close()

        return redirect(url_for("admin_dashboard"))

    connection.close()

    return render_template(
        "edit_student.html",
        student=student
    )


# ==============================
# DELETE STUDENT
# ==============================

@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):

    connection = get_database()

    connection.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("admin_dashboard"))


# ==============================
# ADD MARKS
# ==============================

@app.route("/add_marks", methods=["GET", "POST"])
def add_marks():

    connection = get_database()

    students = connection.execute(
        "SELECT * FROM students ORDER BY name"
    ).fetchall()

    if request.method == "POST":

        student_id = request.form["student_id"]
        subject = request.form["subject"]
        marks = request.form["marks"]

        connection.execute(
            """
            INSERT INTO marks
            (student_id, subject, marks)
            VALUES (?, ?, ?)
            """,
            (
                student_id,
                subject,
                marks
            )
        )

        connection.commit()
        connection.close()

        return redirect(url_for("admin_dashboard"))

    connection.close()

    return render_template(
        "add_marks.html",
        students=students
    )


# ==============================
# FACULTY DASHBOARD
# ==============================

@app.route("/faculty")
def faculty_dashboard():

    search = request.args.get("search", "").strip()

    connection = get_database()

    if search:

        students = connection.execute(
            """
            SELECT *
            FROM students
            WHERE name LIKE ?
            ORDER BY name
            """,
            ("%" + search + "%",)
        ).fetchall()

        marks = connection.execute(
            """
            SELECT
                marks.id,
                students.name AS student_name,
                marks.subject,
                marks.marks
            FROM marks
            JOIN students
            ON marks.student_id = students.id
            WHERE students.name LIKE ?
            ORDER BY students.name
            """,
            ("%" + search + "%",)
        ).fetchall()

    else:

        students = connection.execute(
            """
            SELECT *
            FROM students
            ORDER BY name
            """
        ).fetchall()

        marks = connection.execute(
            """
            SELECT
                marks.id,
                students.name AS student_name,
                marks.subject,
                marks.marks
            FROM marks
            JOIN students
            ON marks.student_id = students.id
            ORDER BY students.name
            """
        ).fetchall()

    connection.close()

    return render_template(
        "faculty_dashboard.html",
        students=students,
        marks=marks,
        search=search
    )


# ==============================
# STUDENT DASHBOARD
# ==============================

@app.route("/student")
def student_dashboard():

    # Make sure student is logged in
    if "student_id" not in session:
        return redirect(url_for("login"))

    student_id = session["student_id"]

    connection = get_database()

    # Get ONLY the logged-in student's information
    student = connection.execute(
        """
        SELECT *
        FROM students
        WHERE id = ?
        """,
        (student_id,)
    ).fetchone()

    if student:

        student_name = student["name"]

        # Attendance
        attendance = student["attendance"]

        # Get individual subject marks
        marks = connection.execute(
            """
            SELECT
                subject,
                marks
            FROM marks
            WHERE student_id = ?
            ORDER BY subject
            """,
            (student_id,)
        ).fetchall()

        # Calculate average marks
        average_marks = connection.execute(
            """
            SELECT AVG(marks)
            FROM marks
            WHERE student_id = ?
            """,
            (student_id,)
        ).fetchone()[0]

        if average_marks is None:
            average_marks = 0
        else:
            average_marks = round(average_marks, 2)

        # Calculate performance
        if average_marks >= 85:

            performance = "Excellent"

        elif average_marks >= 70:

            performance = "Good"

        elif average_marks >= 50:

            performance = "Average"

        else:

            performance = "Needs Improvement"

    else:

        student_name = "Student"
        attendance = 0
        average_marks = 0
        performance = "Not Available"
        marks = []

    connection.close()

    return render_template(
        "student_dashboard.html",
        student_name=student_name,
        average_marks=average_marks,
        attendance=attendance,
        performance=performance,
        marks=marks
    )


# ==============================
# CHECK USERS
# ==============================

@app.route("/check_users")
def check_users():

    connection = get_database()

    users = connection.execute(
        "SELECT * FROM users"
    ).fetchall()

    connection.close()

    return "<br>".join(
        [str(dict(user)) for user in users]
    )


# ==============================
# LOGOUT
# ==============================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ==============================
# REPORTS
# ==============================

@app.route("/reports")
def reports():

    connection = get_database()

    total_students = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    average_attendance = connection.execute(
        "SELECT AVG(attendance) FROM students"
    ).fetchone()[0]

    average_marks = connection.execute(
        "SELECT AVG(marks) FROM marks"
    ).fetchone()[0]

    total_marks = connection.execute(
        "SELECT COUNT(*) FROM marks"
    ).fetchone()[0]

    connection.close()

    if average_attendance is None:
        average_attendance = 0

    if average_marks is None:
        average_marks = 0

    return render_template(
        "reports.html",
        total_students=total_students,
        average_attendance=round(average_attendance, 2),
        average_marks=round(average_marks, 2),
        total_marks=total_marks
    )


# ==============================
# RUN APPLICATION
# ==============================

if __name__ == "__main__":
    app.run(debug=True)
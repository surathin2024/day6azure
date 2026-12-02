import os
import psycopg
from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Student Registration</title>
  </head>
  <body>
    <h1>Student Registration - Version 2</h1>
    <form method="post">
      <p>
        <input name="name" placeholder="Student name" maxlength="100" required>
      </p>
      <p>
        <input name="email" type="email" placeholder="Email" maxlength="200" required>
      </p>
      <p>
        <input name="course" placeholder="Course" maxlength="100" required>
      </p>
      <p>
        <input name="age" type="number" placeholder="Age" min="5" max="100" required>
      </p>
      <p>
        <input name="city" placeholder="City" maxlength="100" required>
      </p>
      <p>
        <input name="phone" placeholder="Phone number" maxlength="20" required>
      </p>
      <button type="submit">Save Student</button>
    </form>

    <h2>Registered Students</h2>
    <table border="1" cellpadding="8">
      <tr>
        <th>Name</th>
        <th>Email</th>
        <th>Course</th>
        <th>Age</th>
        <th>City</th>
        <th>Phone</th>
      </tr>
      {% for student in students %}
      <tr>
        <td>{{ student[0] }}</td>
        <td>{{ student[1] }}</td>
        <td>{{ student[2] }}</td>
        <td>{{ student[3] or '-' }}</td>
        <td>{{ student[4] or '-' }}</td>
        <td>{{ student[5] or '-' }}</td>
      </tr>
      {% endfor %}
    </table>
  </body>
</html>
"""

def connect_db():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        port=5432,
        sslmode="require",
        connect_timeout=10,
    )

@app.route("/", methods=["GET", "POST"])
def home():
    with connect_db() as conn:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(200) NOT NULL,
                    course VARCHAR(100) NOT NULL,
                    age INT,
                    city VARCHAR(100),
                    phone VARCHAR(20)
                )
            """)
            # Automatically add new columns to your existing table without losing old rows
            cursor.execute("ALTER TABLE students ADD COLUMN IF NOT EXISTS age INT")
            cursor.execute("ALTER TABLE students ADD COLUMN IF NOT EXISTS city VARCHAR(100)")
            cursor.execute("ALTER TABLE students ADD COLUMN IF NOT EXISTS phone VARCHAR(20)")

            if request.method == "POST":
                name = request.form.get("name", "").strip()
                email = request.form.get("email", "").strip()
                course = request.form.get("course", "").strip()
                age_raw = request.form.get("age", "").strip()
                city = request.form.get("city", "").strip()
                phone = request.form.get("phone", "").strip()

                if not all((name, email, course, age_raw, city, phone)):
                    return "Please complete all fields.", 400

                if (
                    len(name) > 100
                    or len(email) > 200
                    or len(course) > 100
                    or len(city) > 100
                    or len(phone) > 20
                ):
                    return "One or more values are too long.", 400

                try:
                    age = int(age_raw)
                    if not (5 <= age <= 100):
                        return "Age must be between 5 and 100.", 400
                except ValueError:
                    return "Age must be a valid number.", 400

                cursor.execute(
                    """
                    INSERT INTO students (name, email, course, age, city, phone)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (name, email, course, age, city, phone),
                )
            else:
                cursor.execute(
                    """
                    SELECT name, email, course, age, city, phone
                    FROM students
                    ORDER BY id DESC
                    """
                )
                students = cursor.fetchall()

    if request.method == "POST":
        return redirect(url_for("home"))

    return render_template_string(PAGE, students=students)

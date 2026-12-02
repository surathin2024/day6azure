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
    <h1>Student Registration - Version 1</h1>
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
      <button type="submit">Save Student</button>
    </form>

    <h2>Registered Students</h2>
    <table border="1" cellpadding="8">
      <tr>
        <th>Name</th>
        <th>Email</th>
        <th>Course</th>
      </tr>
      {% for name, email, course in students %}
      <tr>
        <td>{{ name }}</td>
        <td>{{ email }}</td>
        <td>{{ course }}</td>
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
                    course VARCHAR(100) NOT NULL
                )
            """)

            if request.method == "POST":
                values = tuple(
                    request.form.get(field, "").strip()
                    for field in ("name", "email", "course")
                )
                if not all(values):
                    return "Please complete all fields.", 400
                if any(len(value) > limit for value, limit in zip(values, (100, 200, 100))):
                    return "One or more values are too long.", 400

                cursor.execute(
                    "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)",
                    values,
                )
            else:
                cursor.execute(
                    "SELECT name, email, course FROM students ORDER BY id DESC"
                )
                students = cursor.fetchall()

    if request.method == "POST":
        return redirect(url_for("home"))

    return render_template_string(PAGE, students=students)

if __name__ == "__main__":
    app.run(debug=True)

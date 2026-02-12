import sqlite3
from http.server import SimpleHTTPRequestHandler, HTTPServer
import urllib.parse

# Create database and table
conn = sqlite3.connect("students.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    department TEXT
)
""")
conn.commit()
conn.close()


class StudentHandler(SimpleHTTPRequestHandler):

    def do_GET(self):
        if self.path.startswith("/delete"):
            student_id = self.path.split("=")[-1]
            conn = sqlite3.connect("students.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
            conn.commit()
            conn.close()
            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()
            return

        # Show student list
        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()
        conn.close()

        html = """
        <html>
        <head><title>Student Management</title></head>
        <body>
        <h1>Student Management System</h1>

        <h2>Add Student</h2>
        <form method="POST" action="/add">
            Name: <input type="text" name="name" required><br><br>
            Age: <input type="number" name="age" required><br><br>
            Department: <input type="text" name="department" required><br><br>
            <button type="submit">Add</button>
        </form>

        <h2>Student List</h2>
        <table border="1">
        <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Age</th>
            <th>Department</th>
            <th>Action</th>
        </tr>
        """

        for student in students:
            html += f"""
            <tr>
                <td>{student[0]}</td>
                <td>{student[1]}</td>
                <td>{student[2]}</td>
                <td>{student[3]}</td>
                <td><a href="/delete?id={student[0]}">Delete</a></td>
            </tr>
            """

        html += "</table></body></html>"

        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(html.encode())

    def do_POST(self):
        if self.path == "/add":
            content_length = int(self.headers["Content-Length"])
            post_data = self.rfile.read(content_length)
            data = urllib.parse.parse_qs(post_data.decode())

            name = data["name"][0]
            age = data["age"][0]
            department = data["department"][0]

            conn = sqlite3.connect("students.db")
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO students (name, age, department) VALUES (?, ?, ?)",
                (name, age, department)
            )
            conn.commit()
            conn.close()

            self.send_response(302)
            self.send_header("Location", "/")
            self.end_headers()


# Run server
server = HTTPServer(("localhost", 8000), StudentHandler)
print("Server running at http://localhost:8000")
server.serve_forever()
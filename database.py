
import sqlite3
from datetime import date

DB_NAME = "attendance.db"


def connect_db():
    return sqlite3.connect(DB_NAME)


def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(roll_no, attendance_date)
        )
    """)

    conn.commit()
    conn.close()


# ADD STUDENT
def add_student(roll_no, name):
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO students VALUES (?, ?)",
            (roll_no, name)
        )
        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# GET ALL STUDENTS
def get_students():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT roll_no, name
        FROM students
        ORDER BY roll_no
    """)

    data = cursor.fetchall()
    conn.close()
    return data


# MARK ATTENDANCE
def mark_attendance(roll_no, status, attendance_date=None):
    if attendance_date is None:
        attendance_date = str(date.today())

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO attendance
        (roll_no, attendance_date, status)
        VALUES (?, ?, ?)

        ON CONFLICT(roll_no, attendance_date)
        DO UPDATE SET status = excluded.status
    """, (roll_no, attendance_date, status))

    conn.commit()
    conn.close()


# GET INDIVIDUAL STUDENT RECORDS
def get_student_records():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            s.roll_no,
            s.name,

            COUNT(a.id) AS total_classes,

            COALESCE(SUM(
                CASE WHEN a.status = 'Present'
                THEN 1 ELSE 0 END
            ), 0) AS present_classes,

            COALESCE(SUM(
                CASE WHEN a.status = 'Absent'
                THEN 1 ELSE 0 END
            ), 0) AS absent_classes

        FROM students s

        LEFT JOIN attendance a
        ON s.roll_no = a.roll_no

        GROUP BY s.roll_no, s.name

        ORDER BY s.roll_no
    """)

    records = cursor.fetchall()
    conn.close()

    return records


# GET TODAY'S ATTENDANCE
def get_today_attendance():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT roll_no, status
        FROM attendance
        WHERE attendance_date = ?
    """, (str(date.today()),))

    records = cursor.fetchall()
    conn.close()

    return records


import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date

from database import (
    create_tables,
    add_student,
    get_students,
    mark_attendance,
    get_student_records,
    get_today_attendance
)


# ================= DATABASE =================

create_tables()

today = str(date.today())


# ================= MAIN WINDOW =================

root = tk.Tk()
root.title("Smart Attendance Analyzer")
root.geometry("1250x720")
root.minsize(1050, 600)
root.configure(bg="#F1F5F9")


# ================= HEADER =================

header = tk.Frame(root, bg="#172554", pady=20)
header.pack(fill="x")

tk.Label(
    header,
    text="SMART ATTENDANCE ANALYZER",
    font=("Arial", 23, "bold"),
    bg="#172554",
    fg="white"
).pack()

tk.Label(
    root,
    text="Individual Student Attendance Management System",
    font=("Arial", 12),
    bg="#F1F5F9",
    fg="#475569"
).pack(pady=10)


# ================= DASHBOARD =================

dashboard = tk.Frame(root, bg="#F1F5F9")
dashboard.pack(fill="x", padx=20, pady=10)


def make_card(title, color):

    card = tk.Frame(
        dashboard,
        bg=color,
        padx=15,
        pady=12
    )

    card.pack(
        side="left",
        expand=True,
        fill="x",
        padx=7
    )

    tk.Label(
        card,
        text=title,
        bg=color,
        fg="white",
        font=("Arial", 11, "bold")
    ).pack()

    value = tk.Label(
        card,
        text="0",
        bg=color,
        fg="white",
        font=("Arial", 22, "bold")
    )

    value.pack()

    return value


total_value = make_card("Total Students", "#2563EB")
present_value = make_card("Present Today", "#16A34A")
absent_value = make_card("Absent Today", "#DC2626")
overall_value = make_card("Overall Attendance", "#7C3AED")


# ================= DATE =================

tk.Label(
    root,
    text=f"Today's Date: {today}",
    font=("Arial", 11, "bold"),
    bg="#F1F5F9",
    fg="#334155"
).pack(pady=5)


# ================= SEARCH =================

search_frame = tk.Frame(root, bg="#F1F5F9")
search_frame.pack(pady=10)

search_entry = tk.Entry(
    search_frame,
    font=("Arial", 12),
    width=30
)

search_entry.pack(side="left", padx=5)


# ================= STUDENT TABLE =================

table_frame = tk.Frame(root, bg="white")
table_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)

columns = (
    "Roll No",
    "Student Name",
    "Today's Status",
    "Total Classes",
    "Present Classes",
    "Absent Classes",
    "Attendance %",
    "Alert"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:

    tree.heading(col, text=col)

    tree.column(
        col,
        width=135,
        anchor="center"
    )

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")


# ================= DASHBOARD UPDATE =================

def update_dashboard(records):

    total = len(records)

    today_records = dict(get_today_attendance())

    present = sum(
        status == "Present"
        for status in today_records.values()
    )

    absent = sum(
        status == "Absent"
        for status in today_records.values()
    )

    total_classes = sum(row[2] for row in records)
    total_present = sum(row[3] for row in records)

    overall = (
        total_present / total_classes * 100
        if total_classes else 0
    )

    total_value.config(text=str(total))
    present_value.config(text=str(present))
    absent_value.config(text=str(absent))
    overall_value.config(text=f"{overall:.1f}%")


# ================= REFRESH RECORDS =================

def refresh_records(keyword=""):

    for item in tree.get_children():
        tree.delete(item)

    records = get_student_records()

    today_records = dict(get_today_attendance())

    for roll, name, total, present, absent in records:

        percentage = (
            present / total * 100
            if total else 0
        )

        if total == 0:
            alert = "No Record"

        elif percentage < 75:
            alert = "Low Attendance"

        else:
            alert = "Good"

        today_status = today_records.get(
            roll,
            "Not Marked"
        )

        if (
            keyword.lower() not in roll.lower()
            and keyword.lower() not in name.lower()
        ):
            continue

        tree.insert(
            "",
            "end",
            values=(
                roll,
                name,
                today_status,
                total,
                present,
                absent,
                f"{percentage:.2f}%",
                alert
            ),
            tags=(
                "low",
            ) if alert == "Low Attendance" else ()
        )

    tree.tag_configure(
        "low",
        background="#FEE2E2",
        foreground="#991B1B"
    )

    update_dashboard(records)


# ================= ADD STUDENT =================

def add_new_student():

    roll = simpledialog.askstring(
        "Add Student",
        "Enter Roll Number:",
        parent=root
    )

    if not roll or not roll.strip():
        return

    name = simpledialog.askstring(
        "Add Student",
        "Enter Student Name:",
        parent=root
    )

    if not name or not name.strip():
        return

    success = add_student(
        roll.strip(),
        name.strip()
    )

    if success:

        messagebox.showinfo(
            "Success",
            "Student Added Successfully!"
        )

        refresh_records()

    else:

        messagebox.showerror(
            "Error",
            "Roll Number Already Exists!"
        )


# ================= MARK ATTENDANCE =================

def attendance_action(status):

    selected = tree.selection()

    if not selected:

        messagebox.showwarning(
            "Warning",
            "Please select a student first!"
        )

        return

    values = tree.item(
        selected[0],
        "values"
    )

    roll = values[0]

    try:

        mark_attendance(roll, status)

        messagebox.showinfo(
            "Success",
            f"Attendance marked as {status}!"
        )

        refresh_records()

    except Exception as error:

        messagebox.showerror(
            "Error",
            str(error)
        )


# ================= SEARCH STUDENT =================

def search_student():

    keyword = search_entry.get().strip()

    refresh_records(keyword)


# ================= SHOW ALL STUDENTS =================

def show_all():

    search_entry.delete(0, tk.END)

    refresh_records()


# ================= MONTHLY GRAPH =================

def monthly_graph():

    try:

        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    except ImportError:

        messagebox.showerror(
            "Missing Library",
            "Install matplotlib using:\npython -m pip install matplotlib"
        )

        return

    import sqlite3

    month = simpledialog.askstring(
        "Monthly Graph",
        "Enter Month (YYYY-MM):",
        initialvalue=date.today().strftime("%Y-%m"),
        parent=root
    )

    if not month:
        return

    try:
        date.fromisoformat(month + "-01")

    except ValueError:

        messagebox.showerror(
            "Invalid Month",
            "Please enter month in YYYY-MM format."
        )

        return

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            attendance_date,
            SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END),
            SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END)
        FROM attendance
        WHERE attendance_date LIKE ?
        GROUP BY attendance_date
        ORDER BY attendance_date
    """, (month + "%",))

    records = cursor.fetchall()
    conn.close()

    if not records:

        messagebox.showinfo(
            "No Data",
            "No attendance records found!"
        )

        return

    days = [row[0][-2:] for row in records]
    present = [row[1] for row in records]
    absent = [row[2] for row in records]

    graph_window = tk.Toplevel(root)
    graph_window.title("Monthly Attendance Graph")
    graph_window.geometry("950x600")

    figure = Figure(figsize=(9, 5), dpi=100)
    ax = figure.add_subplot(111)

    x = list(range(len(days)))

    ax.bar(
        x,
        present,
        label="Present",
        color="#16A34A"
    )

    ax.bar(
        x,
        absent,
        bottom=present,
        label="Absent",
        color="#DC2626"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(days)

    ax.set_xlabel("Date")
    ax.set_ylabel("Number of Students")
    ax.set_title(f"Attendance Report - {month}")

    ax.legend()
    ax.grid(axis="y", alpha=0.2)

    figure.tight_layout()

    canvas = FigureCanvasTkAgg(
        figure,
        master=graph_window
    )

    canvas.draw()
    canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )


# ================= BUTTONS =================

button_frame = tk.Frame(root, bg="#F1F5F9")
button_frame.pack(pady=15)


def make_button(text, command, color):

    tk.Button(
        button_frame,
        text=text,
        command=command,
        bg=color,
        fg="white",
        font=("Arial", 10, "bold"),
        padx=12,
        pady=10,
        relief="flat",
        cursor="hand2"
    ).pack(side="left", padx=5)


make_button(
    "Add Student",
    add_new_student,
    "#2563EB"
)

make_button(
    "Mark Present",
    lambda: attendance_action("Present"),
    "#16A34A"
)

make_button(
    "Mark Absent",
    lambda: attendance_action("Absent"),
    "#DC2626"
)

make_button(
    "Search Student",
    search_student,
    "#7C3AED"
)

make_button(
    "Show All",
    show_all,
    "#475569"
)

make_button(
    "Monthly Graph",
    monthly_graph,
    "#0F766E"
)


# ================= START APPLICATION =================

refresh_records()

root.mainloop()

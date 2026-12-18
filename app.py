
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

conn = sqlite3.connect("students.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS students(
    roll INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    email TEXT
)
""")
conn.commit()

root = tk.Tk()
root.title("Student Management System")
root.geometry("850x550")
root.configure(bg="#eaf2f8")

tk.Label(root, text="STUDENT MANAGEMENT SYSTEM",
         font=("Arial", 20, "bold"),
         bg="#1f4e79", fg="white").pack(fill="x", pady=10)

frame = tk.Frame(root, bg="#eaf2f8")
frame.pack(pady=10)

tk.Label(frame, text="Roll No").grid(row=0, column=0)
tk.Label(frame, text="Name").grid(row=1, column=0)
tk.Label(frame, text="Course").grid(row=2, column=0)
tk.Label(frame, text="Email").grid(row=3, column=0)

roll = tk.Entry(frame)
name = tk.Entry(frame)
course = tk.Entry(frame)
email = tk.Entry(frame)

roll.grid(row=0, column=1, padx=10, pady=5)
name.grid(row=1, column=1, padx=10, pady=5)
course.grid(row=2, column=1, padx=10, pady=5)
email.grid(row=3, column=1, padx=10, pady=5)

table = ttk.Treeview(root,
    columns=("Roll", "Name", "Course", "Email"),
    show="headings")

for col in ("Roll", "Name", "Course", "Email"):
    table.heading(col, text=col)
    table.column(col, width=160)

table.pack(pady=10)

def show():
    table.delete(*table.get_children())
    cur.execute("SELECT * FROM students")
    for row in cur.fetchall():
        table.insert("", "end", values=row)

def add():
    try:
        cur.execute("INSERT INTO students VALUES(?,?,?,?)",
                    (int(roll.get()), name.get(),
                     course.get(), email.get()))
        conn.commit()
        show()
        messagebox.showinfo("Success", "Student added!")
    except ValueError:
        messagebox.showerror("Error", "Roll number must be numeric")
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Roll number already exists")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", str(e))

def search():
    table.delete(*table.get_children())
    cur.execute("SELECT * FROM students WHERE name LIKE ? OR CAST(roll AS TEXT) LIKE ?",
                ("%" + name.get() + "%", "%" + roll.get() + "%"))
    for row in cur.fetchall():
        table.insert("", "end", values=row)

def delete():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student first")
        return

    row = table.item(selected[0])["values"]
    cur.execute("DELETE FROM students WHERE roll=?", (row[0],))
    conn.commit()
    show()
    messagebox.showinfo("Success", "Student deleted!")

def update():
    selected = table.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a student first")
        return

    row = table.item(selected[0])["values"]

    try:
        cur.execute("UPDATE students SET name=?, course=?, email=? WHERE roll=?",
                    (name.get(), course.get(), email.get(), row[0]))
        conn.commit()
        show()
        messagebox.showinfo("Success", "Student updated!")
    except sqlite3.Error as e:
        messagebox.showerror("Database Error", str(e))

def fill():
    selected = table.selection()
    if selected:
        row = table.item(selected[0])["values"]
        roll.delete(0, tk.END)
        name.delete(0, tk.END)
        course.delete(0, tk.END)
        email.delete(0, tk.END)

        roll.insert(0, row[0])
        name.insert(0, row[1])
        course.insert(0, row[2])
        email.insert(0, row[3])

buttons = tk.Frame(root, bg="#eaf2f8")
buttons.pack(pady=10)

tk.Button(buttons, text="Add Student", command=add,
          bg="#27ae60", fg="white", width=14).grid(row=0, column=0, padx=5)

tk.Button(buttons, text="View All", command=show,
          width=14).grid(row=0, column=1, padx=5)

tk.Button(buttons, text="Search", command=search,
          bg="#2980b9", fg="white", width=14).grid(row=0, column=2, padx=5)

tk.Button(buttons, text="Select to Edit", command=fill,
          width=14).grid(row=0, column=3, padx=5)

tk.Button(buttons, text="Update", command=update,
          bg="#f39c12", width=14).grid(row=0, column=4, padx=5)

tk.Button(buttons, text="Delete", command=delete,
          bg="#e74c3c", fg="white", width=14).grid(row=0, column=5, padx=5)

show()
root.mainloop()

from datetime import date
import tkinter as tk
from unicodedata import name
from corecode import get_connection,add_task, update_task_status, get_task_by_id, get_tasks, delete_task, update_name, update_description, update_repetition, update_task_status,update_date, get_tasks_groups
from tkinter import ttk
from tkcalendar import DateEntry

# --- Main Window ---
root = tk.Tk()
root.title("To Do")
root.geometry("800x500")
root.configure(bg="#1e1e1e")

tk.Label(root, text="Task Due Date").pack(pady=5, padx=10)
date_entry_main = DateEntry(root, date_pattern='yyyy-mm-dd')
date_entry_main.set_date(date.today())
date_entry_main.pack()

def refresh_tasks():
    # limpar tabela
    for item in tree.get_children():
        tree.delete(item)

    # pegar dados do banco
    for task in get_tasks():
        task_id, name, description, status, creation_date, repetition, lastupdate, deleted, date = task
        deleted = bool(deleted)
        if not deleted and date == date_entry_main.get_date():
            tree.insert(
            "",
            "end",
            iid=str(task_id),
            values=(
                name,
                description,
                repetition,
                "✔️ Done" if status == 1 else "⏳ Pending"
            )
        )
    for task in get_tasks_groups():
        group_id, name, description, status, due_date, deleted = task
        deleted = bool(deleted)
        if not deleted and due_date == date_entry_main.get_date():
            tree.insert(
            "",
            "end",
            iid=f"group_{group_id}",
            values=(
                name,
                description,
                "Group",
                "✔️ Done" if status == 1 else "⏳ Pending"
            )
        )




label = tk.Label(root, text="To Do List", font=("Arial", 24, "bold"), bg="#1e1e1e", fg="#ffffff", pady=20)  
label.pack(pady=10)
btn_refresh = tk.Button(
    root, 
    text="⟳", 
    bg="#5dade2",
    fg="white",
    font=("Arial", 14),
    width=3,
    height=1,
    command=refresh_tasks)


btn_add = tk.Button(
    root,
    text="+",
    bg="#00ff66",
    fg="black",
    font=("Arial", 16, "bold"),
    width=3,
    height=1
)
btn_refresh.pack(side="right", padx=20, pady=10)
btn_add.pack(side="right", padx=10, pady=10)  

def count_future_tasks(group_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*) 
        FROM task_groups
        WHERE group_id = %s AND due_date >= CURDATE()
    """, (group_id,))

    count = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    return count

def ensure_future_tasks(name, descriptions, group_id):
    MIN_TASKS = 10

    future_count = count_future_tasks(group_id)

    if future_count < MIN_TASKS:
        missing = MIN_TASKS - future_count

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT MAX(due_date)
            FROM tasks
            WHERE group_id = %s
        """, (group_id,))

        last_date = cursor.fetchone()[0]

        if last_date is None:
            return  # nenhuma base ainda


def repetition_options():
    popup = tk.Toplevel(root)

    listbox = tk.Listbox(popup)
    options = ["daily", "weekly", "monthly", "yearly", "none"]

    for opt in options:
        listbox.insert(tk.END, opt)

    listbox.pack()

    def select():
        selected = listbox.get(listbox.curselection())
        print(selected)
        popup.destroy()

    tk.Button(popup, text="OK", command=select).pack()
def add_task_interface():
    popup = tk.Toplevel(root)
    popup.title("Add Task")
    popup.geometry("350x320")
    popup.configure(bg="#2f2f2f")

    # --- Task Name ---
    tk.Label(popup, text="Task Name").pack(pady=(30, 0), padx=10)
    entry_name = tk.Entry(popup)
    entry_name.pack(pady=5)

    # --- Description ---
    tk.Label(popup, text="Description").pack(pady=5, padx=10)
    entry_desc = tk.Entry(popup)
    entry_desc.pack(pady=5)

    # --- Repetition (Dropdown) ---
    tk.Label(popup, text="Repetition").pack(pady=5, padx=10)
    combo_repetition = ttk.Combobox(
        popup,
        values=["none", "daily", "weekly", "monthly"]
    )
    combo_repetition.pack(pady=5)
    combo_repetition.current(0)


    # --- Date Picker ---
    tk.Label(popup, text="Due Date").pack(pady=5, padx=10)
    date_entry = DateEntry(popup, date_pattern='yyyy-mm-dd')
    date_entry.set_date(date.today())
    date_entry.pack()




    # --- Submit ---
    def submit():
        name = entry_name.get()
        description = entry_desc.get()
        repetition = combo_repetition.get()
        date = date_entry.get_date()

        if not name:
            return 

        add_task(name, description, repetition, date)
        refresh_tasks()
        popup.destroy()

    tk.Button(popup, text="Add Task", command=submit).pack(pady=15)
btn_add.config(command=add_task_interface)



taskframe = tk.Frame(root, bg="#2f2f2f")
taskframe.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
tree = ttk.Treeview(taskframe, columns=("Name", "Description", "Repetition", "Status"), show="headings")
style = ttk.Style()
style.configure("Treeview", 
                background="#2f2f2f", 
                foreground="white", 
                fieldbackground="#2f2f2f")
style.configure("Treeview.Heading",
    background="gray",
    foreground="black",
    font=("Arial", 12, "bold")
)
style.map("Treeview",
    background=[("selected", "green")],
    foreground=[("selected", "white")]
)
style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
tree.heading("Name", text="Name")
tree.heading("Description", text="Description")
tree.heading("Repetition", text="Repetition")
tree.heading("Status", text="Status")
tree.column("Name", width=150)
tree.column("Description", width=250)
tree.column("Repetition", width=100)
tree.column("Status", width=100)
tree.pack(fill=tk.BOTH, expand=True)


def on_task_select(event):
    selected_item = tree.focus()

    if not selected_item:
        return
    task = get_task_by_id(int(selected_item))
    popup = tk.Toplevel(root)
    popup.title("Task Options")
    popup.geometry("300x300")
    popup.configure(bg="#2f2f2f")
    
    if not task:
        return
    id, name, description, status, creation_date, repetition, lastupdate, deleted, date = task
    status = bool(status)


    label = tk.Label(popup, text=f"Task:", font=("Arial", 10, "bold"), bg="#2f2f2f", fg="white")
    label.grid(row=0, column=0, pady=(20, 10), padx=10, sticky="w")
    entry_name = ttk.Entry(popup)
    entry_name.grid(row=0, column=1, pady=(20, 10), padx=10, sticky="w")
    entry_name.insert(0, name)

    label = tk.Label(popup, text="Description", font=("Arial", 10, "bold"), bg="#2f2f2f", fg="white")
    label.grid(row=1, column=0, pady=10, padx=10, sticky="w")
    entry_desc = ttk.Entry(popup)
    entry_desc.grid(row=1, column=1, pady=5, padx=10, sticky="w")
    entry_desc.insert(0, description)

    label_status = tk.Label(popup, text="Status", font=("Arial", 10, "bold"), bg="#2f2f2f", fg="white")
    label_status.grid(row=3, column=0, pady=10, padx=10, sticky="w")
    combo_status = ttk.Combobox(popup, values=["⏳ Pending", "✔️ Done"])
    combo_status.grid(row=3, column=1, pady=5, padx=10, sticky="w")
    combo_status.current(0 if status == 0 else 1)

        # --- Date Picker ---
    label_date = tk.Label(popup, text="Due Date", font=("Arial", 10, "bold"), bg="#2f2f2f", fg="white")
    label_date.grid(row=4, column=0, pady=10, padx=10, sticky="w")
    date_entry = DateEntry(popup, date_pattern='yyyy-mm-dd')
    date_entry.set_date(date)
    date_entry.grid(row=4, column=1, pady=5, padx=10, sticky="w")

    def submit():
        update_name(id, entry_name.get())
        update_description(id, entry_desc.get())
        update_repetition(id, combo_repetition.get())
        update_date(id, date_entry.get_date())
        if combo_status.get() == "✔️ Done" and status == 0:
            update_task_status(id, 1)
        elif combo_status.get() == "⏳ Pending" and status == 1:
            update_task_status(id, 0)
        refresh_tasks()
        popup.destroy()

    label_repetition = tk.Label(popup, text="Repetition", font=("Arial", 10, "bold"), bg="#2f2f2f", fg="white")
    label_repetition.grid(row=2, column=0, pady=10, padx=10, sticky="w")
    combo_repetition = ttk.Combobox(popup, values=["none", "daily", "weekly", "monthly"])
    combo_repetition.grid(row=2, column=1, pady=5, padx=10, sticky="w")
    combo_repetition.insert(0, repetition) if repetition is not None else combo_repetition.insert(0, "none")


    bnt_submit = tk.Button(popup, 
    text="✔",
    bg="#00ff66",
    fg="black",
    font=("Arial", 16, "bold"),
    width=3,    
    height=1, 
    command=submit)
    bnt_submit.grid(row=5, column=0, columnspan=2, pady=15)

    def btn_delete_task(task_id):
        delete_task(task_id)
        refresh_tasks()
        popup.destroy()
    bnt_delete = tk.Button(popup, 
    text="❌",
    bg="#ff0000",
    fg="black",
    font=("Arial", 16, "bold"),
    width=3,    
    height=1, 
    command=lambda: btn_delete_task(id))
    bnt_delete.grid(row=5, column=1, columnspan=2, pady=15)








refresh_tasks()
tree.bind("<<TreeviewSelect>>", on_task_select)
root.mainloop()
from datetime import date, timedelta

import mysql.connector

def get_connection():
    return mysql.connector.connect(
    host="127.0.0.1",
    user="root",
    password="admin",
    database="todo2",
    port=3306
)




def get_tasks_groups():
    connection = get_connection()
    cursor = connection.cursor()
    sql = "SELECT * FROM task_groups WHERE deleted = 0"
    cursor.execute(sql)
    groups = cursor.fetchall()
    cursor.close()
    connection.close()
    return groups

def add_task(name,description,repetition,date):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "INSERT INTO tasks (name, description, repetition, date) VALUES (%s, %s, %s, %s)"
    values = (name, description, repetition, date)
    cursor.execute(sql, values)
    connection.commit()
    cursor.close()
    connection.close()

def get_tasks():
    connection = get_connection()
    cursor = connection.cursor()
    sql = "SELECT id, name, description, status, creation_date, repetition, lastupdate, deleted, date FROM tasks"
    cursor.execute(sql)
    tasks = cursor.fetchall()
    cursor.close()
    connection.close()
    return tasks

def calculate_next_date(current_date, repetition):
    if repetition == 'daily':
        return current_date + timedelta(days=1)
    elif repetition == 'weekly':
        return current_date + timedelta(days=7)
    elif repetition == 'monthly':
        return current_date + timedelta(days=30)
    elif repetition == 'yearly':
        return current_date + timedelta(days=365)
    else:
        return current_date

def get_task_by_id(task_id):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "SELECT id, name, description, status, creation_date, repetition, lastupdate, deleted, date FROM tasks WHERE id = %s"
    cursor.execute(sql, (task_id,))
    task = cursor.fetchone()
    cursor.close()
    connection.close()
    return task



def show_task_by_id(task_id):
    task = get_task_by_id(task_id)
    if task:
        print(f"Task ID: {task[0]}")
        print(f"Name: {task[1]}")
        print(f"Description: {task[2]}")
        print(f"Status: {task[3]}")
        print(f"Creation Date: {task[4]}")
        print(f"Repetition: {task[5]}")
        print(f"Last Updated: {task[6]}")
    else:
        print(f"No task found with ID {task_id}")

def update_task_status(task_id, new_status):
    task = get_task_by_id(task_id)
    if not task:
        print(f"No task found with ID {task_id}")
        return
    
    connection = get_connection()
    cursor = connection.cursor()
    
    sql = "UPDATE tasks SET status = %s, lastupdate = NOW() WHERE id = %s"
    values = (new_status, task_id)
    cursor.execute(sql, values)
    
    connection.commit()
    cursor.close()
    connection.close()
    
    # If marking as done and has repetition, create next task
    if new_status == 1 and task[5] != 'none':
        next_date = calculate_next_date(task[8], task[5])
        add_task(task[1], task[2], task[5], next_date)
    
    print(f"Task {task_id} status updated to {new_status}")


def delete_task(task_id):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "UPDATE tasks SET deleted = 1, lastupdate = NOW() WHERE id = %s"
    cursor.execute(sql, (task_id,))
    connection.commit()
    cursor.close()
    connection.close()
    print(f"Task {task_id} deleted successfully")

def update_name(task_id, new_name):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "UPDATE tasks SET name = %s, lastupdate = NOW() WHERE id = %s"
    values = (new_name, task_id)
    cursor.execute(sql, values)
    connection.commit()
    cursor.close()
    connection.close()
    print(f"Task {task_id} name updated to {new_name}")

def update_description(task_id, new_description):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "UPDATE tasks SET description = %s, lastupdate = NOW() WHERE id = %s"
    values = (new_description, task_id)
    cursor.execute(sql, values)
    connection.commit()
    cursor.close()
    connection.close()
    print(f"Task {task_id} description updated to {new_description}")

def update_repetition(task_id, new_repetition):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "UPDATE tasks SET repetition = %s, lastupdate = NOW() WHERE id = %s"
    values = (new_repetition, task_id)
    cursor.execute(sql, values)
    connection.commit()
    cursor.close()
    connection.close()
    print(f"Task {task_id} repetition updated to {new_repetition}")

def update_date(task_id, new_date):
    connection = get_connection()
    cursor = connection.cursor()
    sql = "UPDATE tasks SET date = %s, lastupdate = NOW() WHERE id = %s"
    values = (new_date, task_id)
    cursor.execute(sql, values)
    connection.commit()
    cursor.close()
    connection.close()
    print(f"Task {task_id} date updated to {new_date}")
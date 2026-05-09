import csv
import hashlib
import os

USERS_FILE = "users.csv"
TASKS_FOLDER = "tasks"

# --- Utility Functions ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def user_exists(username):
    if not os.path.exists(USERS_FILE):
        return False
    with open(USERS_FILE, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0] == username:
                return True
    return False

def list_users():
    if not os.path.exists(USERS_FILE):
        print("No users registered yet.")
        return
    print("\nRegistered Users:")
    with open(USERS_FILE, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                print(f"- {row[0]}")

# --- Authentication ---
def register():
    username = input("Enter a username: ")
    if user_exists(username):
        print("Username already exists. Try again.")
        return None
    password = input("Enter a password: ")
    hashed = hash_password(password)
    with open(USERS_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([username, hashed])
    print("Registration successful!")
    list_users()  # Show users in console after registration
    return username

def login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    hashed = hash_password(password)
    if not os.path.exists(USERS_FILE):
        print("No users registered yet.")
        return None
    with open(USERS_FILE, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0] == username and row[1] == hashed:
                print("Login successful!")
                return username
    print("Invalid credentials.")
    return None

# --- Task Management ---
def get_task_file(username):
    if not os.path.exists(TASKS_FOLDER):
        os.makedirs(TASKS_FOLDER)
    return os.path.join(TASKS_FOLDER, f"{username}.csv")

def add_task(username):
    task_file = get_task_file(username)
    description = input("Enter task description: ")
    task_id = sum(1 for _ in open(task_file, "r")) + 1 if os.path.exists(task_file) else 1
    with open(task_file, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([task_id, description, "Pending"])
    print(f"Task {task_id} added successfully!")

def view_tasks(username):
    task_file = get_task_file(username)
    if not os.path.exists(task_file):
        print("No tasks found.")
        return
    with open(task_file, "r") as f:
        reader = csv.reader(f)
        print("\nYour Tasks:")
        for row in reader:
            if row:
                print(f"ID: {row[0]}, Desc: {row[1]}, Status: {row[2]}")

def mark_completed(username):
    task_file = get_task_file(username)
    if not os.path.exists(task_file):
        print("No tasks found.")
        return
    task_id = input("Enter task ID to mark as completed: ")
    tasks = []
    with open(task_file, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row:
                if row[0] == task_id:
                    row[2] = "Completed"
                tasks.append(row)
    with open(task_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(tasks)
    print("Task updated successfully!")

def delete_task(username):
    task_file = get_task_file(username)
    if not os.path.exists(task_file):
        print("No tasks found.")
        return
    task_id = input("Enter task ID to delete: ")
    tasks = []
    with open(task_file, "r") as f:
        reader = csv.reader(f)
        for row in reader:
            if row and row[0] != task_id:
                tasks.append(row)
    with open(task_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(tasks)
    print("Task deleted successfully!")

# --- Menu ---
def task_manager(username):
    while True:
        print("\n--- Task Manager ---")
        print("1. Add Task")
        print("2. View Tasks")
        print("3. Mark Task as Completed")
        print("4. Delete Task")
        print("5. Logout")
        choice = input("Enter choice: ")
        if choice == "1":
            add_task(username)
        elif choice == "2":
            view_tasks(username)
        elif choice == "3":
            mark_completed(username)
        elif choice == "4":
            delete_task(username)
        elif choice == "5":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Try again.")

# --- Main Program ---
def main():
    while True:
        print("\n--- Welcome to Task Manager ---")
        print("1. Register")
        print("2. Login")
        print("3. List Users")
        print("4. Exit")
        choice = input("Enter choice: ")
        if choice == "1":
            register()
        elif choice == "2":
            user = login()
            if user:
                task_manager(user)
        elif choice == "3":
            list_users()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()



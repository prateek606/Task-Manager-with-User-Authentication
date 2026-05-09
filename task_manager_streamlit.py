import streamlit as st
import csv
import hashlib
import os
import pandas as pd

USERS_FILE = "users.csv"
TASKS_FOLDER = "tasks"

# --- Utility Functions ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- User Management ---
class UserManager:
    def __init__(self, users_file=USERS_FILE):
        self.users_file = users_file

    def user_exists(self, username):
        if not os.path.exists(self.users_file):
            return False
        with open(self.users_file, "r") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0] == username:
                    return True
        return False

    def register(self, username, password):
        if self.user_exists(username):
            return False, "Username already exists."
        hashed = hash_password(password)
        with open(self.users_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([username, hashed])
        return True, "Registration successful!"

    def login(self, username, password):
        hashed = hash_password(password)
        if not os.path.exists(self.users_file):
            return False, "No users registered yet."
        with open(self.users_file, "r") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0] == username and row[1] == hashed:
                    return True, "Login successful!"
        return False, "Invalid credentials."

    def list_users(self):
        if not os.path.exists(self.users_file):
            return []
        with open(self.users_file, "r") as f:
            reader = csv.reader(f)
            return [row[0] for row in reader if row]

# --- Task Management ---
class TaskManager:
    def __init__(self, username, folder=TASKS_FOLDER):
        self.username = username
        self.folder = folder
        if not os.path.exists(folder):
            os.makedirs(folder)
        self.task_file = os.path.join(folder, f"{username}.csv")

    def load_tasks(self):
        if not os.path.exists(self.task_file):
            return pd.DataFrame(columns=["ID", "Description", "Status"])
        return pd.read_csv(self.task_file)

    def save_tasks(self, df):
        # Re-index IDs to keep them sequential
        df = df.reset_index(drop=True)
        df["ID"] = range(1, len(df) + 1)
        df.to_csv(self.task_file, index=False)

    def add_task(self, description):
        df = self.load_tasks()
        new_task = pd.DataFrame([[None, description, "Pending"]],
                                columns=["ID", "Description", "Status"])
        df = pd.concat([df, new_task], ignore_index=True)
        self.save_tasks(df)

    def mark_completed(self, task_id):
        df = self.load_tasks()
        if task_id in df["ID"].values:
            df.loc[df["ID"] == task_id, "Status"] = "Completed"
            self.save_tasks(df)

    def delete_task(self, task_id):
        df = self.load_tasks()
        df = df[df["ID"] != task_id]
        self.save_tasks(df)

# --- Streamlit UI ---
def main():
    st.title("📋 Task Manager with Authentication")

    user_manager = UserManager()

    if "logged_in_user" not in st.session_state:
        st.session_state.logged_in_user = None

    menu = st.sidebar.radio("Navigation", ["Register", "Login", "List Users", "Logout"])

    if menu == "Register":
        st.subheader("Register New User")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Register"):
            success, msg = user_manager.register(username, password)
            st.success(msg) if success else st.error(msg)

    elif menu == "Login":
        if st.session_state.logged_in_user:
            st.success(f"Already logged in as {st.session_state.logged_in_user}")
        else:
            st.subheader("Login")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.button("Login"):
                success, msg = user_manager.login(username, password)
                if success:
                    st.session_state.logged_in_user = username
                    st.success(msg)
                else:
                    st.error(msg)

    elif menu == "List Users":
        st.subheader("Registered Users")
        users = user_manager.list_users()
        if users:
            st.write(users)
        else:
            st.info("No users registered yet.")

    elif menu == "Logout":
        st.session_state.logged_in_user = None
        st.info("Logged out successfully.")

    # --- Task Manager Section ---
    if st.session_state.logged_in_user:
        username = st.session_state.logged_in_user
        task_manager = TaskManager(username)
        st.subheader(f"Welcome, {username}!")

        task_desc = st.text_input("Add a new task")
        if st.button("Add Task"):
            if task_desc.strip():
                task_manager.add_task(task_desc)
                st.success("Task added!")
            else:
                st.error("Task description cannot be empty.")

        df = task_manager.load_tasks()
        if not df.empty:
            st.write("Your Tasks:")
            st.dataframe(df)

            task_id_complete = st.number_input("Task ID to mark completed", min_value=1, step=1)
            if st.button("Mark Completed"):
                task_manager.mark_completed(task_id_complete)
                st.success("Task marked as completed!")

            task_id_delete = st.number_input("Task ID to delete", min_value=1, step=1)
            if st.button("Delete Task"):
                task_manager.delete_task(task_id_delete)
                st.success("Task deleted!")
        else:
            st.info("No tasks found.")

if __name__ == "__main__":
    main()


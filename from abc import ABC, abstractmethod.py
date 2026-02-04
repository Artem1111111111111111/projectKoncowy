from abc import ABC, abstractmethod
from datetime import datetime
import json
import os



class Task(ABC):
    def __init__(self, title, description, context, priority):
        self.title = title
        self.description = description
        self.context = context
        self.priority = priority
        self.completed = False

    def complete(self):
        self.completed = True

    @abstractmethod
    def info(self):
        pass


class SimpleTask(Task):
    def info(self):
        status = "Wykonana" if self.completed else "Niewykonana"
        return f"[Simple | {self.context}] {self.title} (Priorytet {self.priority}) - {status}"


class DeadlineTask(Task):
    def __init__(self, title, description, context, priority, deadline):
        super().__init__(title, description, context, priority)
        self.deadline = datetime.strptime(deadline, "%Y-%m-%d")

    def info(self):
        status = "Wykonana" if self.completed else "Niewykonana"
        return f"[Deadline | {self.context}] {self.title} do {self.deadline.date()} (Priorytet {self.priority}) - {status}"


class StudyTask(Task):
    def info(self):
        status = "Wykonana" if self.completed else "Niewykonana"
        return f"[Study | {self.context}] {self.title} (Priorytet {self.priority}) - {status}"


class HabitTask(Task):
    def __init__(self, title, description, context, priority):
        super().__init__(title, description, context, priority)
        self.times_done = 0

    def complete(self):
        self.times_done += 1

    def info(self):
        return f"[Habit | {self.context}] {self.title} (Priorytet {self.priority}) - Wykonano {self.times_done} razy"




class TaskManager:
    def __init__(self):
        self.tasks = []

    def add_task(self, task):
        self.tasks.append(task)
        print(f"Zadanie '{task.title}' zostało dodane.")

    def show_tasks(self):
        if not self.tasks:
            print("Lista zadań jest pusta.")
            return
        sorted_tasks = sorted(
            self.tasks,
            key=lambda x: (-x.priority, isinstance(x, DeadlineTask), getattr(x, "deadline", datetime.max))
        )
        for i, task in enumerate(sorted_tasks, 1):
            print(f"{i}. {task.info()}")

    def complete_task(self, number):
        if 0 < number <= len(self.tasks):
            self.tasks[number - 1].complete()
            print("Zadanie oznaczone jako wykonane.")
        else:
            print("Nieprawidłowy numer zadania.")

    def statistics(self):
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.completed)
        print(f"Łącznie zadań: {total}, Wykonanych: {completed}")


########

USERS_FILE = "users.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def register(users):
    print("\n=== Rejestracja ===")
    login = input("Login: ")
    if login in users:
        print("Użytkownik już istnieje.")
        return None

    password = input("Hasło: ")
    users[login] = {
        "password": password,
        "tasks": []
    }
    save_users(users)
    print("Rejestracja zakończona sukcesem.")
    return login


def login_user(users):
    print("\n=== Logowanie ===")
    login = input("Login: ")
    password = input("Hasło: ")

    if login in users and users[login]["password"] == password:
        print("Zalogowano pomyślnie.")
        return login
    else:
        print("Błędny login lub hasło.")
        return None



def save_tasks(manager, users, login):
    data = []
    for t in manager.tasks:
        task = {
            "type": t.__class__.__name__,
            "title": t.title,
            "description": t.description,
            "context": t.context,
            "priority": t.priority,
            "completed": t.completed
        }
        if isinstance(t, DeadlineTask):
            task["deadline"] = t.deadline.strftime("%Y-%m-%d")
        if isinstance(t, HabitTask):
            task["times_done"] = t.times_done
        data.append(task)

    users[login]["tasks"] = data
    save_users(users)


def load_tasks(manager, users, login):
    for t in users[login]["tasks"]:
        if t["type"] == "SimpleTask":
            task = SimpleTask(t["title"], t["description"], t["context"], t["priority"])
        elif t["type"] == "DeadlineTask":
            task = DeadlineTask(t["title"], t["description"], t["context"], t["priority"], t["deadline"])
        elif t["type"] == "StudyTask":
            task = StudyTask(t["title"], t["description"], t["context"], t["priority"])
        elif t["type"] == "HabitTask":
            task = HabitTask(t["title"], t["description"], t["context"], t["priority"])
            task.times_done = t.get("times_done", 0)
        else:
            continue

        task.completed = t["completed"]
        manager.tasks.append(task)



#menu
def input_priority():
    while True:
        p = input("Priorytet (1-5): ")
        if p.isdigit() and 1 <= int(p) <= 5:
            return int(p)
        print("Błąd! Wprowadź liczbę 1-5.")


def task_menu(manager, users, login):
    while True:
        print("\n=== MENEDŻER ZADAŃ ===")
        print("1. Dodaj zadanie")
        print("2. Pokaż zadania")
        print("3. Oznacz jako wykonane")
        print("4. Statystyka")
        print("5. Wyloguj")

        choice = input("Wybór: ")

        if choice == "1":
            print("Typ: 1.Simple 2.Deadline 3.Study 4.Habit")
            ttype = input("Wybór: ")
            title = input("Tytuł: ")
            desc = input("Opis: ")
            context = input("Kontekst (Work/Study/Home/Personal): ")
            priority = input_priority()

            if ttype == "1":
                manager.add_task(SimpleTask(title, desc, context, priority))
            elif ttype == "2":
                deadline = input("Deadline (YYYY-MM-DD): ")
                manager.add_task(DeadlineTask(title, desc, context, priority, deadline))
            elif ttype == "3":
                manager.add_task(StudyTask(title, desc, context, priority))
            elif ttype == "4":
                manager.add_task(HabitTask(title, desc, context, priority))

        elif choice == "2":
            manager.show_tasks()

        elif choice == "3":
            num = input("Numer zadania: ")
            if num.isdigit():
                manager.complete_task(int(num))

        elif choice == "4":
            manager.statistics()

        elif choice == "5":
            save_tasks(manager, users, login)
            break


def main():
    users = load_users()

    while True:
        print("\n1. Logowanie")
        print("2. Rejestracja")
        print("3. Wyjście")

        choice = input("Wybór: ")

        if choice == "1":
            login = login_user(users)
        elif choice == "2":
            login = register(users)
        else:
            break

        if login:
            manager = TaskManager()
            load_tasks(manager, users, login)
            task_menu(manager, users, login)


if __name__ == "__main__":
    main()

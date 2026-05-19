# Imports
import json

from datetime import datetime, date

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.validation import Function
from textual.widgets import (
    Button,
    Footer,
    Header,
    Input,
    Label,
    ListItem,
    ListView,
    Select,
    SelectionList,
    Static,
    TextArea,
)

from MultiSelectDropdown import MultiSelectDropdown

# File path
FILE_PATH = "todolist.json"


# Load
def load_tasks():
    try:
        with open(FILE_PATH, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        print("No task list file found. Creating new file.")
        return []
    except json.JSONDecodeError as e:
        print(f"Corrupted task list file — {e}")
        return []


# Save
def save_tasks(task_list):
    # Task ID is dynamic and gets set to index position on every save
    for task in task_list:
        task["id"] = task_list.index(task)
    with open(FILE_PATH, "w") as file:
        json.dump(task_list, file)


# Validate task ID
def validate_task_id(task_list, task_id):
    if task_id > len(task_list) - 1 or task_id < 0:
        print(f"\x1b[91mTask with ID {task_id} does not exist.\x1b[0m")
        return False
    else:
        return True


# Date functions
def get_today_date():
    return datetime.today().strftime("%Y-%m-%d")


def validate_due_date(date_str):
    if not date_str:
        return True, None
    try:
        parsed = datetime.strptime(date_str, "%Y-%m-%d").date()
        return True, parsed
    except ValueError:
        return False, None


def parse_due_date(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return None


def is_overdue(due_date_str):
    if not due_date_str:
        return False
    parsed = parse_due_date(due_date_str)
    if parsed is None:
        return False
    return parsed < date.today()


def is_today(due_date_str):
    if not due_date_str:
        return False
    parsed = parse_due_date(due_date_str)
    if parsed is None:
        return False
    return parsed == date.today()


def is_upcoming(due_date_str):
    if not due_date_str:
        return False
    parsed = parse_due_date(due_date_str)
    if parsed is None:
        return False
    return parsed > date.today()


def days_until_due(due_date_str):
    if not due_date_str:
        return None
    parsed = parse_due_date(due_date_str)
    if parsed is None:
        return None
    return (parsed - date.today()).days


def format_due_date_indicator(due_date_str, completed):
    if not due_date_str or completed:
        return ""

    days = days_until_due(due_date_str)

    if days < 0:
        return "overdue"
    elif days == 0:
        return "today"
    elif days <= 3:
        return "soon"
    else:
        return ""


# Filter functions (not used)
# def filter_overdue(task_list):
#     return [
#         task
#         for task in task_list
#         if task.get("due_date")
#         and is_overdue(task["due_date"])
#         and not task["completed"]
#     ]


# def filter_today(task_list):
#     return [
#         task
#         for task in task_list
#         if task.get("due_date") and is_today(task["due_date"])
#     ]


# def filter_upcoming(task_list):
#     return [
#         task
#         for task in task_list
#         if task.get("due_date") and is_upcoming(task["due_date"])
#     ]


# def filter_no_due_date(task_list):
#     return [task for task in task_list if not task.get("due_date")]


# New filters
def task_matches(task, selected_filters):
    due_date = task.get("due_date")
    completed = task.get("completed", False)

    date_filters = set(selected_filters) & {
        "overdue",
        "today",
        "upcoming",
        "no_due_date",
    }

    if date_filters:
        date_ok = False
        if "overdue" in date_filters and due_date and is_overdue(due_date):
            if "completed" in selected_filters or not completed:
                date_ok = True
        if "today" in date_filters and due_date and is_today(due_date):
            date_ok = True
        if "upcoming" in date_filters and due_date and is_upcoming(due_date):
            date_ok = True
        if "no_due_date" in date_filters and not due_date:
            date_ok = True
        if not date_ok:
            return False

    if "completed" not in selected_filters and completed:
        return False

    return True


# Sort functions
def sort_by_due_date_asc(task_list):
    with_date = [t for t in task_list if t.get("due_date")]
    without_date = [t for t in task_list if not t.get("due_date")]
    with_date.sort(key=lambda t: t["due_date"])
    return with_date + without_date


def sort_by_due_date_desc(task_list):
    with_date = [t for t in task_list if t.get("due_date")]
    without_date = [t for t in task_list if not t.get("due_date")]
    with_date.sort(key=lambda t: t["due_date"], reverse=True)
    return with_date + without_date


# Add task
def add(title: str, notes: str, due_date: str):
    """
    Add task
    """
    task_list = load_tasks()
    today = get_today_date()
    title = title.strip()
    if title == "":
        print("\x1b[91mTitle can't be empty.\x1b[0m")
        return False
    notes = notes.strip()

    # Due date input and validation
    due_date = due_date.strip()
    if due_date != "":
        is_valid, parsed = validate_due_date(due_date)
        if not is_valid:
            print("\x1b[91mInvalid date format. Use YYYY-MM-DD.\x1b[0m")
            return False

    new_task = {
        "id": "",
        "title": title,
        "notes": notes,
        "completed": False,
        "created_at": today,
        "due_date": due_date if due_date else None,
    }
    task_list.append(new_task)
    save_tasks(task_list)
    print("\n\x1b[92mTask added.\x1b[0m")
    return True


# List tasks (not used)
# def list(filter: int, sort: int, search: str):
#     """
#     List tasks
#     """
#     task_list = load_tasks()
#     if task_list == []:
#         print("No tasks yet.")

#     if search:
#         matches = []
#         for task in task_list:
#             if (
#                 search.lower() in task["title"].lower()
#                 or search.lower() in task["notes"].lower()
#             ):
#                 matches.append(task)
#         task_list = matches
#         if not matches:
#             print("No matching tasks found.")
#             return

#     match filter:
#         case 1:
#             filtered_list = task_list
#         case 2:
#             filtered_list = filter_overdue(task_list)
#         case 3:
#             filtered_list = filter_today(task_list)
#         case 4:
#             filtered_list = filter_upcoming(task_list)
#         case 5:
#             filtered_list = filter_no_due_date(task_list)
#         case _:
#             print("\x1b[91mFilter must be a number 1-5.\x1b[0m")
#             return -1

#     if not filtered_list:
#         print("No tasks match the selected filter.")
#         return

#     match sort:
#         case 1:
#             display_list = sort_by_due_date_asc(filtered_list)
#         case 2:
#             display_list = sort_by_due_date_desc(filtered_list)
#         case _:
#             display_list = filtered_list
#     print(f"{'-' * 50}")
#     for task in display_list:
#         indicator = format_due_date_indicator(task.get("due_date"), task["completed"])
#         due_date_display = task.get("due_date") or "No due date"
#         print(
#             f"ID: {task['id']}\t{indicator}\n{task['title']}\n{task['notes']}\n"
#             f"Completed: {task['completed']}\nDue: {due_date_display}\n"
#             f"{'-' * 50}"
#         )


# Edit tasks
def edit(task_id: int, title: str, notes: str, due_date: str):
    """
    Edit task
    """
    task_list = load_tasks()
    if len(task_list) == 0:
        print("No tasks yet.")
        return None
    if validate_task_id(task_list, task_id):
        if title.strip() == "":
            print("\x1b[91mTitle can't be empty. Title not changed.\x1b[0m")
            return False
        else:
            task_list[task_id]["title"] = title.strip()
        task_list[task_id]["notes"] = notes.strip()
        new_due = due_date.strip()
        is_valid, parsed = validate_due_date(new_due)
        if is_valid:
            task_list[task_id]["due_date"] = new_due
        else:
            print("\x1b[91mInvalid date format. Due date not changed.\x1b[0m")
            return False
        if not title and not notes and not due_date:
            print("Nothing changed.")
            return None
        save_tasks(task_list)
        print("\x1b[92mTask edited.\x1b[0m")
        return True


# Mark task done
def mark_done(task_id: int):
    """
    Mark task done
    """
    task_list = load_tasks()
    if len(task_list) == 0:
        print("No tasks yet.")
        return None
    if validate_task_id(task_list, task_id):
        if not task_list[task_id]["completed"]:
            task_list[task_id]["completed"] = True
            save_tasks(task_list)
            print("\x1b[92mTask marked complete.\x1b[0m")
            return True
        else:
            return False


# Mark task undone
def mark_undone(task_id: int):
    """
    Mark task undone
    """
    task_list = load_tasks()
    if len(task_list) == 0:
        print("No tasks yet.")
        return None
    if validate_task_id(task_list, task_id):
        if task_list[task_id]["completed"]:
            task_list[task_id]["completed"] = False
            save_tasks(task_list)
            print("\x1b[92mTask marked not complete.\x1b[0m")
            return True
        else:
            return False


# Delete task
def delete(task_id: int):
    """
    Delete task
    """
    task_list = load_tasks()
    if len(task_list) == 0:
        print("No tasks yet.")
        return None
    if validate_task_id(task_list, task_id):
        task_list.pop(task_id)
        save_tasks(task_list)
        print("\x1b[92mTask deleted.\x1b[0m")
        return True
    else:
        return False


# Start of Textual code


# Add Task Window
class AddTask(ModalScreen[str | None]):
    BINDINGS = [("escape", "close", "Close")]

    AUTO_FOCUS = "Input"

    def action_close(self):
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        yield Vertical(
            Label("Add New Task"),
            Input(
                placeholder="Title",
                id="title_input",
                validators=[
                    Function(lambda value: bool(value.strip()), "Title cannot be empty")
                ],
            ),
            TextArea(placeholder="Notes", id="notes_input"),
            Input(placeholder="Due date YYYY-MM-DD", id="due_date_input"),
            Horizontal(
                Button("Submit", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
            ),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "submit":
            title = self.query_one("#title_input", Input).value.strip()
            if not title:
                self.notify("Title cannot be empty.", severity="error")
                return
            notes = self.query_one("#notes_input", TextArea).text
            due_date = self.query_one("#due_date_input", Input).value.strip()
            is_valid, parsed_due_date = validate_due_date(due_date)
            if not is_valid:
                self.notify("Invalid date format. Use YYYY-MM-DD.", severity="error")
                return
            if add(title, notes, due_date):
                self.dismiss("Success")
            else:
                self.dismiss("Error")
        else:
            self.dismiss(None)


# Edit Task window
class EditTask(ModalScreen[str | None]):
    BINDINGS = [("escape", "close", "Close")]

    def __init__(self, task_id):
        self.task_id = task_id
        super().__init__()

    def action_close(self):
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        task_list = load_tasks()
        yield Vertical(
            Label("Edit Task"),
            Input(
                placeholder="Title",
                value=task_list[self.task_id]["title"],
                id="title_input_edit",
                validators=[
                    Function(lambda value: bool(value.strip()), "Title cannot be empty")
                ],
            ),
            TextArea(placeholder="Notes", id="notes_input_edit"),
            Input(
                placeholder="Due date YYYY-MM-DD",
                value=task_list[self.task_id]["due_date"],
                id="due_date_input_edit",
            ),
            Horizontal(
                Button("Submit", id="submit", variant="primary"),
                Button("Cancel", id="cancel"),
            ),
            id="dialog",
        )

    def on_mount(self):
        task_list = load_tasks()
        notes = self.query_one("#notes_input_edit", TextArea)
        notes.insert(task_list[self.task_id]["notes"])

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id == "submit":
            title = self.query_one("#title_input_edit", Input).value.strip()
            if not title:
                self.notify("Title cannot be empty.", severity="error")
                return
            notes = self.query_one("#notes_input_edit", TextArea).text
            due_date = self.query_one("#due_date_input_edit", Input).value.strip()
            is_valid, parsed_due_date = validate_due_date(due_date)
            if not is_valid:
                self.notify("Invalid date format. Use YYYY-MM-DD.", severity="error")
                return
            if edit(self.task_id, title, notes, due_date):
                self.dismiss("Success")
            else:
                self.dismiss("Error")
        else:
            self.dismiss(None)


# Search window
class Search(ModalScreen[str | None]):
    BINDINGS = [
        ("escape", "close", "Close"),
    ]

    AUTO_FOCUS = "Input"

    def action_close(self):
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        yield Vertical(
            Input(
                placeholder="Search",
                id="search_input",
            ),
            id="search-dialog",
        )

    def on_input_submitted(self, event: Input.Submitted):
        self.dismiss(event.input.value)


# Main view
class TaskMaster(App):
    def __init__(self):
        super().__init__()
        self.current_search = ""

    CSS_PATH = "todolist.tcss"

    BINDINGS = [
        Binding("ctrl+a", "add_task", "Add Task"),
        Binding("ctrl+d", "delete_selected", "Delete Task"),
        Binding("ctrl+e", "edit_task", "Edit Task"),
        Binding("ctrl+s", "search", "Search"),
        Binding("space", "toggle_completed", "Toggle Complete"),
        Binding("ctrl+shift+s", "clear_search", "Clear Search", show=False),
        Binding("ctrl+r", "reload_list", "Reload List", show=False),
        Binding("ctrl+x", "show_classes", "Show Classes", show=False),
    ]
    AUTO_FOCUS = "ListView"

    def compose(self) -> ComposeResult:

        self.sort_select = Select(
            [
                ("Due date ascending", "due_asc"),
                ("Due date descending", "due_dec"),
                ("Default", "default"),
            ],
            value="default",
            id="sort_select",
            prompt="Sort by",
        )
        self.filter_select = MultiSelectDropdown(
            [
                ("Overdue", "overdue", False),
                ("Today", "today", False),
                ("Upcoming", "upcoming", False),
                ("No due date", "no_due_date", False),
                ("Completed", "completed", False),
            ],
            title="Filter",
            id="filter_select",
        )

        yield Header(show_clock=True)
        yield Static("", id="search_banner", classes="hidden")
        yield Vertical(
            Horizontal(
                self.sort_select,
                self.filter_select,
                id="select-boxes",
            ),
            ListView(),
        )
        yield Footer()

    def action_reload_list(self, search=None):
        if search is not None:
            self.current_search = search.strip().lower()

        task_list = load_tasks()
        selection_list = self.query_one(SelectionList)
        selected_filters = selection_list.selected
        filtered_list = [
            task for task in task_list if task_matches(task, selected_filters)
        ]
        if self.sort_select.value == "due_asc":
            display_list = sort_by_due_date_asc(filtered_list)
        elif self.sort_select.value == "due_dec":
            display_list = sort_by_due_date_desc(filtered_list)
        else:
            display_list = filtered_list

        if self.current_search:
            display_list = [
                task
                for task in display_list
                if self.current_search in task.get("title", "").lower()
                or self.current_search in task.get("notes", "").lower()
            ]

        task_list = display_list

        self.query_one(ListView).clear()
        self.query_one(ListView).extend(
            [
                ListItem(
                    Static(task["title"], id="title"),
                    Static(task["notes"], id="notes"),
                    Static(
                        f"Due: {task.get('due_date') or 'No due date'}", id="due-date"
                    ),
                    Static(str(task["id"]), id="index"),
                    classes="completed"
                    if task["completed"]
                    else format_due_date_indicator(
                        task.get("due_date"), task["completed"]
                    ),
                )
                for task in task_list
            ]
        )

    def action_delete_selected(self):
        list_view = self.query_one(ListView)
        if list_view.highlighted_child is not None:
            index_static = list_view.highlighted_child.query_one("#index", Static)
            index = int(index_static.content)
            if delete(index):
                self.action_reload_list()
                self.notify("Task deleted.")
            else:
                self.notify("An error occurred. Task not deleted.", severity="error")

    def action_add_task(self):
        self.push_screen(AddTask(), self.on_add_result)

    def on_add_result(self, value):
        if value is not None:
            if value == "Success":
                self.notify("Task added.")
                self.action_reload_list()
            if value == "Error":
                self.notify("An error occurred. Task not added.", severity="error")

    def action_edit_task(self):
        list_view = self.query_one(ListView)
        if list_view.highlighted_child is not None:
            index_static = list_view.highlighted_child.query_one("#index", Static)
            index = int(index_static.content)
            self.push_screen(EditTask(index), self.on_edit_result)

    def on_edit_result(self, value):
        if value is not None:
            if value == "Success":
                self.notify("Task edited.")
                self.action_reload_list()
            if value == "Error":
                self.notify("An error occurred. Task not edited.", severity="error")

    def action_search(self):
        self.push_screen(Search(), self.on_search_result)

    def action_clear_search(self):
        self.current_search = ""
        self.update_search_banner()
        self.action_reload_list()

    def on_search_result(self, value):
        if value is not None:
            self.current_search = value
            self.update_search_banner()
            self.action_reload_list()

    def update_search_banner(self):
        banner = self.query_one("#search_banner", Static)
        if self.current_search:
            banner.update(
                f'🔎 Search active: "{self.current_search}" | Press Ctrl + Shift + S to clear'
            )
            banner.remove_class("hidden")
        else:
            banner.update("")
            banner.add_class("hidden")

    def on_select_changed(self, event: Select.Changed):
        self.action_reload_list()

    def on_multi_select_dropdown_changed(self, message: MultiSelectDropdown.Changed):
        self.action_reload_list()

    def action_show_classes(self):
        list_view = self.query_one(ListView)
        for child in list_view.children:
            if hasattr(child, "highlighted") and child.highlighted:
                self.notify(f"Classes: {child.classes}")
                return
        self.notify("No highlighted item")

    def action_toggle_completed(self):
        list_view = self.query_one(ListView)
        if list_view.highlighted_child is not None:
            index_static = list_view.highlighted_child.query_one("#index", Static)
            index = int(index_static.content)
            if mark_done(index):
                self.action_reload_list()
                self.notify("Task marked complete.")
            elif mark_undone(index):
                self.action_reload_list()
                self.notify("Task marked not complete.")
            else:
                self.notify("An error occurred.", severity="error")


if __name__ == "__main__":
    app = TaskMaster()
    app.run()

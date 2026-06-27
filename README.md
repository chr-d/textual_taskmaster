# textual_taskmaster

A small TUI to-do list app made as Python learning project.  
Taking my [typer_taskmaster project](https://github.com/chr-d/typer_taskmaster) and turning it into a TUI app with the help of the [textual](https://github.com/textualize/textual/) library.

## Features

- TUI interface
- Load/save tasks from/to todolist.json
- Create, edit, delete tasks
- Mark tasks done/undone
- Sort and filter tasks
- Search task

## Requirements

- Python 3.11+
- pip

## Installation

1. **Clone repository:**

   ```bash
   git clone https://github.com/chr-d/textual_taskmaster.git
   ```

2. **Create a virtual environment:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app:**

   ```bash
   python3 todolist.py
   ```

## Project Structure

```
.
├── todolist.py              # Main app
├── todolist.tcss            # Textual CSS for styling
└── MultiSelectDropdown.py   # Custom widget for filter options
```

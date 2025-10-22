#import --pip install +(tk, tkcalendar, datetime)
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import Calendar
import tkinter.messagebox as tkmessagebox
import json
import os
from datetime import datetime

class Productivity_App:
    def __init__(self, root):
        #creating the app
        self.root = root
        self.root.title("Productivity App")
        self.root.geometry("700x1000")

        #Load events
        self.events_file = "events.json"
        if os.path.exists(self.events_file):
            try:
                with open(self.events_file, "r") as f:
                    self.calendar_events = json.load(f)  # For calendar
            except json.JSONDecodeError as e:
                print(f"Error loading calendar events: {e}")
                self.calendar_events = []
        else:
            self.calendar_events = []

        #Load To-Do
        self.todo_file = "todo.json"
        if os.path.exists(self.todo_file):
            try:
                with open(self.todo_file, "r") as f:
                    self.todo_items = json.load(f)  # For To-Do list
            except json.JSONDecodeError:
                self.todo_items = []
        else:
            self.todo_items = []

        #dark mode
        self.style = ttk.Style()
        self.style.theme_use("default")
        self.style.configure("TFrame", background="#2E2E2E")
        self.style.configure("TNotebook", background="#2E2E2E")
        self.style.configure("TNotebook.Tab", padding=[20, 10], font=("Comfortaa", 12), background="#2E2E2E", foreground="#FFFFFF")
        self.style.map("TNotebook.Tab", background=[("selected", "#3A3A3A")])

        #Buttons - dark mode
        self.style.configure("TimeAdd.TButton", background="#3A3A3A", foreground="#FFFFFF", font=("Courier New", 12), borderwidth=0)
        self.style.map("TimeAdd.TButton", background=[("active", "#4A4A4A")])
        self.style.configure("Start.TButton", background="#3A3A3A", foreground="#FFFFFF", font=("Courier New", 12, "bold"), borderwidth=0, padding=10)
        self.style.map("Start.TButton", background=[("active", "#4A4A4A")])

        #Mode(dark or light) button
        self.top_frame = ttk.Frame(self.root, style="TFrame")
        self.top_frame.pack(side="top", fill="x", padx=10, pady=10)
        self.mode_button = ttk.Button(self.top_frame, text="Switch to Light Mode", command=self.toggle_mode, style="TimeAdd.TButton")
        self.mode_button.pack(side="right", padx=10, pady=5)

        #Default dark mode
        self.mode = "dark"
        self.set_dark_mode()

        #Notebook setup
        self.notebook = ttk.Notebook(self.root, style="TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=20, pady=20)

        #Frames - Focus, To-Do, Calendar
        self.timer_frame = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.timer_frame, text="Focus")
        self.ToDo_frame = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.ToDo_frame, text="To-Do")
        self.calendar_frame = ttk.Frame(self.notebook, style="TFrame")
        self.notebook.add(self.calendar_frame, text="Calendar")

        #Timer variables - Default(15:00)
        self.total_time = 900
        self.timer_running = False
        self.initial_time = 0

        #Call the methods - Set up the ui
        self.setup_timer_ui()
        self.setup_calendar_ui()
        self.setup_todo_ui()

    def setup_timer_ui(self):
        #Timer widget
        self.time_var = tk.StringVar(value="00:15:00")
        self.time_entry = tk.Entry(self.timer_frame, textvariable=self.time_var, font=("Courier New", 72, "bold"), borderwidth=0, justify="center", highlightthickness=0)
        self.time_entry.pack(pady=30)
        self.time_entry.bind("<FocusOut>", self.validate_timer_input)
        self.time_entry.bind("<Return>", self.validate_timer_input)

        #Timer buttons
        self.button_frame = ttk.Frame(self.timer_frame, style="TFrame")
        self.button_frame.pack(pady=20)
        for time, text in [(900, "+15:00"), (1800, "+30:00"), (3600, "+1:00:00")]:
            btn = ttk.Button(self.button_frame, text=text, command=lambda t=time: self.add_time(t), style="TimeAdd.TButton")
            btn.pack(side="left", padx=5, pady=5)

        self.timer_control_frame = ttk.Frame(self.timer_frame, style="TFrame")
        self.timer_control_frame.pack(pady=25)

        self.start_timer_button = ttk.Button(self.timer_control_frame, text="▶", command=self.toggle_timer, style="Start.TButton")
        self.start_timer_button.pack(side="left", padx=5, pady=5)

        self.reset_timer_button = ttk.Button(self.timer_control_frame, text="↻", command=self.reset_timer, style="TimeAdd.TButton")
        self.reset_timer_button.pack(side="left", padx=5, pady=5)

        #Time entry mode
        if self.mode == "dark":
            self.time_entry.config(background="#3A3A3A", foreground="#FFFFFF")
        else:
            self.time_entry.config(background="#EDEDED", foreground="#000000")

    def setup_calendar_ui(self):
        #Calendar widget
        self.cal = Calendar(self.calendar_frame, selectmode="day", date_pattern="yyyy-mm-dd", font=("Courier New", 24, "bold"))
        self.cal.pack(pady=20, fill="both", expand=True)
        self.event_entry = tk.Entry(self.calendar_frame, width=50, font=("Comfortaa", 12))
        self.event_entry.pack(pady=10)

        # Calendar buttons
        self.add_btn = tk.Button(self.calendar_frame, text="Add Event", command=self.add_event_Calendar, font=("Courier New", 12))
        self.add_btn.pack(pady=5)

        self.remove_btn = tk.Button(self.calendar_frame, text="Remove Selected Event", command=self.remove_selected_event, font=("Courier New", 12))
        self.remove_btn.pack(pady=5)

        self.clear_btn = tk.Button(self.calendar_frame, text="Clear Events", command=self.clear_events, font=("Courier New", 12))
        self.clear_btn.pack(pady=5)

        #Event list
        self.event_listbox = tk.Listbox(self.calendar_frame, width=50, height=10, font=("Comfortaa", 12))
        self.event_listbox.pack(pady=10)
        if hasattr(self, 'event_listbox'):
            self.load_events()

    def setup_todo_ui(self):
        #To-Do widget
        self.todo_label = tk.Label(self.ToDo_frame, text="To-Do List", font=("Courier New", 16))
        self.todo_label.pack(pady=10)
        self.todo_entry = tk.Entry(self.ToDo_frame, width=40, font=("Comfortaa", 12))
        self.todo_entry.pack(pady=5)

        #To-Do Buttons
        self.add_todo_btn = tk.Button(self.ToDo_frame, text="Add Task", command=self.add_todo, font=("Courier New", 12))
        self.add_todo_btn.pack(pady=5)

        self.remove_todo_btn = tk.Button(self.ToDo_frame, text="Remove Selected Tasks", command=self.remove_todo, font=("Courier New", 12))
        self.remove_todo_btn.pack(pady=5)

        self.delete_all_todo_btn = tk.Button(self.ToDo_frame, text="Delete All Tasks", command=self.delete_all_todo, font=("Courier New", 12))
        self.delete_all_todo_btn.pack(pady=5)

        self.todo_frame = tk.Frame(self.ToDo_frame)
        self.todo_frame.pack(pady=10, fill="both", expand=True)

        self.check_vars = []

        self.todo_completed_label = tk.Label(self.ToDo_frame, text="Completed tasks: 0", font=("Courier New", 12))
        self.todo_completed_label.pack(pady=5)
        self.todo_incomplete_label = tk.Label(self.ToDo_frame, text="Incomplete tasks: 0", font=("Courier New", 12))
        self.todo_incomplete_label.pack(pady=5)

        self.load_todos()
        self.update_todo_counts_and_save()

    def add_todo(self):
        task = self.todo_entry.get().strip()
        if task:
            var = tk.BooleanVar(value=False)
            self.check_vars.append(var)
            checkbutton = tk.Checkbutton(self.todo_frame, text=task, variable=var, font=("Comfortaa", 12), command=self.update_todo_counts_and_save)
            checkbutton.pack(anchor="w")
            self.todo_items.append({"task": task, "completed": False})
            self.update_todo_counts_and_save()
            self.todo_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Warning", "Please enter a task.")

    def remove_todo(self):
        selected_indices = [i for i, var in enumerate(self.check_vars) if var.get()]
        if selected_indices:
            for index in sorted(selected_indices, reverse=True):
                self.todo_frame.winfo_children()[index].destroy()
                del self.todo_items[index]
                del self.check_vars[index]
            self.update_todo_counts_and_save()
        else:
            messagebox.showwarning("Warning", "Please select tasks to remove.")

    def delete_all_todo(self):
        for widget in self.todo_frame.winfo_children():
            widget.destroy()
        self.todo_items = []
        self.check_vars = []
        self.update_todo_counts_and_save()

    def load_todos(self):
        for item in self.todo_items:
            var = tk.BooleanVar(value=item["completed"])
            self.check_vars.append(var)
            checkbutton = tk.Checkbutton(self.todo_frame, text=item["task"], variable=var, font=("Comfortaa", 12), command=self.update_todo_counts_and_save)
            checkbutton.pack(anchor="w")

    def update_todo_counts_and_save(self):
        completed = sum(1 for var in self.check_vars if var.get())
        incomplete = len(self.check_vars) - completed
        self.todo_completed_label.config(text=f"Completed tasks: {completed}")
        self.todo_incomplete_label.config(text=f"Incomplete tasks: {incomplete}")
        self.save_todos()

    def load_events(self):
        try:
            if os.path.exists(self.events_file):
                with open(self.events_file, "r") as f:
                    self.calendar_events = json.load(f)

            #Filter past events and delete if day is over
            today = datetime.today().date()
            filtered_events = []
            for event in self.calendar_events:
                date_str = event.split(" : ")[0]
                event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                if event_date >= today:
                    filtered_events.append(event)

            self.calendar_events = sorted(filtered_events, key=lambda x: x.split(" : ")[0])

            self.event_listbox.delete(0, tk.END)
            for event in self.calendar_events:
                self.event_listbox.insert(tk.END, event)

            self.save_events()
            print(f"Loaded and sorted {len(self.calendar_events)} events from file (past events removed).")
        except Exception as e:
            print(f"Error loading events: {e}")
            self.calendar_events = []
    def remove_selected_event(self):
        #remove selected events
        selected_indices = self.event_listbox.curselection()
        if selected_indices:
            index = selected_indices[0]
            del self.calendar_events[index]
            self.update_event_listbox()
            self.save_events()
        else:
            messagebox.showwarning("Warning", "Please select an event to remove.")

    def add_event_Calendar(self):
        event_date = self.cal.selection_get()
        event_description = self.event_entry.get()
        if event_description:
            event = f"{event_date} : {event_description}"
            self.calendar_events.append(event)
            self.calendar_events = sorted(self.calendar_events, key=lambda x: x.split(" : ")[0])  # Sort the list
            self.save_events()
            self.update_event_listbox()
            self.event_entry.delete(0, tk.END)
        else:
            tkmessagebox.showwarning("Warning", "Please enter an event description.")

    def clear_events(self):
        self.event_listbox.delete(0, tk.END)
        self.calendar_events = []
        self.save_events()

    def update_event_listbox(self):
        #use sorted function to sort the events date wise
        self.event_listbox.delete(0, tk.END)
        sorted_events = sorted(self.calendar_events, key=lambda x: x.split(" : ")[0])
        for event in sorted_events:
            self.event_listbox.insert(tk.END, event)

    def save_events(self):
        try:
            with open(self.events_file, "w") as f:
                json.dump(self.calendar_events, f)
            print("Events saved successfully.")
        except Exception as e:
            print(f"Error saving events: {e}")

    def save_todos(self):
        try:
            with open(self.todo_file, "w") as f:
                json.dump(self.todo_items, f, indent=4)
            print("To-Do items saved successfully.")
        except Exception as e:
            print(f"Error saving To-Do items: {e}")
            messagebox.showerror("Error", "Failed to save To-Do items.")

    def add_time(self, seconds):
        self.total_time += seconds
        self.update_timer_display()

    def update_timer_display(self):
        hours, remainder = divmod(self.total_time, 3600)
        minutes, seconds = divmod(remainder, 60)
        time_format = "{:02d}:{:02d}:{:02d}".format(int(hours), int(minutes), int(seconds))
        self.time_var.set(time_format)

    def validate_timer_input(self, event):
        try:
            input_time = self.time_var.get()
            hours_str, minutes_str, seconds_str = input_time.split(":")
            hours = int(hours_str)
            minutes = int(minutes_str)
            seconds = int(seconds_str)

            if hours < 0 or minutes < 0 or seconds < 0:
                raise ValueError("Time values must be non-negative.")

            self.total_time = hours * 3600 + minutes * 60 + seconds
            self.update_timer_display()
        except ValueError:
            tkmessagebox.showerror("Invalid Input", "Please enter time in HH:MM:SS format.")
            self.update_timer_display()

    def toggle_timer(self):
        if self.timer_running:
            self.timer_running = False
            self.start_timer_button.config(text="▶")
        else:
            self.timer_running = True
            self.initial_time = self.total_time
            self.start_timer_button.config(text="⏸")
            self.run_timer()

    def run_timer(self):
        if self.timer_running and self.total_time > 0:
            self.total_time -= 1
            self.update_timer_display()

            #Beep at every 1/3 of runtime
            one_third = self.initial_time / 3
            two_thirds = 2 * self.initial_time / 3

            if self.total_time == int(two_thirds):
                self.play_beep()
            elif self.total_time == int(one_third):
                self.play_beep()

            self.root.after(1000, self.run_timer)
        else:
            self.timer_running = False
            self.start_timer_button.config(text="▶")
            #Continuous beeping at the end
            if self.total_time <= 0:
                self.update_timer_display()
                self.play_alarm()

    def play_beep(self):
        self.root.bell()

    def play_alarm(self):
        for i in range(10):
            self.root.bell()
            self.root.after(500)

    def reset_timer(self):
        self.timer_running = False
        self.total_time = 900
        self.update_timer_display()
        self.start_timer_button.config(text="▶")

    def toggle_mode(self):
        #Switch between modes(dark, light)
        if self.mode == "dark":
            self.set_light_mode()
            self.mode = "light"
            self.mode_button.config(text="Switch to Dark Mode")
        else:
            self.set_dark_mode()
            self.mode = "dark"
            self.mode_button.config(text="Switch to Light Mode")

    def set_dark_mode(self):
        #Dark mode setup - Help from AI
        self.root.configure(background="#2E2E2E")
        self.style.configure("TFrame", background="#2E2E2E")
        self.style.configure("TNotebook", background="#2E2E2E")
        self.style.configure("TNotebook.Tab", background="#2E2E2E", foreground="#FFFFFF", padding=[20, 10], font=("Comfortaa", 12))
        self.style.map("TNotebook.Tab", background=[("selected", "#3A3A3A")])
        self.style.configure("TimeAdd.TButton", background="#3A3A3A", foreground="#FFFFFF", font=("Courier New", 12), borderwidth=0)
        self.style.map("TimeAdd.TButton", background=[("active", "#4A4A4A")])
        self.style.configure("Start.TButton", background="#3A3A3A", foreground="#FFFFFF", font=("Courier New", 12, "bold"), borderwidth=0, padding=10)
        self.style.map("Start.TButton", background=[("active", "#4A4A4A")])

    #Update widgets
        if hasattr(self, 'time_entry'):
            self.time_entry.config(background="#3A3A3A", foreground="#FFFFFF")
        self.top_frame.configure(style="TFrame")

    def set_light_mode(self):
        # Light mode setup - Help from AI
        self.root.configure(background="#DEDEDE")
        self.style.configure("TFrame", background="#DEDEDE")
        self.style.configure("TNotebook", background="#DEDEDE")
        self.style.configure("TNotebook.Tab", background="#DEDEDE", foreground="#000000", padding=[20, 10],
                             font=("Comfortaa", 12))
        self.style.map("TNotebook.Tab", background=[("selected", "#EDEDED")])
        self.style.configure("TimeAdd.TButton", background="#EDEDED", foreground="#000000",
                             font=("Courier New", 12), borderwidth=0)
        self.style.map("TimeAdd.TButton", background=[("active", "#E3E1E1")])
        self.style.configure("Start.TButton", background="#EDEDED", foreground="#000000",
                             font=("Courier New", 12, "bold"), borderwidth=0, padding=10)
        self.style.map("Start.TButton", background=[("active", "#E3E1E1")])

        # Update widgets
        if hasattr(self, 'time_entry'):
            self.time_entry.config(background="#EDEDED", foreground="#000000")
        self.top_frame.configure(style="TFrame")

if __name__ == "__main__":
    root = tk.Tk()
    timer_app = Productivity_App(root)
    root.mainloop()

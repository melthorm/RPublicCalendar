import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os


RECURRING_DIR = "events/recurring"
os.makedirs(RECURRING_DIR, exist_ok=True)

# saves to the p
class RecurringEventWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Add Recurring Event")
        self.geometry("400x400")
        
        # Event Name
        tk.Label(self, text="Event Name").pack()
        self.name_entry = tk.Entry(self)
        self.name_entry.pack()
        
        # Start Time
        tk.Label(self, text="Start Time (HH:MM)").pack()
        self.start_entry = tk.Entry(self)
        self.start_entry.pack()
        
        # End Time
        tk.Label(self, text="End Time (HH:MM)").pack()
        self.end_entry = tk.Entry(self)
        self.end_entry.pack()
        
        # Comments
        tk.Label(self, text="Comments").pack()
        self.comments_entry = tk.Entry(self)
        self.comments_entry.pack()
        
        # People
        tk.Label(self, text="People").pack()
        self.people_entry = tk.Entry(self)
        self.people_entry.pack()
        
        # Days of Week
        tk.Label(self, text="Days of Week").pack()
        self.days_vars = {}
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        frame = tk.Frame(self)
        frame.pack()
        for day in days:
            var = tk.BooleanVar()
            cb = tk.Checkbutton(frame, text=day, variable=var)
            cb.pack(anchor="w")
            self.days_vars[day] = var
        
        # Start Date
        tk.Label(self, text="Start Date (YYYY-MM-DD)").pack()
        self.start_date_entry = tk.Entry(self)
        self.start_date_entry.pack()
        
        # End Date
        tk.Label(self, text="End Date (YYYY-MM-DD)").pack()
        self.end_date_entry = tk.Entry(self)
        self.end_date_entry.pack()
        
        # Submit Button
        tk.Button(self, text="Add Recurring Event", command=self.add_event).pack(pady=10)
    
    def add_event(self):
        name = self.name_entry.get()
        start_time = self.start_entry.get()
        end_time = self.end_entry.get()
        comments = self.comments_entry.get()
        people = self.people_entry.get()
        days_of_week = [day for day, var in self.days_vars.items() if var.get()]
        start_date = self.start_date_entry.get()
        end_date = self.end_date_entry.get()
        
        # Validation
        if not name or not start_time or not end_time or not days_of_week or not start_date or not end_date:
            messagebox.showerror("Error", "Please fill all required fields")
            return
        try:
            datetime.strptime(start_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")
            datetime.strptime(start_time, "%H:%M")
            datetime.strptime(end_time, "%H:%M")
        except ValueError:
            messagebox.showerror("Error", "Invalid date or time format")
            return
        
        # Save JSON
        filename = f"{name.replace(' ','_')}_{start_date}.json"
        filepath = os.path.join(RECURRING_DIR, filename)
        event_data = {
            "name": name,
            "start_time": start_time,
            "end_time": end_time,
            "comments": comments,
            "people": people,
            "days_of_week": days_of_week,
            "start_date": start_date,
            "end_date": end_date,
            "exceptions": []
        }
        with open(filepath, "w") as f:
            json.dump(event_data, f, indent=4)
        
        messagebox.showinfo("Success", f"Recurring event '{name}' added!")
        self.destroy()

# Run the Tkinter window
if __name__ == "__main__":
    app = RecurringEventWindow()
    app.mainloop()


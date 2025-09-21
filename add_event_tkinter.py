import tkinter as tk
from tkinter import messagebox
from datetime import datetime
from utils import save_event

# puts event in c
def submit_event():
    try:
        # Parse date
        date = datetime.strptime(date_entry.get(), "%m/%d/%Y")
        event_name = event_name_entry.get().strip()
        start_time = start_entry.get().strip()
        end_time = end_entry.get().strip()
        comments = comments_entry.get().strip()
        people = people_entry.get().strip()

        if not (event_name and start_time and end_time):
            messagebox.showerror("Error", "Event Name, Start Time, and End Time are required.")
            return

        # Save using the same filename convention as easy_add
        save_event(date, event_name, start_time, end_time, comments, people)
        messagebox.showinfo("Success", f"Event '{event_name}' saved successfully!")
        root.destroy()
    except Exception as e:
        messagebox.showerror("Error", str(e))

root = tk.Tk()
root.title("Add Event")

# Date
tk.Label(root, text="Date (MM/DD/YYYY)").pack(padx=10, pady=2)
date_entry = tk.Entry(root)
date_entry.pack(padx=10, pady=2)
date_entry.insert(0, datetime.now().strftime("%m/%d/%Y"))

# Event Name
tk.Label(root, text="Event Name").pack(padx=10, pady=2)
event_name_entry = tk.Entry(root)
event_name_entry.pack(padx=10, pady=2)

# Start Time
tk.Label(root, text="Start Time (HH:MM)").pack(padx=10, pady=2)
start_entry = tk.Entry(root)
start_entry.pack(padx=10, pady=2)

# End Time
tk.Label(root, text="End Time (HH:MM)").pack(padx=10, pady=2)
end_entry = tk.Entry(root)
end_entry.pack(padx=10, pady=2)

# Comments (optional)
tk.Label(root, text="Comments (optional)").pack(padx=10, pady=2)
comments_entry = tk.Entry(root)
comments_entry.pack(padx=10, pady=2)

# People (optional)
tk.Label(root, text="People (optional, comma-separated)").pack(padx=10, pady=2)
people_entry = tk.Entry(root)
people_entry.pack(padx=10, pady=2)

# Submit button
tk.Button(root, text="Add Event", command=submit_event).pack(pady=10)

root.mainloop()


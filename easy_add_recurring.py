import os
import json
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

RECURRING_DIR = "events/recurring"
os.makedirs(RECURRING_DIR, exist_ok=True)
# gpt wrote, hope i dont have to torubleshoot
# ---------------- Validation / Parsing ----------------
def validate_field(field, index):
    """
    Field-by-field validation rules based on index:
    0 - name (non-empty)
    1 - start HHMM
    2 - end HHMM
    3 - start date MMDDYYYY
    4 - end date MMDDYYYY
    5 - D (digits 1-7)
    6 - comments (optional)
    7 - people (optional)
    8 - exceptions (optional, comma-separated MMDDYYYY)
    """
    if index == 0:  # name
        return bool(field.strip())
    elif index in (1, 2):  # HHMM
        return field.isdigit() and len(field) == 4
    elif index in (3, 4):  # dates
        try:
            datetime.strptime(field, "%m%d%Y")
            return True
        except:
            return False
    elif index == 5:  # D
        return all(c in "1234567" for c in field)
    elif index in (6,7):  # comments/people
        return True
    elif index == 8:  # exceptions
        for d in field.split(","):
            if d.strip() == "":
                continue
            try:
                datetime.strptime(d, "%m%d%Y")
            except:
                return False
        return True
    return False

def parse_line_to_json(line):
    parts = line.strip().split("  ", maxsplit=8)
    json_data = {
        "name": parts[0],
        "start_time": f"{parts[1][:2]}:{parts[1][2:]}",
        "end_time": f"{parts[2][:2]}:{parts[2][2:]}",
        "start_date": datetime.strptime(parts[3], "%m%d%Y").strftime("%Y-%m-%d"),
        "end_date": datetime.strptime(parts[4], "%m%d%Y").strftime("%Y-%m-%d"),
        "days_of_week": [ ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"][int(d)-1] for d in parts[5] ],
        "comments": parts[6] if len(parts) > 6 else "",
        "people": parts[7] if len(parts) > 7 else "",
        "exceptions": parts[8].split(",") if len(parts) > 8 else []
    }
    return json_data

def save_recurring_event(json_data):
    fname = f"{json_data['name'].replace(' ','_')}_{json_data['start_date']}.json"
    path = os.path.join(RECURRING_DIR, fname)
    with open(path, "w") as f:
        json.dump(json_data, f, indent=2)

# ---------------- Tkinter GUI ----------------
class RecurringEventGUI:
    def __init__(self, master):
        self.master = master
        master.title("Add Recurring Event")

        instruction_text = (
            "Enter recurring event in format:\n"
            "name HHMM HHMM start_MMDDYYYY end_MMDDYYYY D comments people exceptions\n"
            "D = numbers 1-7 (multiple allowed, e.g., 135 = Sunday, Tuesday, Thursday)"
        )
        self.label = tk.Label(master, text=instruction_text, justify="left", fg="blue")
        self.label.pack(padx=5, pady=5, anchor="w")

        self.text = tk.Text(master, height=5, width=100)
        self.text.pack(padx=5, pady=5)

        self.submit_btn = tk.Button(master, text="Add Event", command=self.add_event)
        self.submit_btn.pack(pady=5)

        # Highlight tags
        self.text.tag_configure("error", background="red")
        self.text.tag_configure("ok", background="lightgreen")

        # Live validation
        self.text.bind("<KeyRelease>", self.live_validate)
        # Bind Enter to add_event
        self.text.bind("<Return>", self.enter_pressed)
        self.text.focus_set()
    def enter_pressed(self, event):
        # prevent newline insertion
        self.add_event()
        return "break"

    def live_validate(self, event=None):
        self.text.tag_remove("error", "1.0", "end")
        self.text.tag_remove("ok", "1.0", "end")
        line = self.text.get("1.0", "end").strip()
        if not line:
            return
        parts = line.split("  ")
        idx = 0
        start_idx = 0
        for part in parts:
            end_idx = start_idx + len(part)
            start = f"1.{start_idx}"
            end = f"1.{end_idx}"
            if validate_field(part, idx):
                self.text.tag_add("ok", start, end)
            else:
                self.text.tag_add("error", start, end)
            start_idx = end_idx + 2  # space
            idx += 1

    def add_event(self):
        line = self.text.get("1.0", "end").strip()
        parts = line.split("  ")
        valid = all(validate_field(part, i) for i, part in enumerate(parts))
        if valid:
            try:
                json_data = parse_line_to_json(line)
                save_recurring_event(json_data)
                messagebox.showinfo("Success", "Recurring event saved!")
                self.master.destroy()  # close the window after adding
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")
        else:
            messagebox.showerror("Invalid format", "One or more fields are invalid. Check highlights.")
if __name__ == "__main__":
    root = tk.Tk()
    gui = RecurringEventGUI(root)
    root.mainloop()


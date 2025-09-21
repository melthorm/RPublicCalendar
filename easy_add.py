import tkinter as tk
from tkinter import messagebox
from utils import easy_add
from datetime import datetime

# validates using tk text, red green showing
def validate_input(event=None):
    text = text_widget.get("1.0", "end-1c")  # get all text
    text_widget.tag_remove("error", "1.0", "end")  # clear previous highlights
    parts = text.split("  ")

    # requrie the 4 fields, date, name, start, end, 
    if len(parts) < 4:
        # highlight everything if less than required fields
        text_widget.tag_add("error", "1.0", "end")
        return

    # Check each required field
    start_index = 0
    for i, part in enumerate(parts):
        end_index = start_index + len(part)
        field_invalid = False

        if i == 0:  # date
            try:
                if len(part) != 8 or not part.isdigit():
                    field_invalid = True
                else:
                    datetime.strptime(part, "%m%d%Y")
            except:
                field_invalid = True
        elif i == 1:  # name
            if not part.strip():
                field_invalid = True
        elif i in [2,3]:  # start/end time
            if len(part) != 4 or not part.isdigit():
                field_invalid = True

        if field_invalid:
            # Highlight this field
            text_widget.tag_add("error", f"1.{start_index}", f"1.{end_index}")

        start_index = end_index + 2  # move past the double-space separator

    # configure tag style
    text_widget.tag_config("error", background="#ffcccc")
    text_widget.tag_config('ok', background ="lightgreen")

def submit_event(event=None):
    input_line = text_widget.get("1.0", "end-1c").strip()
    if not input_line:
        return
    try:
        # Convert double-space to hyphen for easy_add parser
        easy_add(input_line.replace("  ", "-"))
        messagebox.showinfo("Success", "Event added successfully!")
        root.destroy()
    except ValueError as ve:
        messagebox.showerror("Invalid Input", str(ve))
    except Exception as e:
        messagebox.showerror("Error", f"Unexpected error: {e}")

root = tk.Tk()
root.title("Easy Add Event (Single Box with Field Highlight)")

tk.Label(root, text="Enter event (MMDDYYYY  name  HHMM  HHMM  comments  people)").pack(padx=10, pady=5)

text_widget = tk.Text(root, width=80, height=1)
text_widget.pack(padx=10, pady=5)
text_widget.focus()

# Bind Enter key to submit
text_widget.bind("<Return>", submit_event)

# Bind key release for real-time validation
text_widget.bind("<KeyRelease>", validate_input)

tk.Button(root, text="Add Event", command=submit_event).pack(pady=5)


root.mainloop()


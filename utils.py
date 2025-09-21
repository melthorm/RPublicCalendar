import os
import logging
from datetime import datetime, timedelta
import json

EVENTS_DIR = "events"
RECURRING_DIR = os.path.join(EVENTS_DIR, "recurring")

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, "calendar.log")

# Configure logger
logging.basicConfig(
    filename=LOG_FILE,
    filemode="a",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# log stuff ,gpt worte
def log_error(msg, exc_info=True):
    logging.error(msg, exc_info=exc_info)

def log_info(msg):
    logging.info(msg)

# given date, get the stuff in there
def get_event_path(date: datetime):
    year = str(date.year)
    month = f"{date.month:02d}"
    day = f"{date.day:02d}"
    day_dir = os.path.join(EVENTS_DIR, year, month, day)
    os.makedirs(day_dir, exist_ok=True)
    return day_dir

# save based on format
def save_event(date: datetime, event_name, start_time, end_time, comments="", people=""):
    day_dir = get_event_path(date)
    # filename based on start time: YYYYMMDD-HHMM-eventname.txt
    file_safe_name = "".join(c for c in event_name if c.isalnum() or c in (" ", "_")).rstrip().replace(" ", "_")
    filename = os.path.join(day_dir, f"{date.strftime('%Y%m%d')}-{start_time.replace(':','')}-{file_safe_name}.txt")
    with open(filename, "w") as f:
        f.write(f"Day: {date.month}/{date.day}/{date.year}\n")
        f.write(f"Time Start: {start_time}\n")
        f.write(f"Time End: {end_time}\n")
        f.write(f"Event Name: {event_name}\n")
        f.write(f"Comments: {comments}\n")
        f.write(f"People: {people}\n")

# return dic of events
def read_day_events(date):
    """Read normal events from the day folder."""
    day_dir = os.path.join(EVENTS_DIR, str(date.year), f"{date.month:02}", f"{date.day:02}")
    events = []
    if os.path.exists(day_dir):
        for filename in sorted(os.listdir(day_dir)):
            path = os.path.join(day_dir, filename)
            with open(path) as f:
                lines = f.read().splitlines()
                event = {
                    "name": lines[3].replace("Event Name: ", ""),
                    "start": lines[1].replace("Time Start: ", ""),
                    "end": lines[2].replace("Time End: ", ""),
                    "comments": lines[4].replace("Comments: ", ""),
                    "people": lines[5].replace("People: ", "")
                }
                events.append(event)
    return events

# return dic of the recurring stuff
def read_recurring_events(date: datetime):
    events = []
    if os.path.exists(RECURRING_DIR):
        for file in os.listdir(RECURRING_DIR):
            path = os.path.join(RECURRING_DIR, file)
            with open(path) as f:
                rec = json.load(f)
                start_date = datetime.strptime(rec['start_date'], "%Y-%m-%d")
                end_date = datetime.strptime(rec['end_date'], "%Y-%m-%d")
                if start_date <= date <= end_date:
                    if date.strftime("%A") in rec['days_of_week']:
                        if date.strftime("%Y-%m-%d") not in rec.get("exceptions", []):
                            # Maintain same dictionary structure
                            event = {
                                "name": rec["name"],
                                "start": rec["start_time"],
                                "end": rec["end_time"],
                                "comments": rec.get("comments", ""),
                                "people": rec.get("people", "")
                            }
                            events.append(event)
    return events

# return full dic of all stuff (ha dic)
def read_events(date: datetime):
    """Combine day events and recurring events for a single date."""
    events = read_day_events(date)
    events += read_recurring_events(date)
    # optional: sort by start time
    events.sort(key=lambda e: e['start'])
    return events

# save stuff
def easy_add(input_line: str):
    """
    Accepts input of form:
    MMDDYYYY-name-HHMM-HHMM-comments-people
    Only first 4 fields required, rest optional.
    """
    parts = input_line.strip().split("-", 5)  # split into max 6 parts
    if len(parts) < 4:
        raise ValueError("Must include at least MMDDYYYY-name-HHMM-HHMM")
    
    date_str = parts[0].strip()[:8]  # only first 8 chars
    name = parts[1].strip()
    start = parts[2].strip()
    end = parts[3].strip()
    comments = parts[4].strip() if len(parts) > 4 else ""
    people = parts[5].strip() if len(parts) > 5 else ""

    # parse date safely
    try:
        date = datetime.strptime(date_str, "%m%d%Y")
    except ValueError as e:
        raise ValueError(f"Invalid date format: {date_str}") from e

    start_time = f"{start[:2]}:{start[2:]}"  # HHMM -> HH:MM
    end_time = f"{end[:2]}:{end[2:]}"        # HHMM -> HH:MM
    
    save_event(date, name, start_time, end_time, comments, people)
    print(f"Event '{name}' on {date_str} saved successfully.")


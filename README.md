# Terminal Calendar Application 
A terminal-based calendar viewer and event manager using Python's `curses` library. Supports multiple views, event highlighting, and half-hour granularity. 

## Features 
- **Views**: Day, Week, Month, Year 
    - **Day View**: Vertical timeline; supports full-hour and half-hour intervals. 
    - **Week View**: Seven-day overview with events per day. 
    - **Month View**: Responsive month grid with event counts. 
    - **Year View**: Displays months and highlights days with events. 
- **Event Handling**: 
    - Display event details in a centered popup window. 
    - Highlight current day and selected event. 
- **Navigation**: 
    - Arrow keys for moving between days/weeks/months/years and selecting events. 
    - `v` key to switch between views. 
    - `h` key to toggle half-hour display in Day view. 
    - `Enter` key to view event details. 
    - `q` key to quit. 
- **Color Coding**: 
    - Current hour/day, events, selected events, and month titles use distinct color pairs. 

## Requirements 

- Python 3.x 
- `curses` module (standard on Unix-like systems) 
- `utils.py` providing: 
- `read_events(date)` → returns a list of events for the given date. 
- `log_error(msg, exc_info=False)` → logs errors to a file. 

## Event Data Structure 

Each event is a dictionary with keys: 

```
{ 
    "name": "Event Name", 
    "start": "HH:MM", 
    "end": "HH:MM", 
    "people": "Attendees", 
    "comments": "Additional details" 
} 
```

Each recurring event is stored and converted from json files:

```
{
    "name": "Event Name",
    "start_time": "HH:MM",
    "end_time": "HH:MM",
    "start_date": "YYYY-MM-DD",
    "end_date": "YYYY-MM-DD",
    "days_of_week": ["Monday", "Wednesday", "Friday"],
    "comments": "Optional comments about the event",
    "people": "Optional list of attendees",
    "exceptions": ["YYYY-MM-DD", "YYYY-MM-DD"]  // optional dates to skip
}
```

## Usage Run the script directly: 

```
python3 calendar_app.py 
```

Use keyboard controls to navigate and interact with the calendar. All output is rendered within the terminal window. 

## Adding Events 

Events can be added outside the terminal interface using the following scripts which will open up a Tkinter window: 

- **Single Event**: 

```
python3 add_event_tkinter.py 
```

- **Recurring Event**: 

```
python3 add_recurringevent_tkinter.py
```

- **Easy_add Single Event**: 

```
python3 easy_add.py
```

- **Easy_add Recurring Event**: 

```
python3 easy_add_recurring.py
```

Note: the `Easy_add` events are not actually that easy to add though instructions are given in the Tkinter windows.


These scripts provide GUI or command-line interfaces to create events, which will then appear in the terminal calendar when refreshed. It'd probably be helpful to map those commands

## How it works

Events are stored in the `events/` directory. Upon switching views, all events for that date are read and rendered. 

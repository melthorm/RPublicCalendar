import curses
from datetime import datetime, timedelta
from utils import read_events, log_error

VIEWS = ["day", "week", "month", "year"]

# in colors
def init_colors():
    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)   # Current hour
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Event
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)  # Normal
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_WHITE)  # Selected event
    curses.init_pair(5, curses.COLOR_GREEN, curses.COLOR_BLACK)  # Month titles

# ---------- DAY VIEW: Vertical Timeline ----------
def draw_day_timeline(pad, date, selected_idx=0, row=0, half_hour=False):
    pad.addstr(row, 0, f"Day View - {date.strftime('%A, %B %d, %Y')} {'(30-min)' if half_hour else '(1-hr)'}\n", curses.A_BOLD)
    events = read_events(date)
    max_events = 10 
    events_to_show = events

    # Timeline: 24 hours or 48 half-hours
    steps = 48 if half_hour else 24
    timeline = [[] for _ in range(steps)]

    # lsit of all events from this
    for i, event in enumerate(events_to_show):
        start_h, start_m = map(int, event['start'].split(':'))
        end_h, end_m = map(int, event['end'].split(':'))

        if half_hour:
            # check half hour and correct indices
            start_idx = start_h * 2 + (1 if start_m >= 30 else 0)
            end_idx = end_h * 2 + (1 if end_m >= 30 else 0)
            if end_idx == start_idx:
                end_idx += 1
        else:
            start_idx = start_h
            end_idx = max(start_idx + 1, end_h)
        
        for r in range(start_idx, end_idx):
            timeline[r].append((i, event))

    # Draw timeline
    line = row + 1
    for idx in range(steps):
        if half_hour:
            hour, minute = divmod(idx, 2)
            label = f"{hour:02d}:{minute*30:02d}"
        else:
            hour = idx
            label = f"{hour:02d} |"
        now = datetime.now()
        hour_color = curses.color_pair(1) if hour == now.hour and (minute*30 if half_hour else 0) <= now.minute < ((minute+1)*30 if half_hour else 60) else curses.color_pair(3)
        pad.addstr(line, 0, f"{label} | " if half_hour else f"{label} ", hour_color)
        for j, (event_idx, event) in enumerate(timeline[idx]):
            color = curses.color_pair(4) if event_idx == selected_idx else curses.color_pair(2)
            pad.addstr(line, 7 + j*15, event['name'][:14], color)
        line += 1

    events_with_day = [(date, e) for e in events_to_show]
    return line+1, events_with_day



# ---------- OTHER VIEWS ----------
def draw_week(pad, date, selected_idx=0, row=0):
    # Keep existing week view
    pad.addstr(row, 0, f"Week View starting {date.strftime('%B %d, %Y')}\n", curses.A_BOLD)
    start_week = date - timedelta(days=date.weekday())
    all_events = []
    line = row + 1
    # just iterate through, probably could optimize
    for i in range(7):
        day = start_week + timedelta(days=i)
        color = curses.color_pair(1) if day.date() == datetime.now().date() else curses.color_pair(3)
        pad.addstr(line, 0, f"{day.strftime('%a %m/%d')}", color | curses.A_BOLD)
        events = read_events(day)
        max_events = 10 if day.date() == datetime.now().date() else 2
        events_to_show = events[:max_events]
        all_events.extend([(day, e) for e in events_to_show])
        col_offset = 12
        # list events
        for j, event in enumerate(events_to_show):
            e_color = curses.color_pair(4) if len(all_events)-1 == selected_idx else curses.color_pair(2)
            pad.addstr(line, col_offset + j*25, f"{event['start']}-{event['name']}", e_color)
        line += 1
    return line + 1, all_events

def draw_month(pad, date, selected_idx=0, row=0, term_width=80):
    # Existing responsive month view
    pad.addstr(row, 0, f"Month View - {date.strftime('%B %Y')}\n", curses.A_BOLD)
    first_day = datetime(date.year, date.month, 1)
    last_day = datetime(date.year + (date.month // 12), (date.month % 12) + 1, 1) - timedelta(days=1) \
        if date.month < 12 else datetime(date.year + 1, 1, 1) - timedelta(days=1)
    day_cursor = first_day
    col_width = max(10, term_width // 7)
    line = row + 1
    col = day_cursor.weekday()
    all_events = []
    while day_cursor <= last_day:
        color = curses.color_pair(1) if day_cursor.date() == datetime.now().date() else curses.color_pair(3)
        pad.addstr(line, col*col_width, f"{day_cursor.day:2}", color | curses.A_BOLD)
        events = read_events(day_cursor)
        max_events = 10 if day_cursor.date() == datetime.now().date() else 2
        events_to_show = events[:max_events]
        all_events.extend([(day_cursor, e) for e in events_to_show])
        for k, e in enumerate(events_to_show):
            e_color = curses.color_pair(4) if len(all_events)-1 == selected_idx else curses.color_pair(2)
            pad.addstr(line+k+1, col*col_width, f"{e['start']}-{e['name'][:col_width-6]}", e_color)
        col += 1
        if col >= 7:
            col = 0
            line += max(len(events_to_show), 1) + 2
        day_cursor += timedelta(days=1)
    return line + 2, all_events

def draw_year(pad, date, row=0, term_width=80):
    # Existing responsive year view
    pad.addstr(row, 0, f"Year View - {date.year}\n", curses.A_BOLD)
    months_per_row = max(1, term_width // 20)
    month_width = term_width // months_per_row
    for m in range(1, 13):
        month_date = datetime(date.year, m, 1)
        col = (m-1) % months_per_row
        r = row + ((m-1)//months_per_row)*10 + 1
        pad.addstr(r, col*month_width, month_date.strftime("%B"), curses.color_pair(5) | curses.A_BOLD)
        for d in range(1, 32):
            try:
                day_date = datetime(date.year, m, d)
            except:
                break
            events = read_events(day_date)
            color = curses.color_pair(1) if day_date.date() == datetime.now().date() else curses.color_pair(3)
            pad.addstr(r + 1 + (d-1)//7, col*month_width + ((d-1)%7)*3, f"{d:2}", color)
            if events:
                pad.addstr(r + 2 + (d-1)//7, col*month_width + ((d-1)%7)*3, f"{len(events)}", curses.color_pair(2))
    return row + 12

def display_event_detail(stdscr, event):
    height, width = stdscr.getmaxyx()
    win_h, win_w = 10, 60
    start_y, start_x = (height-win_h)//2, (width-win_w)//2
    win = curses.newwin(win_h, win_w, start_y, start_x)
    win.box()
    win.addstr(1,2, f"Event: {event['name']}")
    win.addstr(2,2, f"Time: {event['start']} - {event['end']}")
    win.addstr(3,2, f"People: {event['people']}")
    win.addstr(4,2, f"Comments: {event['comments'][:win_w-4]}")
    win.addstr(6,2, "Press any key to close")
    win.refresh()
    win.getch()
    del win

# ---------- DRAW CALENDAR ----------
def draw_calendar(stdscr, current_date, view, selected_idx=0, half_hour=False):
    stdscr.clear()
    height, width = stdscr.getmaxyx()
    pad = curses.newpad(500, 500)
    try:
        if view == "day":
            end_row, events = draw_day_timeline(pad, current_date, selected_idx, half_hour=half_hour)
        elif view == "week":
            end_row, events = draw_week(pad, current_date, selected_idx)
        elif view == "month":
            end_row, events = draw_month(pad, current_date, selected_idx, term_width=width)
        elif view == "year":
            end_row = draw_year(pad, current_date, term_width=width)
            events = []
    except Exception as e:
        log_error(f"Error drawing calendar: {e}")
        events = []
    stdscr.refresh()
    pad_top = max(0, selected_idx - height//2) if events else 0
    pad.refresh(pad_top, 0, 0, 0, height-1, width-1)
    return events, pad
    
# ---------- MAIN LOOP ----------
def main(stdscr):
    curses.curs_set(0)
    init_colors()
    current_date = datetime.now()
    view_idx = 0
    selected_idx = 0
    half_hour_view = False  # Default: full hour

    while True:
        events, pad = draw_calendar(stdscr, current_date, VIEWS[view_idx], selected_idx, half_hour=half_hour_view)
        key = stdscr.getch()
    
        # end
        if key == ord("q"):
            break
        # switch view, pretty scufeed
        elif key == ord("v"):
            selected_idx = 0
            view_idx = (view_idx + 1) % len(VIEWS)
        # switch half hour not half hour
        elif key == ord("h"):
            half_hour_view = not half_hour_view 
        # change day
        elif key == curses.KEY_RIGHT:
            if VIEWS[view_idx] == "day":
                current_date += timedelta(days=1)
            elif VIEWS[view_idx] == "week":
                current_date += timedelta(days=7)
            elif VIEWS[view_idx] == "month":
                month = current_date.month + 1
                year = current_date.year + (month-1)//12
                month = (month-1)%12 + 1
                current_date = current_date.replace(year=year, month=month, day=1)
            elif VIEWS[view_idx] == "year":
                current_date = current_date.replace(year=current_date.year+1, month=1, day=1)
            selected_idx = 0
        # change other way
        elif key == curses.KEY_LEFT:
            if VIEWS[view_idx] == "day":
                current_date -= timedelta(days=1)
            elif VIEWS[view_idx] == "week":
                current_date -= timedelta(days=7)
            elif VIEWS[view_idx] == "month":
                month = current_date.month - 1
                year = current_date.year + (month-1)//12
                month = (month-1)%12 + 1
                current_date = current_date.replace(year=year, month=month, day=1)
            elif VIEWS[view_idx] == "year":
                current_date = current_date.replace(year=current_date.year-1, month=1, day=1)
            selected_idx = 0
        # switch event
        elif key == curses.KEY_UP:
            selected_idx = max(0, selected_idx-1)
        # switch event  opp
        elif key == curses.KEY_DOWN:
            selected_idx = min(len(events)-1, selected_idx+1)
        elif key == ord("\n") and events:
            day, event = events[selected_idx]
            display_event_detail(stdscr, event)

        pad.refresh(0, 0, 0, 0, stdscr.getmaxyx()[0]-1, stdscr.getmaxyx()[1]-1)

#---------- ENTRY POINT ----------
if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except Exception as e:
        log_error("Fatal error in curses main loop", exc_info=True)
        print("An error occurred. Check logs/calendar.log for details.")


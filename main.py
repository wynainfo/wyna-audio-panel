import curses
import time
import threading

from vlc_api import VLCapi
from appdata import AppData
from ui import draw_interface
from input_handlers import (
    HANDLED, EXIT,
    read_key, handle_menu_input, handle_command_input, handle_snake_input,
    handle_config_input, handle_edit_input, handle_overlay_input,
    handle_player_input,
)


def update_time(app_data, vlc, update_event):
    """Background thread: refresh clock every second."""
    while not update_event.is_set():
        app_data.time = time.strftime("%H:%M:%S")
        time.sleep(1)


def update_counter(app_data, vlc, update_event):
    """Background thread: poll VLC status every 5 seconds."""
    while not update_event.is_set():
        vlc.getstatus()
        app_data.counter += 1
        time.sleep(5)


def main(stdscr):
    curses.curs_set(0)
    stdscr.clear()

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLUE, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLUE)
    curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_CYAN)

    app_data = AppData()
    vlc = VLCapi()
    update_event = threading.Event()

    # Create and start background threads
    time_thread = threading.Thread(target=update_time, args=(app_data, vlc, update_event))
    counter_thread = threading.Thread(target=update_counter, args=(app_data, vlc, update_event))
    draw_thread = threading.Thread(
        target=draw_interface, args=(stdscr, app_data, vlc, update_event)
    )

    time_thread.start()
    counter_thread.start()
    draw_thread.start()

    def shutdown():
        update_event.set()
        time_thread.join()
        counter_thread.join()
        draw_thread.join()

    def do_menu_action(action):
        """Execute a menu action. Returns True if app should exit."""
        if action == "close":
            shutdown()
            return True
        elif action == "stats":
            app_data.show_stats = True
        elif action == "about":
            app_data.show_about = True
        elif action == "config":
            app_data.config_open()
        elif action == "new_item":
            app_data.edit_new_item()
        elif action == "delete_item":
            app_data.edit_delete_item()
        return False

    # Build Alt key mapping for Windows (PDCurses sends special key codes)
    _alt_map = {}
    for _ch in "abcdefghijklmnopqrstuvwxyz":
        _name = f"ALT_{_ch.upper()}"
        if hasattr(curses, _name):
            _alt_map[getattr(curses, _name)] = ord(_ch)
    for _ch in "0123456789":
        _name = f"ALT_{_ch}"
        if hasattr(curses, _name):
            _alt_map[getattr(curses, _name)] = ord(_ch)

    while True:
        key, alt_key = read_key(stdscr, _alt_map)
        app_data.keypress(alt_key if alt_key is not None else key)

        if app_data.show_menu:
            result = handle_menu_input(app_data, key, alt_key, do_menu_action)
            if result == EXIT:
                break
            if result == HANDLED:
                continue

        if app_data.show_command:
            if handle_command_input(app_data, key, shutdown, vlc) == EXIT:
                break
            continue

        if app_data.snake.active:
            handle_snake_input(app_data, key)
            continue

        if app_data.show_config:
            handle_config_input(app_data, key, alt_key)
            continue

        if app_data.show_edit:
            handle_edit_input(app_data, key)
            continue

        if app_data.show_about or app_data.show_stats:
            handle_overlay_input(app_data, key, alt_key)
            continue

        if handle_player_input(app_data, vlc, key, alt_key, do_menu_action, shutdown) == EXIT:
            break

curses.wrapper(main)

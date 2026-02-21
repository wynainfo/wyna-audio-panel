import curses

HANDLED = "handled"
EXIT = "exit"
NOT_HANDLED = "not_handled"


def handle_text_input(key, text, cursor):
    """Handle text editing keys. Returns (new_text, new_cursor)."""
    if key == curses.KEY_LEFT:
        if cursor > 0:
            cursor -= 1
    elif key == curses.KEY_RIGHT:
        if cursor < len(text):
            cursor += 1
    elif key == curses.KEY_HOME:
        cursor = 0
    elif key == curses.KEY_END:
        cursor = len(text)
    elif key in (curses.KEY_BACKSPACE, 127, 8):
        if cursor > 0:
            text = text[:cursor - 1] + text[cursor:]
            cursor -= 1
    elif key == curses.KEY_DC:
        if cursor < len(text):
            text = text[:cursor] + text[cursor + 1:]
    elif 32 <= key <= 126:
        text = text[:cursor] + chr(key) + text[cursor:]
        cursor += 1
    return text, cursor


def cycle_cursor(key, current, count):
    if key == curses.KEY_UP or key == curses.KEY_BTAB:
        return (current - 1) % count
    elif key == curses.KEY_DOWN or key == ord("\t"):
        return (current + 1) % count
    return None


def match_menu_shortcut(menu_items, key, alt_key):
    """Return the action string of the first matching menu shortcut, or None."""
    for mi in menu_items:
        sc = mi["shortcut"]
        if sc.startswith("Alt+") and len(sc) == 5:
            letter = ord(sc[-1].lower())
            if key == letter or alt_key == letter:
                return mi["action"]
        elif sc == "Del" and key == curses.KEY_DC:
            return mi["action"]
        elif sc == "F1" and key == curses.KEY_F1:
            return mi["action"]
        elif sc == "Ctrl+Q" and key == 17:
            return mi["action"]
    return None


def read_key(stdscr, alt_map):
    """Read a key from stdscr, detecting Alt+key sequences. Returns (key, alt_key)."""
    key = stdscr.getch()
    alt_key = None
    # Unix: ESC followed by another key
    if key == 27:
        stdscr.timeout(50)
        next_key = stdscr.getch()
        stdscr.timeout(-1)
        if next_key != -1:
            alt_key = next_key
            key = -1
    # Windows (PDCurses): special Alt key codes
    elif key in alt_map:
        alt_key = alt_map[key]
        key = -1
    return key, alt_key


def handle_menu_input(app_data, key, alt_key, do_menu_action):
    """Handle input when menu overlay is shown."""
    if alt_key == ord("m") or key == 27 or key == curses.KEY_F10:
        app_data.show_menu = False
        return HANDLED
    elif key == curses.KEY_UP:
        app_data.menu_cursor = (app_data.menu_cursor - 1) % len(app_data.menu_items)
        return HANDLED
    elif key == curses.KEY_DOWN:
        app_data.menu_cursor = (app_data.menu_cursor + 1) % len(app_data.menu_items)
        return HANDLED
    elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
        app_data.show_menu = False
        if do_menu_action(app_data.menu_items[app_data.menu_cursor]["action"]):
            return EXIT
        return HANDLED
    else:
        matched = match_menu_shortcut(app_data.menu_items, key, alt_key)
        if matched:
            app_data.show_menu = False
            if do_menu_action(matched):
                return EXIT
            return HANDLED
        else:
            app_data.show_menu = False
            return NOT_HANDLED


def handle_command_input(app_data, key, shutdown, vlc=None):
    """Handle input when command bar is shown."""
    if key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
        cmd = app_data.command_text.strip().lower()
        app_data.show_command = False
        app_data.command_text = ""
        app_data.command_cursor = 0
        if cmd in ("stats", "stat"):
            app_data.show_stats = True
        elif cmd in ("help", "about"):
            app_data.show_about = True
        elif cmd in ("config", "settings"):
            app_data.config_open()
        elif cmd in ("new", "add"):
            app_data.edit_new_item()
        elif cmd in ("edit",):
            item = app_data.selected_item()
            if item:
                app_data.edit_open()
        elif cmd in ("delete", "del", "remove"):
            if app_data.focus == "library":
                app_data.edit_delete_item()
        elif cmd in ("exit", "quit", "close"):
            shutdown()
            return EXIT
        elif cmd in ("snake", "snek"):
            app_data.snake.body = []
            app_data.snake.active = True
        elif cmd in ("menu",):
            app_data.menu_cursor = 0
            app_data.show_menu = True
        elif cmd == "rickroll" and vlc:
            patterns = ["rickroll", "never gonna give you up", "never.gonna.give.you.up"]
            for item in app_data.media:
                name = item.get("name", "").lower()
                path = item.get("path", "").lower()
                for p in patterns:
                    if p in name or p in path:
                        vlc.play_item(item)
                        break
                else:
                    continue
                break
    elif key == 27 or key == curses.KEY_F12:
        app_data.show_command = False
        app_data.command_text = ""
        app_data.command_cursor = 0
    else:
        app_data.command_text, app_data.command_cursor = handle_text_input(
            key, app_data.command_text, app_data.command_cursor)
    return HANDLED


def handle_snake_input(app_data, key):
    """Handle input when snake game is active."""
    if key == 27:
        app_data.snake.active = False
    elif app_data.snake.game_over and key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
        app_data.snake.body = []
    elif key == curses.KEY_UP:
        app_data.snake.set_dir(0, -1)
    elif key == curses.KEY_DOWN:
        app_data.snake.set_dir(0, 1)
    elif key == curses.KEY_LEFT:
        app_data.snake.set_dir(-1, 0)
    elif key == curses.KEY_RIGHT:
        app_data.snake.set_dir(1, 0)
    return HANDLED


def handle_config_input(app_data, key, alt_key):
    """Handle input when config editor is shown."""
    fields = app_data.CONFIG_FIELDS
    field = fields[app_data.config_cursor]

    if alt_key == ord("c"):
        app_data.show_config = False
    elif (new_pos := cycle_cursor(key, app_data.config_cursor, len(fields))) is not None:
        app_data.config_cursor = new_pos
    elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
        app_data.config_save()
    elif key == 27:
        app_data.show_config = False
    else:
        app_data.config_values[field], app_data.config_text_cursors[field] = handle_text_input(
            key, app_data.config_values[field], app_data.config_text_cursors[field])
    return HANDLED


def handle_edit_input(app_data, key):
    """Handle input when edit overlay is shown."""
    edit_fields = ["name", "type", "path"]
    field = edit_fields[app_data.edit_field_cursor]

    if (new_pos := cycle_cursor(key, app_data.edit_field_cursor, 3)) is not None:
        app_data.edit_field_cursor = new_pos
    elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
        app_data.edit_close(save=True)
    elif key == 27:
        app_data.edit_close(save=False)
    elif field in ("name", "path"):
        app_data.edit_values[field], app_data.edit_cursors[field] = handle_text_input(
            key, app_data.edit_values[field], app_data.edit_cursors[field])
    elif field == "type":
        if key in (ord(" "), curses.KEY_LEFT, curses.KEY_RIGHT):
            types = ["stream", "file", "playlist"]
            current = app_data.edit_values["type"]
            idx = types.index(current) if current in types else 0
            if key == curses.KEY_LEFT:
                idx = (idx - 1) % len(types)
            else:
                idx = (idx + 1) % len(types)
            app_data.edit_values["type"] = types[idx]
    return HANDLED


def handle_overlay_input(app_data, key, alt_key):
    """Handle input when about/stats overlay is shown."""
    if app_data.show_about and key == curses.KEY_F1:
        app_data.show_about = False
        app_data.overlay_scroll = 0
    elif app_data.show_stats and alt_key == ord("s"):
        app_data.show_stats = False
        app_data.overlay_scroll = 0
    elif key == curses.KEY_UP:
        app_data.overlay_scroll = max(0, app_data.overlay_scroll - 1)
    elif key == curses.KEY_DOWN:
        app_data.overlay_scroll += 1
    elif key in (curses.KEY_ENTER, ord("\n"), ord("\r"), 27, ord(" ")):
        app_data.show_about = False
        app_data.show_stats = False
        app_data.overlay_scroll = 0
    return HANDLED


def handle_player_input(app_data, vlc, key, alt_key, do_menu_action, shutdown):
    """Handle global keys and focus-specific input."""
    # Confirm delete prompt: y confirms, anything else cancels
    if app_data.confirm_delete:
        if key == ord("y"):
            app_data.edit_delete_item()
        else:
            app_data.confirm_delete = False
        return HANDLED

    # Ctrl+Q: exit app
    if key == 17:
        shutdown()
        return EXIT

    # F1: help
    if key == curses.KEY_F1:
        app_data.show_about = True
        return HANDLED

    # F2: edit selected library entry
    if key == curses.KEY_F2:
        item = app_data.selected_item()
        if item:
            app_data.edit_open()
        return HANDLED

    # F12: command bar
    if key == curses.KEY_F12:
        app_data.show_command = True
        app_data.command_text = ""
        app_data.command_cursor = 0
        return HANDLED

    # Alt+Number: quick select and play library item
    if alt_key is not None and ord("0") <= alt_key <= ord("9"):
        idx = alt_key - ord("0")
        page_items, _ = app_data.list_media(app_data.items_per_page)
        if idx < len(page_items):
            app_data.cursor = idx
            vlc.play_item(page_items[idx])
        return HANDLED

    # Alt+key: match menu shortcut or open menu
    if alt_key is not None:
        matched = match_menu_shortcut(app_data.menu_items, -1, alt_key)
        if matched:
            if do_menu_action(matched):
                return EXIT
            return HANDLED
        else:
            app_data.menu_cursor = 0
            app_data.show_menu = True
        return HANDLED

    # F10: open menu
    if key == curses.KEY_F10:
        app_data.menu_cursor = 0
        app_data.show_menu = True
        return HANDLED

    # Delete key (library focused only)
    if key == curses.KEY_DC and app_data.focus == "library":
        app_data.edit_delete_item()
        return HANDLED

    # Tab navigation
    if key == ord("\t"):
        app_data.tab_next()
    elif key == curses.KEY_BTAB:
        app_data.tab_prev()
    # Space: toggle play/pause (except on transport where it activates)
    elif app_data.focus != "transport" and key == ord(" "):
        vlc.toggle_play()
    # Volume
    elif key == ord("+") or key == 465:
        vlc.change_volume(5)
    elif key == ord("-") or key == 464:
        vlc.change_volume(-5)
    # Focus-specific
    elif app_data.focus == "timebar":
        if key == curses.KEY_RIGHT:
            vlc.seek(10)
        elif key == curses.KEY_LEFT:
            vlc.seek(-10)
    elif app_data.focus == "library":
        if key == curses.KEY_UP:
            app_data.cursor_up()
        elif key == curses.KEY_DOWN:
            app_data.cursor_down()
        elif key == curses.KEY_LEFT:
            app_data.library_filter_cycle(-1)
        elif key == curses.KEY_RIGHT:
            app_data.library_filter_cycle(1)
        elif key in (curses.KEY_ENTER, ord("\n"), ord("\r")):
            item = app_data.selected_item()
            if item:
                vlc.play_item(item)
    elif app_data.focus == "volume":
        if key == curses.KEY_RIGHT:
            vlc.change_volume(1)
        elif key == curses.KEY_LEFT:
            vlc.change_volume(-1)
    elif app_data.focus == "transport":
        items = app_data.TRANSPORT_ITEMS
        if key == curses.KEY_LEFT:
            app_data.transport_cursor = (app_data.transport_cursor - 1) % len(items)
        elif key == curses.KEY_RIGHT:
            app_data.transport_cursor = (app_data.transport_cursor + 1) % len(items)
        elif key == curses.KEY_UP:
            app_data.transport_cursor = (app_data.transport_cursor - 3) % len(items)
        elif key == curses.KEY_DOWN:
            app_data.transport_cursor = (app_data.transport_cursor + 3) % len(items)
        elif key in (curses.KEY_ENTER, ord("\n"), ord("\r"), ord(" ")):
            action = items[app_data.transport_cursor]
            if action == "play":
                vlc.toggle_play()
            elif action == "pause":
                vlc.toggle_play()
            elif action == "stop":
                vlc.stop()
            elif action == "repeat":
                vlc.toggle_repeat()
            elif action == "loop":
                vlc.toggle_loop()
            elif action == "shuffle":
                vlc.toggle_random()

    return HANDLED

import curses

from ui_primitives import (
    safe_addstr, draw_centered_box, draw_edit_field, draw_edit_toggle,
    text_input_scroll, draw_text_cursor,
)


def draw_stats_overlay(stdscr, app_data, max_y, max_x, clr):
    """Draw the stats overlay centered on screen."""
    stats_lines = [
        f"Time:          {app_data.time}",
        f"Requests:      {app_data.counter}",
        f"Last Key:      {app_data.key}",
        f"Selected Item: {app_data.cursor + 1}",
        f"Page:          {app_data.page}",
        "",
        "Press any key to close",
    ]
    box_w = max(len(l) for l in stats_lines) + 6
    box_h = len(stats_lines) + 4
    box_y, box_x = draw_centered_box(stdscr, max_y, max_x, box_h, box_w, "Stats", clr)
    for i, line in enumerate(stats_lines):
        safe_addstr(stdscr, box_y + 2 + i, box_x + 3, line)


def draw_help_overlay(stdscr, app_data, max_y, max_x, clr):
    """Draw the scrollable help overlay centered on screen."""
    help_lines = [
        "Wyna Audio Panel v1.2",
        "A TUI remote control for VLC player",
        "",
        "--- Server ---",
        "Start VLC using scripts in 'server' folder.",
        "",
        "--- Client ---",
        "Update connection settings with [Alt+C].",
        "",
        "--- General ---",
        "  [Tab]         Next focus area",
        "  [Shift+Tab]   Previous focus area",
        "",
        "  [</>]         Navigate in focused area",
        "  [^/v]         Navigate/scroll in focused area",
        "  [Enter/Space] Activate",
        "",
        "  [F10]         Show menu",
        "  [Alt+C]       Show config editor",
        "  [Alt+S]       Show stats",
        "  [Alt+L]       Focus library",
        "  [Esc]         Close dialog / Cancel",
        "  [Ctrl+C]      Exit app",
        "  [F1]          Show help",
        "  [F2]          Edit selected library entry",
        "  [F12]         Command bar",
        "",
        "--- Playback ---",
        "  [Space]       Toggle play/pause",
        "  [+/-]         Volume up/down",
        "  [Alt+Space]   Stop",
        "  [Alt+R]       Toggle repeat",
        "  [Alt+O]       Toggle loop",
        "  [Alt+X]       Toggle shuffle",
        "",
        "--- Library ---",
        "  [Alt+0-9]     Quick play item by number",
        "  [Alt+N]       New library item",
        "  [Del]         Delete item",
        "",
        "--- Edit Dialog ---",
        "  [^/v/Tab]     Navigate fields",
        "  [Enter]       Save and close",
        "  Type:         [Space/</>] Toggle stream/file",
    ]
    box_w = max(len(l) for l in help_lines) + 6
    box_h = min(len(help_lines) + 4, max_y)
    visible_lines = box_h - 4
    max_scroll = max(0, len(help_lines) - visible_lines)
    app_data.overlay_scroll = min(app_data.overlay_scroll, max_scroll)
    box_y, box_x = draw_centered_box(stdscr, max_y, max_x, box_h, box_w, "Help", clr)
    scroll = app_data.overlay_scroll
    for i in range(visible_lines):
        li = scroll + i
        if li < len(help_lines):
            safe_addstr(stdscr, box_y + 2 + i, box_x + 3, help_lines[li])
    if scroll > 0:
        safe_addstr(stdscr, box_y, box_x + box_w - 4, " \u25b2 ", clr)
    if scroll < max_scroll:
        safe_addstr(stdscr, box_y + box_h - 1, box_x + box_w - 4, " \u25bc ", clr)


def draw_config_overlay(stdscr, app_data, max_y, max_x, clr):
    """Draw the config editor overlay centered on screen."""
    fields = app_data.CONFIG_FIELDS
    label_w = max(len(f) for f in fields)
    field_w = 30
    box_w = label_w + field_w + 8
    box_h = len(fields) * 2 + 5
    box_y, box_x = draw_centered_box(stdscr, max_y, max_x, box_h, box_w, "Config Editor", clr)
    for i, fname in enumerate(fields):
        row = box_y + 2 + i * 2
        label = f"{fname.rjust(label_w)}: "
        is_active = i == app_data.config_cursor
        safe_addstr(stdscr, row, box_x + 3, label, curses.A_BOLD)
        val = app_data.config_values.get(fname, "")
        fx = box_x + 3 + len(label)
        cursor_pos = app_data.config_text_cursors.get(fname, 0)
        scroll, visible, cs = text_input_scroll(val, cursor_pos, field_w)
        if is_active:
            sty = curses.color_pair(2) | curses.A_BOLD
            safe_addstr(stdscr, row, fx, visible.ljust(field_w), sty)
            draw_text_cursor(stdscr, row, fx, val, cursor_pos, cs, field_w)
        else:
            safe_addstr(stdscr, row, fx, visible.ljust(field_w))
    hint_row = box_y + box_h - 2
    safe_addstr(stdscr, hint_row, box_x + 3,
                "[^/v] Navigate  [Enter] Save  [Esc] Cancel", clr)


def draw_edit_overlay(stdscr, app_data, max_y, max_x, clr):
    """Draw the edit item overlay centered on screen."""
    edit_fields = ["Name", "Type", "Path"]
    field_w = 34
    label_w = 6
    box_w = label_w + field_w + 8
    box_h = len(edit_fields) * 2 + 5
    box_y, box_x = draw_centered_box(stdscr, max_y, max_x, box_h, box_w, "Edit Item", clr)
    for i, fname in enumerate(edit_fields):
        row = box_y + 2 + i * 2
        fkey = fname.lower()
        is_active = i == app_data.edit_field_cursor
        if fkey == "type":
            draw_edit_toggle(stdscr, row, box_x + 3,
                             fname, app_data.edit_values["type"],
                             field_w, is_active)
        else:
            draw_edit_field(stdscr, row, box_x + 3,
                            fname, app_data.edit_values[fkey],
                            label_w + field_w + 2, is_active,
                            app_data.edit_cursors[fkey])
    hint_row = box_y + box_h - 2
    safe_addstr(stdscr, hint_row, box_x + 3,
                "[^/v] Navigate  [Enter] Save  [Esc] Cancel", clr)


def draw_menu_overlay(stdscr, app_data, max_y, max_x, clr):
    """Draw the menu overlay centered on screen."""
    menu_lines = []
    for mi in app_data.menu_items:
        menu_lines.append(f"  {mi['label']}  [{mi['shortcut']}]")
    menu_lines.append("")
    menu_lines.append("[^/v] Navigate  [Enter] Select  [Esc] Close")
    box_w = max(len(l) for l in menu_lines) + 6
    box_h = min(len(menu_lines) + 4, max_y)
    visible_lines = box_h - 4
    box_y, box_x = draw_centered_box(stdscr, max_y, max_x, box_h, box_w, "Menu", clr)
    for i in range(visible_lines):
        if i < len(menu_lines):
            line = menu_lines[i]
            if i < len(app_data.menu_items) and i == app_data.menu_cursor:
                safe_addstr(stdscr, box_y + 2 + i, box_x + 3, line,
                            curses.color_pair(2) | curses.A_BOLD)
            else:
                safe_addstr(stdscr, box_y + 2 + i, box_x + 3, line)

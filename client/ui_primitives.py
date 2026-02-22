import curses


def safe_addstr(stdscr, y, x, text, *args):
    """Write to screen, silently ignoring out-of-bounds errors."""
    try:
        stdscr.addstr(y, x, text, *args)
    except curses.error:
        pass


def draw_box(stdscr, y, x, h, w, title="", color=0):
    """Draw a Unicode box at (y, x) with size h x w and optional title."""
    inner = w - 2
    safe_addstr(stdscr, y, x, "\u2554" + "\u2550" * inner + "\u2557", color)
    if title:
        safe_addstr(stdscr, y, x + 3, f" {title} ", color)
    for row in range(1, h - 1):
        safe_addstr(stdscr, y + row, x, "\u2551" + " " * inner + "\u2551", color)
    safe_addstr(stdscr, y + h - 1, x, "\u255a" + "\u2550" * inner + "\u255d", color)


def text_input_scroll(value, cursor_pos, width):
    """Returns (scroll, visible_text, cursor_screen_pos)."""
    scroll = max(0, cursor_pos - width + 1)
    visible = value[scroll:scroll + width]
    return scroll, visible, cursor_pos - scroll


def draw_text_cursor(stdscr, y, x, value, cursor_pos, cursor_screen_pos, width):
    if 0 <= cursor_screen_pos < width:
        ch = value[cursor_pos] if cursor_pos < len(value) else " "
        safe_addstr(stdscr, y, x + cursor_screen_pos, ch,
                    curses.color_pair(2) | curses.A_REVERSE | curses.A_BOLD)


def draw_centered_box(stdscr, max_y, max_x, box_h, box_w, title, clr):
    box_y = max(0, (max_y - box_h) // 2)
    box_x = max(0, (max_x - box_w) // 2)
    draw_box(stdscr, box_y, box_x, box_h, box_w, title, clr)
    return box_y, box_x


def draw_edit_field(stdscr, y, x, label, value, field_w, is_active, cursor_pos=0):
    """Draw a labeled text input field. Active field in cyan with cursor."""
    label_str = f"{label}: "
    safe_addstr(stdscr, y, x, label_str, curses.A_BOLD)
    field_x = x + len(label_str)
    available_w = field_w - len(label_str)
    if available_w < 1:
        return

    scroll, visible, cursor_screen_pos = text_input_scroll(value, cursor_pos, available_w)

    if is_active:
        style = curses.color_pair(2) | curses.A_BOLD
        safe_addstr(stdscr, y, field_x, visible.ljust(available_w), style)
        draw_text_cursor(stdscr, y, field_x, value, cursor_pos, cursor_screen_pos, available_w)
    else:
        safe_addstr(stdscr, y, field_x, visible.ljust(available_w))


def draw_edit_toggle(stdscr, y, x, label, value, field_w, is_active):
    """Draw a toggle field for type (stream/file)."""
    label_str = f"{label}: "
    safe_addstr(stdscr, y, x, label_str, curses.A_BOLD)
    field_x = x + len(label_str)

    if is_active:
        style_active = curses.color_pair(2) | curses.A_STANDOUT | curses.A_BOLD
        style_inactive = curses.color_pair(0)
    else:
        style_active = curses.A_STANDOUT
        style_inactive = curses.color_pair(0)

    stream_style = style_active if value == "stream" else style_inactive
    file_style = style_active if value == "file" else style_inactive
    playlist_style = style_active if value == "playlist" else style_inactive

    safe_addstr(stdscr, y, field_x, " stream ", stream_style)
    safe_addstr(stdscr, y, field_x + 9, " file ", file_style)
    safe_addstr(stdscr, y, field_x + 16, " playlist ", playlist_style)

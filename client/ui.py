import time
import curses

from ui_primitives import safe_addstr, draw_box, text_input_scroll, draw_text_cursor
from overlays import (
    draw_stats_overlay, draw_help_overlay, draw_config_overlay,
    draw_edit_overlay, draw_menu_overlay,
)


def compute_layout(max_y, max_x):
    """Derive all panel geometry from terminal dimensions."""
    left_w = max(22, (max_x - 2) // 2)
    right_w = max(22, max_x - left_w - 3)
    left_x = 1
    right_x = left_x + left_w + 1

    top = 0
    header_h = 5
    np_h = 5
    status_h = 1
    ctrl_h = max(5, max_y - top - header_h - np_h - status_h)
    lib_h = max_y - top - status_h

    time_bar_w = left_w - 4
    vol_bar_w = max(8, time_bar_w // 2)

    items_per_page = lib_h - 2

    return {
        'left_x': left_x, 'left_w': left_w,
        'right_x': right_x, 'right_w': right_w,
        'top': top,
        'header_h': header_h, 'np_h': np_h,
        'ctrl_y': top + header_h + np_h,
        'ctrl_h': ctrl_h,
        'lib_h': lib_h,
        'status_y': max_y - status_h,
        'time_bar_w': time_bar_w,
        'vol_bar_w': vol_bar_w,
        'items_per_page': items_per_page,
    }


def draw_header(stdscr, y, x, w, color):
    """Draw the decorative header banner, scaled to width w."""
    inner = w - 2
    safe_addstr(stdscr, y, x, "\u2584" * w, color)
    for row in range(1, 4):
        fill = " " * (inner - 4)
        safe_addstr(stdscr, y + row, x, "\u2588\u2592\u2591" + fill + "\u2591\u2592\u2588", color)
    safe_addstr(stdscr, y + 4, x, "\u2580" * w, color)
    label = "\u266a\u266b  Wyna Audio Panel"
    label_x = x + max(3, (w - len(label)) // 2)
    safe_addstr(stdscr, y + 2, label_x, label, curses.A_BOLD)


def draw_note(stdscr, y, x, max_y, color):
    """Draw the decorative note art, clipped to available space."""
    note = [
        (0, 0, ";"),
        (1, 0, ";;"),
        (2, 0, ";';. "),
        (3, 0, ";  ;;"),
        (4, 0, ";   ;"),
        (5, 0, ";  '"),
        (6, 0, ";"),
        (7, -5, ",;;;,,"),
        (8, -5, ";;;;;;"),
    ]
    for dy, dx, text in note:
        row = y + dy
        col = x + dx
        if row < max_y and col >= 0:
            try:
                stdscr.addstr(row, col, text, color)
            except curses.error:
                pass


def draw_snake_overlay(stdscr, app_data, cy, L, clr):
    """Draw the snake game overlay, replacing the Controls panel."""
    snake = app_data.snake
    grid_w = (L['left_w'] - 2) // 2
    grid_h = L['ctrl_h'] - 2
    if not snake.body:
        snake.start(grid_w, grid_h)
    # Update grid bounds on resize so tick() uses the current dimensions
    if grid_w != snake.grid_w or grid_h != snake.grid_h:
        snake.grid_w = grid_w
        snake.grid_h = grid_h
        if not snake.game_over:
            # Snake or apple now outside bounds -> game over
            for sx, sy in snake.body:
                if not (0 <= sx < grid_w and 0 <= sy < grid_h):
                    snake.game_over = True
                    break
            ax, ay = snake.apple
            if not (0 <= ax < grid_w and 0 <= ay < grid_h):
                if not snake.game_over:
                    snake.place_apple()
    snake.tick()
    title = f"Snake [{snake.score}]"
    draw_box(stdscr, cy, L['left_x'], L['ctrl_h'],
             L['left_w'], title, clr)
    inner_x = L['left_x'] + 1
    inner_y = cy + 1
    # Draw apple
    ax, ay = snake.apple
    safe_addstr(stdscr, inner_y + ay, inner_x + ax * 2, "\u2588\u2588",
                curses.color_pair(2) | curses.A_BOLD)
    # Draw snake
    for sx, sy in snake.body:
        safe_addstr(stdscr, inner_y + sy, inner_x + sx * 2, "\u2588\u2588")
    if snake.game_over:
        msg1 = "GAME OVER"
        msg2 = f"Score: {snake.score}"
        msg3 = "[Enter] Restart  [Esc] Close"
        cx = L['left_x'] + L['left_w'] // 2
        my = cy + L['ctrl_h'] // 2
        safe_addstr(stdscr, my - 1, cx - len(msg1) // 2, msg1,
                    curses.A_BOLD)
        safe_addstr(stdscr, my, cx - len(msg2) // 2, msg2)
        safe_addstr(stdscr, my + 1, cx - len(msg3) // 2, msg3, clr)


def draw_interface(stdscr, app_data, vlc, update_event):
    while not update_event.is_set():
        try:
            stdscr.erase()
            max_y, max_x = stdscr.getmaxyx()
            if max_y < 15 or max_x < 46:
                safe_addstr(stdscr, 0, 1, "Window too small! >_<")
                safe_addstr(stdscr, 1, 1, "Please resize the window")
                safe_addstr(stdscr, 2, 1, f"Need 46x15, have {max_x}x{max_y}")
                stdscr.refresh()
                time.sleep(0.1)
                continue

            L = compute_layout(max_y, max_x)
            clr = curses.color_pair(1) | curses.A_BOLD
            top = L['top']

            focus = app_data.focus

            # -- Status bar hints --
            focus_labels = {
                "nothing": "",
                "library": "Library",
                "timebar": "Time Bar",
                "volume": "Volume",
                "transport": "Transport",
            }
            hints = {
                "nothing": "[Tab] to navigate",
                "library": "[^/v] Navigate  [</>] Filter  [Enter] Play  [F2] Edit  [Del] Delete",
                "timebar": "[</>] Seek",
                "volume": "[</>] Adjust",
                "transport": "[Arrows] Navigate  [Enter/Space] Activate",
            }
            focus_label = focus_labels.get(focus, "")
            focus_hint = hints.get(focus, "")
            if focus_label and focus_hint:
                hint = f"{focus_label}: {focus_hint}"
            else:
                hint = focus_hint or focus_label

            # -- Header --
            draw_header(stdscr, top, L['left_x'], L['left_w'], clr)

            # -- Now Playing --
            np_y = top + L['header_h']
            draw_box(stdscr, np_y, L['left_x'], L['np_h'], L['left_w'],
                     "Now Playing", clr)
            text_w = L['left_w'] - 4
            np_lines = vlc.now_playing(max_len=text_w)
            for i, line in enumerate(np_lines):
                safe_addstr(stdscr, np_y + 1 + i, L['left_x'] + 2, line[:text_w])

            # -- Controls --
            cy = L['ctrl_y']
            draw_box(stdscr, cy, L['left_x'], L['ctrl_h'],
                     L['left_w'], "Controls", clr)

            # Time bar
            time_style = curses.color_pair(0)
            bar_style = clr
            if focus == "timebar":
                time_style = curses.color_pair(2) | curses.A_BOLD
                bar_style = curses.color_pair(2) | curses.A_BOLD
            safe_addstr(stdscr, cy + 1, L['left_x'] + 2,
                        vlc.time_stats(), time_style)
            safe_addstr(stdscr, cy + 2, L['left_x'] + 2,
                        vlc.time_bar(width=L['time_bar_w']), bar_style)

            # Volume bar (half width, right-aligned)
            vol_bar_w = L['time_bar_w'] // 2
            vol_x = L['left_x'] + L['left_w'] - 2 - vol_bar_w
            if L['ctrl_h'] >= 6:
                vol_label_style = curses.color_pair(0)
                vol_bar_style = clr
                if focus == "volume":
                    vol_label_style = curses.color_pair(2) | curses.A_BOLD
                    vol_bar_style = curses.color_pair(2) | curses.A_BOLD
                vol_label = f"Vol: {vlc.volume_stats()}"
                safe_addstr(stdscr, cy + 3, vol_x,
                            vol_label, vol_label_style)
                if L['ctrl_h'] >= 7:
                    safe_addstr(stdscr, cy + 4, vol_x,
                                vlc.volume_bar(width=vol_bar_w), vol_bar_style)

            # Transport buttons
            if L['ctrl_h'] >= 8:
                state = vlc.state()
                transport_focused = focus == "transport"
                tc = app_data.transport_cursor

                transport_active = {
                    "play": state == "playing",
                    "pause": state == "paused",
                    "stop": state == "stopped",
                    "repeat": vlc.status.get('repeat', False),
                    "loop": vlc.status.get('loop', False),
                    "shuffle": vlc.status.get('random', False),
                }

                btn_label_map = {
                    "play": " \u25b6 ", "pause": " \u275a\u275a ", "stop": " \u25fc ",
                }
                btn_labels = [btn_label_map.get(n, f" {n} ") for n in app_data.TRANSPORT_ITEMS]

                row1 = btn_labels[:3]
                row2 = btn_labels[3:]
                row1_w = sum(len(b) for b in row1) + len(row1) - 1
                row2_w = sum(len(b) for b in row2) + len(row2) - 1
                bx1 = L['left_x'] + 2
                bx2 = L['left_x'] + 2

                idx = 0
                for row_y, row_btns, bx_start in [
                    (cy + 4, row1, bx1),
                    (cy + 6, row2, bx2),
                ]:
                    bx = bx_start
                    for btn_text in row_btns:
                        name = app_data.TRANSPORT_ITEMS[idx]
                        is_active = transport_active.get(name, False)
                        is_selected = transport_focused and tc == idx
                        if is_selected and is_active:
                            sty = curses.color_pair(4) | curses.A_BOLD
                        elif is_selected:
                            sty = curses.color_pair(2) | curses.A_STANDOUT
                        elif is_active:
                            sty = curses.color_pair(3) | curses.A_BOLD
                        else:
                            sty = curses.color_pair(1) | curses.A_STANDOUT
                        safe_addstr(stdscr, row_y, bx, btn_text, sty)
                        bx += len(btn_text) + 1
                        idx += 1

            # -- Snake overlay (replaces Controls) --
            if app_data.snake.active:
                draw_snake_overlay(stdscr, app_data, cy, L, clr)

            # -- Library --
            lib_y = top
            page_items, total_pages = app_data.list_media(L['items_per_page'])
            draw_box(stdscr, lib_y, L['right_x'], L['lib_h'], L['right_w'],
                     f"Library [{app_data.library_filter.capitalize()}s] ({len(app_data._filtered_media())})", clr)

            # -- Decorative note (inside library panel, before items) --
            note_x = L['right_x'] + L['right_w'] - 6
            note_y = max_y - 3 - 8  # bottom of note at 3rd-to-last line
            if note_x + 6 <= max_x and note_y >= 0:
                draw_note(stdscr, note_y, note_x, max_y - 1, clr)

            name_w = L['right_w'] - 7
            for i, item in enumerate(page_items):
                name = item['name']
                if len(name) > name_w:
                    name = name[:name_w - 3] + "..."
                row = lib_y + 1 + i
                # Badge
                if i == app_data.cursor and focus == "library":
                    badge_sty = curses.color_pair(2) | curses.A_STANDOUT
                else:
                    badge_sty = curses.color_pair(1) | curses.A_STANDOUT
                badge = f" {i} " if i < 10 else " - "
                safe_addstr(stdscr, row, L['right_x'] + 2, badge, badge_sty)
                # Item name
                if i == app_data.cursor and focus == "library":
                    safe_addstr(stdscr, row, L['right_x'] + 5, f" {name}",
                                curses.color_pair(2) | curses.A_BOLD)
                elif i == app_data.cursor:
                    safe_addstr(stdscr, row, L['right_x'] + 5, f" {name}",
                                curses.A_BOLD)
                else:
                    safe_addstr(stdscr, row, L['right_x'] + 5, f" {name}")

            if not page_items:
                category = app_data.library_filter
                msg1 = f"No {category}s added yet."
                msg2 = "Next category: >"
                mid_y = lib_y + L['lib_h'] // 2
                mid_x = L['right_x'] + L['right_w'] // 2
                safe_addstr(stdscr, mid_y - 1, mid_x - len(msg1) // 2, msg1)
                safe_addstr(stdscr, mid_y, mid_x - len(msg2) // 2, msg2, clr)

            # -- Status bar --
            sy = L['status_y']
            if sy < max_y:
                if app_data.show_command:
                    prompt = "> "
                    text = app_data.command_text
                    cursor_pos = app_data.command_cursor
                    available_w = max_x - 3 - len(prompt)
                    if available_w < 1:
                        available_w = 1
                    scroll, visible, cs = text_input_scroll(text, cursor_pos, available_w)
                    sty = curses.color_pair(2) | curses.A_BOLD
                    safe_addstr(stdscr, sy, 1, prompt, sty)
                    safe_addstr(stdscr, sy, 1 + len(prompt), visible.ljust(available_w), sty)
                    draw_text_cursor(stdscr, sy, 1 + len(prompt), text, cursor_pos, cs, available_w)
                elif app_data.confirm_delete:
                    safe_addstr(stdscr, sy, 1, "Delete this item? [y] Yes / any key: Cancel",
                                curses.color_pair(2) | curses.A_BOLD)
                elif app_data.save_message and time.time() - app_data.save_message_timer < 2:
                    safe_addstr(stdscr, sy, 1, app_data.save_message,
                                curses.color_pair(2) | curses.A_BOLD)
                else:
                    if app_data.save_message:
                        app_data.save_message = ""
                    if vlc.connection_error:
                        err_hint = "Connection error! [Alt+C] Config "
                        safe_addstr(stdscr, sy, 1, err_hint,
                                    curses.color_pair(2) | curses.A_BOLD)
                    else:
                        safe_addstr(stdscr, sy, 1, hint, clr)
                    # Menu hint on the right side of the status bar
                    menu_hint = "[F10] Menu "
                    safe_addstr(stdscr, sy, max_x - len(menu_hint) - 1, menu_hint, clr)

            # -- Overlays --
            if app_data.show_stats:
                draw_stats_overlay(stdscr, app_data, max_y, max_x, clr)
            if app_data.show_about:
                draw_help_overlay(stdscr, app_data, max_y, max_x, clr)
            if app_data.show_config:
                draw_config_overlay(stdscr, app_data, max_y, max_x, clr)
            if app_data.show_edit:
                draw_edit_overlay(stdscr, app_data, max_y, max_x, clr)
            if app_data.show_menu:
                draw_menu_overlay(stdscr, app_data, max_y, max_x, clr)

            stdscr.refresh()
        except curses.error:
            pass
        time.sleep(0.1)

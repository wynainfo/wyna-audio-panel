import json
import math
import os
import time

from snake import SnakeGame


DEFAULT_MEDIA = [
    {"id": 1, "name": "SRF 1", "type": "stream", "path": "http://stream.srg-ssr.ch/drs1/mp3_128.m3u"},
    {"id": 2, "name": "SRF 3", "type": "stream", "path": "http://stream.srg-ssr.ch/drs3/mp3_128.m3u"},
    {"id": 3, "name": "SWR 3", "type": "stream", "path": "https://liveradio.swr.de/sw282p3/swr3/play.mp3"},
    {"id": 4, "name": "Rockantenne", "type": "stream", "path": "https://s1-webradio.rockantenne.de/live-rock/stream/aacp"},
]

DEFAULT_CONFIG = {
    "server": "127.0.0.1",
    "port": 8080,
    "user": "",
    "password": "vlc",
    "default_filter": "stream",
    "default_focus": "nothing",
}


class AppData:
    """Central application state for the audio panel."""

    @staticmethod
    def load_json_safe(path):
        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    MENU = [
        {"label": "Stats", "shortcut": "Alt+S", "action": "stats"},
        {"label": "New Item", "shortcut": "Alt+N", "action": "new_item"},
        {"label": "Config Editor", "shortcut": "Alt+C", "action": "config"},
        {"label": "Help", "shortcut": "F1", "action": "about"},
        {"label": "Exit App", "shortcut": "Ctrl+C", "action": "close"},
    ]
    TRANSPORT_ITEMS = ["play", "pause", "stop", "repeat", "loop", "shuffle"]
    PLAYER_FOCUS = ["nothing", "timebar", "volume", "transport", "library"]

    def __init__(self):
        if not os.path.exists('media.json'):
            with open('media.json', 'w', encoding='utf-8') as f:
                json.dump(DEFAULT_MEDIA, f, indent=2)
        with open('media.json', 'r', encoding='utf-8') as f:
            self.media = json.load(f)

        # Player state
        self.page = 1
        self.cursor = 0
        self.items_per_page = 15
        self.time = ""
        self.counter = 0
        self.key = 0

        # Focus
        self.focus_order = list(self.PLAYER_FOCUS)
        self.focus_index = self.PLAYER_FOCUS.index("nothing")
        self.focus = self.focus_order[self.focus_index]

        # Menu & transport
        self.menu_cursor = 0
        self.transport_cursor = 0

        # Overlays
        self.show_menu = False
        self.show_about = False
        self.show_stats = False
        self.show_config = False
        self.show_edit = False
        self.overlay_scroll = 0

        # Config editor
        self.CONFIG_FIELDS = ["server", "port", "user", "password", "default_filter", "default_focus"]
        self.config_cursor = 0
        self.config_values = {}
        self.config_text_cursors = {}

        # Library filter
        self.library_filters = ["stream", "file", "playlist"]
        self.library_filter_index = 0
        self.library_filter = self.library_filters[self.library_filter_index]

        # Apply default_filter from config
        cfg = self.load_json_safe('config.json')
        initial_filter = cfg.get("default_filter", "stream")
        if initial_filter in self.library_filters:
            self.library_filter_index = self.library_filters.index(initial_filter)
            self.library_filter = initial_filter

        # Apply default_focus from config
        initial_focus = cfg.get("default_focus", "nothing")
        if initial_focus in self.focus_order:
            self.focus_index = self.focus_order.index(initial_focus)
            self.focus = initial_focus

        # Edit overlay state
        self.edit_field_cursor = 0
        self.edit_values = {"name": "", "type": "stream", "path": ""}
        self.edit_cursors = {"name": 0, "path": 0}
        self.edit_item_id = None
        self.edit_is_new = False
        self.confirm_delete = False
        self.save_message = ""
        self.save_message_timer = 0

        # Command bar
        self.show_command = False
        self.command_text = ""
        self.command_cursor = 0

        # Snake game
        self.snake = SnakeGame()

    @property
    def menu_items(self):
        return list(self.MENU)

    # -- Focus navigation --

    def navigate_focus(self, direction):
        self.focus_index = (self.focus_index + direction) % len(self.focus_order)
        self.focus = self.focus_order[self.focus_index]

    def tab_next(self):
        self.navigate_focus(1)

    def tab_prev(self):
        self.navigate_focus(-1)

    def set_focus(self, name):
        self.focus_index = self.focus_order.index(name)
        self.focus = name

    # -- Library navigation --

    def library_filter_cycle(self, direction):
        """Cycle library filter. direction: +1 or -1."""
        self.library_filter_index = (self.library_filter_index + direction) % len(self.library_filters)
        self.library_filter = self.library_filters[self.library_filter_index]
        self.page = 1
        self.cursor = 0

    def _filtered_media(self):
        return [m for m in self.media if m.get('type') == self.library_filter]

    def _clamp_pagination(self):
        """Ensure page and cursor are valid after media changes."""
        filtered = self._filtered_media()
        if not filtered:
            self.cursor = 0
            self.page = 1
        else:
            total_pages = max(1, math.ceil(len(filtered) / self.items_per_page))
            if self.page > total_pages:
                self.page = total_pages
            page_items, _ = self.list_media(self.items_per_page)
            if self.cursor >= len(page_items):
                self.cursor = max(0, len(page_items) - 1)

    def list_media(self, items_per_page=15):
        self.items_per_page = items_per_page
        filtered = self._filtered_media()
        total_pages = max(1, math.ceil(len(filtered) / items_per_page))
        if self.page > total_pages:
            self.page = total_pages
        start = (self.page - 1) * items_per_page
        page_items = filtered[start:start + items_per_page]
        if self.cursor >= len(page_items):
            self.cursor = max(0, len(page_items) - 1)
        return page_items, total_pages

    def cursor_up(self):
        if self.cursor > 0:
            self.cursor -= 1
        elif self.page > 1:
            self.page -= 1
            self.cursor = self.items_per_page - 1

    def cursor_down(self):
        page_items, total_pages = self.list_media(self.items_per_page)
        if self.cursor < len(page_items) - 1:
            self.cursor += 1
        elif self.page < total_pages:
            self.page += 1
            self.cursor = 0

    def selected_item(self):
        page_items, _ = self.list_media(self.items_per_page)
        if 0 <= self.cursor < len(page_items):
            return page_items[self.cursor]
        return None

    def keypress(self, key):
        self.key = key

    # -- Edit overlay --

    def edit_open(self):
        """Open edit overlay for the currently selected library item."""
        self.edit_load_item()
        self.edit_field_cursor = 0
        self.show_edit = True

    def edit_close(self, save=True):
        """Close edit overlay, optionally saving changes."""
        if save and self.edit_item_id is not None:
            self.edit_save_item(show_message=True)
            self.save_media()
        elif not save and self.edit_is_new and self.edit_item_id is not None:
            self.media = [m for m in self.media if m.get("id") != self.edit_item_id]
            self._clamp_pagination()
            self.save_media()
        self.edit_is_new = False
        self.show_edit = False

    def edit_load_item(self):
        item = self.selected_item()
        if item:
            self.edit_item_id = item.get("id")
            self.edit_values = {
                "name": item.get("name", ""),
                "type": item.get("type", "stream"),
                "path": item.get("path", ""),
            }
        else:
            self.edit_item_id = None
            self.edit_values = {"name": "", "type": "stream", "path": ""}
        self.edit_cursors = {
            "name": len(self.edit_values["name"]),
            "path": len(self.edit_values["path"]),
        }

    def edit_save_item(self, show_message=False):
        if self.edit_item_id is None:
            return
        for item in self.media:
            if item.get("id") == self.edit_item_id:
                item["name"] = self.edit_values["name"]
                item["type"] = self.edit_values["type"]
                item["path"] = self.edit_values["path"]
                if show_message:
                    self.save_message = f"Saved: {item['name']}"
                    self.save_message_timer = time.time()
                break

    def edit_new_item(self):
        max_id = max((m.get("id", 0) for m in self.media), default=0)
        new_item = {"id": max_id + 1, "name": "New Item", "type": self.library_filter, "path": ""}
        self.media.append(new_item)
        filtered = self._filtered_media()
        total = len(filtered)
        total_pages = max(1, math.ceil(total / self.items_per_page))
        self.page = total_pages
        self.cursor = total - (total_pages - 1) * self.items_per_page - 1
        self.edit_is_new = True
        self.edit_open()

    def edit_delete_item(self):
        item = self.selected_item()
        if item is None:
            return
        if not self.confirm_delete:
            self.confirm_delete = True
            return
        self.confirm_delete = False
        item_id = item.get("id")
        self.media = [m for m in self.media if m.get("id") != item_id]
        if self.show_edit and self.edit_item_id == item_id:
            self.show_edit = False
        self._clamp_pagination()
        self.save_media()

    def edit_move_item(self, direction):
        """Move selected item up (-1) or down (+1) within the filtered list."""
        filtered = self._filtered_media()
        if len(filtered) < 2:
            return
        flat_index = (self.page - 1) * self.items_per_page + self.cursor
        swap_index = flat_index + direction
        if not (0 <= flat_index < len(filtered) and 0 <= swap_index < len(filtered)):
            return
        item_a = filtered[flat_index]
        item_b = filtered[swap_index]
        idx_a = self.media.index(item_a)
        idx_b = self.media.index(item_b)
        self.media[idx_a], self.media[idx_b] = self.media[idx_b], self.media[idx_a]
        if direction == -1:
            self.cursor_up()
        else:
            self.cursor_down()

    # -- Config editor --

    def config_open(self):
        cfg = self.load_json_safe('config.json')
        cfg = {**DEFAULT_CONFIG, **cfg}
        self.config_values = {k: str(cfg[k]) for k in self.CONFIG_FIELDS}
        self.config_text_cursors = {k: len(self.config_values[k]) for k in self.CONFIG_FIELDS}
        self.config_cursor = 0
        self.show_config = True

    def config_save(self):
        cfg = dict(self.config_values)
        cfg["port"] = int(cfg["port"]) if cfg["port"].isdigit() else 8080
        if cfg.get("default_filter") not in ["stream", "file", "playlist"]:
            cfg["default_filter"] = "stream"
        if cfg.get("default_focus") not in ["nothing", "timebar", "volume", "transport", "library"]:
            cfg["default_focus"] = "nothing"
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(cfg, f, indent=2)
        self.show_config = False
        self.save_message = "Config saved"
        self.save_message_timer = time.time()

    # -- Persistence --

    def save_media(self):
        with open('media.json', 'w', encoding='utf-8') as f:
            json.dump(self.media, f, indent=2)

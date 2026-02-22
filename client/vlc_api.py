import json
import urllib.parse
import random

import requests

from config import load_config

def timenice(seconds: int) -> str:
    """Format seconds as HH:MM:SS."""
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"


class VLCapi:
    def __init__(self):
        cfg = load_config()
        self.server = cfg['server']
        self.port = cfg['port']
        self.user = cfg['user']
        self.password = cfg['password']
        self.status = {}
        self.connection_error = False

    def baseurl(self) -> str:
        return f"http://{self.server}:{self.port}/requests/"

    def apicall(self, command: str):
        url = self.baseurl() + command
        try:
            response = requests.get(url, auth=(self.user, self.password), timeout=5)
            self.connection_error = False
            return json.loads(response.content)
        except (requests.ConnectionError, requests.Timeout, requests.RequestException, ValueError):
            self.connection_error = True
            return {}

    def getstatus(self):
        cmd = "status.json"
        self.status = self.apicall(cmd)

    def toggle_play(self):
        cmd = "status.json?command=pl_pause"
        self.status = self.apicall(cmd)

    def change_volume(self, val: int):
        current = int(self.status.get('volume', 0))
        new = current + (val / 100 * 256)
        new = round(new)
        cmd = f"status.json?command=volume&val={new}"
        self.status = self.apicall(cmd)

    def set_volume(self, val: int):
        new = round(val / 100 * 256)
        cmd = f"status.json?command=volume&val={new}"
        self.status = self.apicall(cmd)

    def seek(self, seconds: int):
        total = int(self.status.get('length', 0))
        if total == 0:
            return
        current = int(self.status.get('time', 0))
        new = max(0, min(total, current + seconds))
        cmd = f"status.json?command=seek&val={new}"
        self.status = self.apicall(cmd)

    def stop(self):
        cmd = "status.json?command=pl_stop"
        self.status = self.apicall(cmd)

    def next_track(self):
        cmd = "status.json?command=pl_next"
        self.status = self.apicall(cmd)

    def prev_track(self):
        cmd = "status.json?command=pl_previous"
        self.status = self.apicall(cmd)

    def toggle_repeat(self):
        cmd = "status.json?command=pl_repeat"
        self.status = self.apicall(cmd)

    def toggle_loop(self):
        cmd = "status.json?command=pl_loop"
        self.status = self.apicall(cmd)

    def toggle_random(self):
        cmd = "status.json?command=pl_random"
        self.status = self.apicall(cmd)

    def play_item(self, item: dict):
        path = urllib.parse.quote_plus(item['path'])
        cmd = f"status.json?command=in_play&input={path}"
        self.status = self.apicall(cmd)

    def now_playing(self, max_len=30):
        tg = ""
        np = "loading ..."
        if self.status:
            meta = self.status.get('information', {}).get('category', {}).get('meta', {})
            if self.status.get('length', 0) == 0:
                if "now_playing" in meta:
                    np = meta.get('now_playing', '')
                    tg = f"{meta.get('title', '')} ({meta.get('genre', '')})"
                else:
                    np = "waiting for input ..."
            else:
                np = meta.get('filename', '')
        if len(tg) > max_len:
            tg = tg[:max_len - 3] + "..."
        max_np = max_len * 2
        if len(np) > max_np:
            np = np[:max_np - 3] + "..."
        np1 = np[:max_len]
        np2 = np[max_len:]
        return tg, np1, np2

    def time_stats(self):
        total = self.status.get('length', 0)
        current = self.status.get('time', 0)
        if total == 0:
            ts = timenice(current)
        else:
            ts = f"{timenice(current)} / {timenice(total)}"
        return ts

    def time_bar(self, width=32):
        total = int(self.status.get('length', 0))
        current = int(self.status.get('time', 0))
        bar = "loading ..."
        if total == 0:
            characters = ['▒', '░']
            pattern = [random.choice(characters) for _ in range(width)]
            bar = ''.join(pattern)
        elif total > 0:
            ratio = current / total
            length = width - 1
            filled_length = round(length * ratio)
            bar = "▒" * filled_length + "█" + "░" * (length - filled_length)
        return bar

    def volume_stats(self):
        current = int(self.status.get('volume', 0))
        max_vol = 256
        ratio = current / max_vol
        percentage = round(100 * ratio)
        if percentage > 110:
            out = f"{percentage} d(O_O)b"
        elif percentage > 100:
            out = f"{percentage} d(o_o)b"
        elif percentage > 85:
            out = f"{percentage}  d(^-^)b"
        else:
            out = f"{percentage}"
        return out

    def volume_bar(self, width=16):
        current = int(self.status.get('volume', 0))
        max_vol = 256
        bar = "loading ..."
        if current >= 0:
            ratio = current / max_vol
            length = width - 1
            filled_length = round(length * ratio)
            bar = "▒" * filled_length + "█" + "░" * (length - filled_length)
        return bar

    def state(self):
        current = self.status.get('state', 0)
        return current

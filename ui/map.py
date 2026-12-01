import logging
import threading
import os
import readchar
import queue
import sys
import shutil
import tomllib
from time import strftime, sleep
from dataclasses import dataclass

# refactor changes:
# help
# SUPER DUPER L33TCODE SAFE PROGRAMMING TYPE HINTS
# setting terminal size on start, and not owned by Map

with open("config.toml", "rb") as f:
    settings = tomllib.load(f)

logger = logging.getLogger(__name__)
MIN_COLS = settings["min_terminal_cols"]
MIN_ROWS = settings["min_terminal_rows"]

@dataclass
class Station:
    x: int
    y: int
    card_rows: list[str]
    station_sprite: list[list[str]] | None = None

class Builder:
    def __init__(self, cols: int, rows: int, scale: float = 2.0):
        self.cols = cols
        self.rows = rows
        self.station_w = 35
        self.station_h = 20
        self.scale = scale

    def _wrap(self, text: str, width: int) -> list:
        # text wrapping for station text | AI assisted function
        if width <= 0:
            return []
        
        words = str(text).split()

        if not words:
            return[""]
        
        current = ""
        lines = []

        for word in words:
            if not current:
                while len(word) > width:
                    # :width AND width: WORKS. if it aint broke dont fix it
                    lines.append(word[:width])
                    word = word[width:]
                current = word

            elif len(current) + 1 + len(word) <= width:
                current += " " + word
            
            else:
                lines.append(current)
                while len(word) > width:
                    lines.append(word[:width])
                    word = word[width:]
                current = word
            
        if current:
            lines.append(current)
        return lines

    def _compute_geo_bounds(self, ics_data: dict) -> tuple[float, float, float, float] | None:
        lats, lons = [],[]
        for entry in ics_data.values():
            for station in entry["stations"].values():
                lat, lon = station.get("lat"), station.get("lon")

                if lat is None or lon is None:
                    continue

                lats.append(lat)
                lons.append(lon)
        
        if not lats:
            logger.warning(f"no lats/lons")
            return None

        return min(lats), max(lats), min(lons), max(lons)
    
    def _ics_centroids(self, ics_data: dict) -> dict:
        # means lat/lon of each ics station (av. if multiple stations)
        out = {}
        for ics, entry in ics_data.items():
            lats, lons = [],[]

            for station in entry["stations"].values():
                lat, lon = station.get("lat"), station.get("lon")

                if lat is None or lon is None:
                    continue

                lats.append(lat)
                lons.append(lon)
            
            if not lats:
                logger.warning("no lats/lons")
                continue

            out[ics] = (sum(lats)/len(lats), sum(lons)/len(lons))
        return out

    def _project(self, lat: float, lon: float, bounds: tuple[float,float,float,float], cols: int, rows: int) -> tuple[int, int]:
        # convert lat/lon to coords

        lat_min, lat_max, lon_min, lon_max = bounds
        lat_span = lat_max - lat_min
        lon_span = lon_max - lon_min

        x_fraction = (lon - lon_min) / lon_span if lon_span else 0.5
        y_fraction = (lat_max - lat) / lat_span if lat_span else 0.5


        return int(x_fraction * (cols - 1)), int((y_fraction * (rows - 1)) * 0.5) # terminal cells are 2:1 h:w, so *0.5 to make a square

    def build_station_sprite(self, w: int, h: int, title="", rows: list[str] | None =None) -> list[list[str]] | None:
        # builds zoomed in station borders
        text = rows or []
        
        wrap_width = 30 #TODO: setting
        wrapped_text = []
        for line in text:
            wrapped_text.extend(self._wrap(line, wrap_width))
        
        w = wrap_width + 2 # + 2 for border
        h = len(wrapped_text) + 2
    
        if w < 2 or h < 2:
            return
    
        # - draw stations
        station_sprite = [[" "] * w for _ in range(h)] # build 2d array
        for i in range(w):
            station_sprite[0][i] = "─"
            station_sprite[h-1][i] = "─"
        for j in range(h):
            station_sprite[j][0] = "│"
            station_sprite[j][w-1] = "│"
        
        station_sprite[0][0] = "┌"
        station_sprite[0][w - 1] = "┐"
        station_sprite[h - 1][0] = "└"
        station_sprite[h - 1][w - 1] = "┘"

        for row, line in enumerate(wrapped_text, start=1):
            for col, char in enumerate(line, start=1):
                station_sprite[row][col] = char 

        return station_sprite

    def _format_station_rows(self, station_list: list[dict]) -> list[str]:
        # there isnt really much customisation i can do in the terminal...
        rows = []

        for station in station_list:
            # assisted here
            name = station.get("common_name") or "Unnamed station" # 
            lines = ", ".join(station.get("lines", [])) or "N/A"
            modes = ", ".join(station.get("modes", [])) or "N/A"
            status = station.get("status") or "unknown" 
            desc = station.get("desc")

            rows.extend([
                f"· {name}",
                f"|| {lines}",
                f"  {modes if settings["show_transport_mode"] else ""}"
                f"  Status: {status}",
            ])
            
            if desc:
                rows.append(f"  Description: {desc}")
            
            rows.append("")
        
        return rows
    
    def _build_one_station(self, ics_id: str, lat: float, lon: float, entry: dict,
        bounds: tuple[float,float,float,float], station_w: int, station_h: int) -> Station | None:
    #yuck! FIX THIS ^
            virtual_cols = max(1, int(self.cols * self.scale))
            virtual_rows = max(1, int(self.rows * self.scale))

            cx, cy = self._project(lat, lon, bounds, virtual_cols, (virtual_rows * 2)) # cuz u remember we *0.5 earlier

            station_list = list(entry["stations"].values())
            if not station_list:
                return None

            title = station_list[0].get("common_name", "")
            text_rows = self._format_station_rows(station_list)
        
            # sprite = self.build_station_sprite(station_w, station_h, title, text_rows)
            # if sprite is None:
            #     return None
            
            # station_w = len(sprite[0])
            # station_h = len(sprite)

            # x = cx - station_w // 2
            # y = cy - station_h // 2
            return Station(cx, cy, text_rows)
            


    def add_stations_from_ics(self, ics_data: dict, station_w: int, station_h: int,
        bounds: tuple[float,float,float,float] | None = None, centroids: dict | None = None):
    # ive done it again :/
        if bounds is None:
            bounds = self._compute_geo_bounds(ics_data)
        if bounds is None:
            return {}
        
        if centroids is None:
            centroids = self._ics_centroids(ics_data)

        stations = {}

        for ics_id, (lat, lon) in centroids.items():
            entry = ics_data[ics_id]
            station = self._build_one_station(ics_id, lat, lon, entry, bounds, station_w, station_h)

            if station is not None:
                stations[ics_id] = station

        return stations

class Map:
    def __init__(self, cols: int, rows: int, builder: Builder, data_fetched_at: str):
        self.builder = builder

        self._lock = threading.Lock()
        self._stop = threading.Event() #shared shutdown flag
        self._dirty = True

        self.cols = cols
        self.rows = rows

        self._grid = [[''] * self.cols for _ in range(self.rows)]
        self._blank_row = [' '] * self.cols
        self.dots: dict[str, tuple[int, int]] = {} # <- magic (ai)

        # keep track of world size for center calculatios n
        self.world_w = cols
        self.world_h = rows

        self.cam_x = 0
        self.cam_y = 0
        self.cam_zoomed = False

        self.stations = {}

        self.data_fetched_at = data_fetched_at

    
    def replace_station(self, ics_id: str, lat: float, lon: float, entry: dict,
    bounds: tuple[float,float,float,float], station_w: int, station_h: int, builder: Builder) -> None:
    # how original 🙄, fix w/ build one station
        station = builder._build_one_station(ics_id, lat, lon, entry, bounds, station_w, station_h)

        with self._lock:
            if station is not None:
                self.stations[ics_id] = station
            else:
                self.stations.pop(ics_id, None)
            self._dirty = True
    
    def register_stations(self, stations: dict[str, Station]) -> None:
        # bulk add stations
        with self._lock:
            self.stations.update(stations)
            for ics_id, station in stations.items():
                self.dots[ics_id] = (station.x, station.y)
            self._dirty = True
    
    def move_cam(self, dx: int, dy: int) -> None:
        map_padding = settings["barrier_padding"]
        with self._lock:
            max_x = max(0, self.world_w - self.cols)
            max_y = max(0, self.world_h - self.rows)

            self.cam_x = max(-map_padding, min(self.cam_x + dx, max_x+map_padding))
            self.cam_y = max(-map_padding, min(self.cam_y + dy, max_y+map_padding))
            self._dirty = True

    
    def set_world_size(self, world_w: int, world_h: int) -> None:
        with self._lock:
            self.world_w = world_w
            self.world_h = world_h
    
    def center_on(self, wx: float, wy: float) -> None:
        # centers the cam on specific world coordinate
        with self._lock:
            max_x = max(0, self.world_w - self.cols)
            max_y = max(0, self.world_h - self.rows)

            self.cam_x = max(0, min(int(wx - self.cols // 2), max_x))
            self.cam_y = max(0, min(int(wy - self.rows // 2), max_y))
            self._dirty = True

    
    def render_map(self) -> None:
        with self._lock:
            if not self._dirty:
                return
            self._dirty = False

            cam_x, cam_y = self.cam_x, self.cam_y

            for row in self._grid:
                row[:] = self._blank_row
            
            for x, y in self.dots.values():
                screen_x = x - cam_x
                screen_y = y - cam_y

                if 0 <= screen_x < self.cols and 0 <= screen_y < self.rows:
                    self._grid[screen_y][screen_x] = "●" #draws if screen coords are visible
            
            if self.cam_zoomed:
                # SHOW CARD FOR STATION NEAREST CENTER OF VIEWD. ASSISTED
                view_x = cam_x + self.cols // 2
                view_y = cam_y + self.rows // 2

                def _distance_sqrd(station):
                    dx = station.x - view_x
                    dy = station.y - view_y
                    return dx**2 + dy **2
                
                selected = min(self.stations.values(), key=_distance_sqrd, default=None)

                if selected is not None:
                    if selected.station_sprite is None:
                        selected.station_sprite = self.builder.build_station_sprite(
                            self.builder.station_w,self.builder.station_h, rows=selected.card_rows 
                        )
                    sprite = selected.station_sprite
                    if sprite is not None:
                        #find top left of station card
                        sx = selected.x - len(sprite[0]) // 2 - cam_x
                        sy = selected.y - len(sprite) // 2 - cam_y

                        # convert card row to screen row, skips if offscreen
                        for sprite_y, sprite_row in enumerate(sprite):
                            grid_y = sy + sprite_y
                            if not 0 <= grid_y < self.rows:
                                continue

                            for sprite_x, char in enumerate(sprite_row):
                                grid_x = sx + sprite_x
                                if 0 <= grid_x < self.cols:
                                    self._grid[grid_y][grid_x] = char

            
            footer = (
                f"lttm | arrows: move 1x | wasd: move 5x | "
                f"space: toggle card | scale: {self.builder.scale:.1f}x | "
                f"stations: {len(self.stations)} | data fetched: {self.data_fetched_at}"
                f" | q: quit"
            )
            footer = footer[:self.cols].ljust(self.cols)

            border = "┼" + "─" * self.cols + "┼"
            output = [border]
            output.extend("│" + "".join(row) + "│" for row in self._grid)
            output.extend(["│" + footer + "│", border])
            sys.stdout.write("\x1b[H" + "\n".join(output))
            sys.stdout.flush()

    def _listen(self, q, stop: threading.Event) -> None:
        while not stop.is_set():
            key = readchar.readkey()
            if key in (
                readchar.key.UP,
                readchar.key.DOWN,
                readchar.key.LEFT,
                readchar.key.RIGHT,
            ):
                q.put(key)
            
            if key.lower() in ("w","a","s","d"):
                q.put(key)
            elif key.lower() == "q":
                stop.set()
                q.put("q")
            elif key.lower() == " ":
                q.put(" ")
            elif key in ("=", "-"):
                q.put(key)

    def start(self) -> None:
        # check os's clear function
        os.system('cls' if os.name == 'nt' else 'clear')
        sys.stdout.write("\x1b[?25l") # hides cursor

        self._keys = queue.Queue() #Queue for KEYS
        self._thread = threading.Thread(target=self._listen, args=(self._keys, self._stop), daemon=True)
        self._thread.start()


    def stop(self) -> None: #look at
        self._stop.set()
        sys.stdout.write("\x1b[H")
        os.system('cls' if os.name == 'nt' else 'clear')
        sys.stdout.write("\x1b[?25h\n")# shows cursor
        print("thanks for using lttm, hope you enjoyed!")

def wait_for_min_terminal_size() -> tuple[int, int]:
    while True:
        size = shutil.get_terminal_size(fallback=(80, 30))

        if size.columns >= MIN_COLS and size.lines >= MIN_ROWS:
            return size.columns, size.lines

        input(
            f"terminal too small: {size.columns}x{size.lines}. "
            f"resize to at least {MIN_COLS}x{MIN_ROWS}, "
            "then press enter (ctrl-c to quit): "
        )


def start_map(ics_station_statuses, line_statuses):
    term_w, term_h = wait_for_min_terminal_size()

    # amount of -2 to compensate for added border
    map_cols = term_w - 2
    map_rows = term_h - 3 #+ -1 for footer

    zoom_multipier = settings["zoom_multiplier"]
    # when data was fetched
    data_fetched_at = strftime("%H:%M:%S")

    builder = Builder(map_cols, map_rows)
    map_view = Map(map_cols, map_rows, builder, data_fetched_at)

    # calcing/caching bounds and centroids once to support change of scale factor
    bounds = builder._compute_geo_bounds(ics_station_statuses)
    centroids = builder._ics_centroids(ics_station_statuses)


    stations = builder.add_stations_from_ics(ics_station_statuses, builder.station_w, builder.station_h, bounds=bounds, centroids=centroids)

    map_view.register_stations(stations)

    v_cols = int(map_cols * builder.scale)
    v_rows = int(map_rows * builder.scale)

    map_view.set_world_size(v_cols, v_rows)
    map_view.center_on(v_cols / 2, v_rows / 2)

    map_view.start()

    try: 
        while not map_view._stop.is_set():
            try:
                while True:
                    key = map_view._keys.get_nowait()

                    if key == "q":
                        map_view._stop.set()
                        break
                    elif key == " ":
                        with map_view._lock:
                            map_view.cam_zoomed = not map_view.cam_zoomed
                            map_view._dirty = True  
                    elif key in ("=", "-"):
                        # haiku 5.5 coming in clutch 
                        builder.scale = max(zoom_multipier, builder.scale + (zoom_multipier if key == "=" else -zoom_multipier)) #hello llm

                        v_cols = int(map_cols * builder.scale)
                        v_rows = int(map_rows * builder.scale)

                        stations = builder.add_stations_from_ics(ics_station_statuses, builder.station_w, builder.station_h, bounds=bounds, centroids=centroids)
                                            
                        with map_view._lock:
                            fx = (map_view.cam_x + map_view.cols / 2) / map_view.world_w
                            fy = (map_view.cam_y + map_view.rows / 2) / map_view.world_h

                            map_view.world_w = v_cols
                            map_view.world_h = v_rows
                            map_view.stations = stations
                            map_view.dots = {ics_id: (station.x, station.y) for ics_id, station in stations.items()}

                            map_view.cam_x = int(fx * v_cols - map_view.cols / 2)
                            map_view.cam_y = int(fy * v_rows - map_view.rows / 2)
                            map_view._dirty = True

                    # wasd has the multiplier to make it go supa fast. TODO: add step as a setting
                    elif key.lower() in ("w", "a", "s", "d"):
                        if key.lower() == "w":
                            map_view.move_cam(0, -5)
                        elif key.lower() == "s":
                            map_view.move_cam(0, 5)
                        elif key.lower() == "a":
                            map_view.move_cam(-5, 0)
                        else:  #d
                            map_view.move_cam(5, 0)

                    elif key == readchar.key.UP:
                        map_view.move_cam(0, -1)
                    elif key == readchar.key.DOWN:
                        map_view.move_cam(0, 1)
                    elif key == readchar.key.LEFT:
                        map_view.move_cam(-1, 0)
                    elif key == readchar.key.RIGHT:
                        map_view.move_cam(1, 0)

            except queue.Empty:
                pass

            map_view.render_map()
            sleep(0.05)
    finally:
        map_view.stop()
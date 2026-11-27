import logging

# refactor changes:
# help
# SUPER DUPER L33TCODE SAFE PROGRAMMING TYPE HINTS
# setting terminal size on start, and not owned by Map

@dataclass
class Station:
    x: int
    y: int
    w: int
    h: int
    station_sprite: list[list[str]]

class Builder:
    def __init__(self):
        self.station_w = 30
        self.station_h = 15
        self.padding = 0 # unused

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
                    lines.append(word[width:])
                    word = word[width:]
                current = word
            
        if current:
            lines.append(current)
        return lines

    def _compute_geo_bounds(self, ics_data: dict) -> tuple[float, float, float, float]:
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
                return None

            out[ics] = (sum(lats)/len(lats), sum(lons)/len(lons))
        return out

    def _project(self, lat: float, lon: float, bounds: tuple[float,float,float,float], cols: int, rows: int) -> tuple[int, int]:
        # convert lat/lon to coords

        lat_min, lat_max, lon_min, lon_max = bounds
        lat_span = lat_max - lat_min
        lon_span = lon_max - lon_min

        x = (lon - lon_min) / lon_span * cols if lon_span else cols / 2
        y = (lat_max - lat) / lat_span * rows if lat_span else rows / 2

        return int(x), int(y * 0.5) # terminal cells are 2:1 h:w, so *0.5 to make a square

    def build_station_sprite(self, w: int, h: int, title="", rows=None) -> list[list[str]]:
        # builds zoomed in station borders
        rows = rows or []

        if w < 2 or h < 2:
            return
        
        inner_w = w - 2
        inner_h = h - 2

        if inner_w <= 0 or inner_h <= 0:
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

        stations_text = []
        if title:
            stations_text.append(title)
        stations_text.extend(rows)

        wrapped_text = []
        for line in stations_text:
            wrapped_text.extend(self._wrap(line, inner_w))
        
        for row, line in enumerate(wrapped_text[:inner_h]):
            for col, char in enumerate(line[:inner_w]):
                station_sprite[row + 1][col + 1] = char # +1 to skip border
        
        return station_sprite


    def add_stations_from_ics(self, ics_data: dict, station_w: int, station_h: int):
        # get terminal size?

        cols = self.w
class Map:
    pass

def start_map(ics_station_statuses, line_statuses):
    t_size = shutil.get_terminal_size(fallback=(80,30))
    term_w = t_size.columns
    term_h = t_size.lines

    # amount of -2 to compensate for added border
    map_cols = term_w - 2
    map_rows = term_h - 2

from dotenv import load_dotenv
import json
import logging
import os
import sys
from pathlib import Path

load_dotenv()

if getattr(sys, "frozen", False):
    app_dir = Path(sys.executable).resolve().parent
    data_dir = Path(sys._MEIPASS) / "data"
else:
    app_dir = Path(__file__).resolve().parent.parent
    data_dir = app_dir / "data"

load_dotenv(app_dir / ".env")


logger = logging.getLogger(__name__)
lines = json.loads((data_dir / "_lines.json").read_text(encoding="utf-8"))
stations = json.loads((data_dir / "_stations.json").read_text(encoding="utf-8"))
s2l = json.loads((data_dir / "_station_lines.json").read_text(encoding="utf-8"))
station_ids = list(stations.keys())
modes = ["tube", "dlr", "elizabeth-line", "overground", "tram"]
modes_str = ",".join(modes)

KEYS = [os.getenv("PRIMARY_API_KEY"), os.getenv("SECONDARY_API_KEY")]
BASE = "https://api.tfl.gov.uk"
LINE_STATUS_EP = f"{BASE}/Line/Mode/{modes_str}/Status"
STATIONS_BULK_EP = f"{BASE}/StopPoint/{{stationId}}/Disruption"

import logging
import sys
from rich.console import Console
from bootstrap import env_exists
from api import clean_line_statuses, get_station_formatted_ics, line_statuses, station_statuses
from ui import start_map


logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)
console = Console()


def first_run():

    with console.status("fetching line statuses...", spinner="dots"):
        cleaned_line_info = clean_line_statuses(line_statuses())

    with console.status("fetching station statuses...", spinner="dots"):
        cleaned_station_info = get_station_formatted_ics(station_statuses())

    console.print("starting map")
    start_map(cleaned_station_info, cleaned_line_info)


if __name__ == "__main__":
    console.print("welcome to lttm!")
    console.print("the london terminal train map")
    console.print("check out the [bold]README[/bold] for more info!")
    print("\n")
    if not env_exists():
        logger.warning(".env file not found. Making file...")
        logger.warning("Please get your api keys at https://api-portal.tfl.gov.uk/ , fill them in and restart lttm. ")
        sys.exit(1)
    first_run()

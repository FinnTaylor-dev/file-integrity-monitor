import os

# get the absolute path
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

MONITORING_FOLDER = os.path.join(SCRIPT_DIR, "tests")
DATA_DIR = os.path.join(SCRIPT_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)  # check if directory exists

HASH_FILE = os.path.join(DATA_DIR, "baseline.json")
LOG_FILE = os.path.join(DATA_DIR, "log.txt")


# ntfy implementation

NTFY_URL = "https://ntfy.sh/fim_cvrpPZ8EmGHXoZRG"

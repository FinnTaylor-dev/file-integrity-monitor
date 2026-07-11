import fcntl
import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime

import requests
from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

try:
    import config
except ImportError:
    print("Error: config.py not found or invalid.")
    sys.exit(1)


def notify(message):
    if config.NTFY_URL != "":
        print(message)
        requests.post(
            config.NTFY_URL,
            data=message,
            headers={
                "Title": "Unauthorized access detected",
                "Priority": "urgent",
                "Tags": "warning",
            },
        )

    else:
        print(message)


def calculate_hash(file_path):
    """Calculate the SHA-256 hash of a file

    Args:
        file_path: path ro file

    Returns:
        The SHA-256 hash as a hex string or None if error occurs.
    """
    if not os.access(file_path, os.R_OK):
        print(f"Error: No read permission for {file_path}")
        return None

    sha256 = hashlib.sha256()

    try:
        with open(file_path, "rb") as file:
            while chunk := file.read(4096):  # chunk is bytes.
                sha256.update(chunk)

        return sha256.hexdigest()

    except Exception as e:
        print(f"Error hashing {file_path}: {e}")
        return None


def load_old_hashes():
    if os.path.exists(config.HASH_FILE):
        try:
            with open(config.HASH_FILE, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading hashes: {e}")
            return {}
    return {}


def save_hashes(hashes):

    with open(config.HASH_FILE, "w") as file:
        fcntl.flock(file, fcntl.LOCK_EX)  # lock file
        json.dump(hashes, file, indent=4)
        fcntl.flock(file, fcntl.LOCK_UN)  # unlock file

    # create backup to ensure no data loss
    backup_path = f"{config.HASH_FILE}.backup"
    if (
        not os.path.exists(backup_path)
        or (time.time() - os.path.getmtime(backup_path)) > 86400
    ):  # every 24 hours
        shutil.copy2(config.HASH_FILE, backup_path)


def write_log(message):

    with open(config.LOG_FILE, "a") as log:
        log.write(f"{datetime.now()} - {message}\n")


class MonitorHandler(FileSystemEventHandler):
    def __init__(self):
        self.last_modified = {}

    def on_created(self, event):
        if event.is_directory:
            return

        file_path = event.src_path
        if not os.access(file_path, os.R_OK):
            print(f"Warning: No read permission for {file_path}")
            return

        alert = f"NEW FILE DETECTED: {os.path.basename(file_path)}"
        notify(alert)
        write_log(alert)

        current_hash = calculate_hash(file_path)
        if current_hash:
            old_hashes = load_old_hashes()
            old_hashes[file_path] = current_hash
            save_hashes(old_hashes)

    def on_modified(self, event):
        if event.is_directory:
            return

        file_path = event.src_path
        now = datetime.now()
        if file_path in self.last_modified and (
            now - self.last_modified[file_path]
        ) < timedelta(seconds=1):
            return
        self.last_modified[file_path] = now

        current_hash = calculate_hash(file_path)

        if current_hash is None:
            return

        old_hashes = load_old_hashes()

        if file_path in old_hashes:
            if old_hashes[file_path] != current_hash:
                alert = f"WARNING: {os.path.basename(file_path)} was modified!"

                notify(alert)

                write_log(alert)

        else:
            alert = f"NEW FILE DETECTED: {os.path.basename(file_path)}"

            notify(alert)

            write_log(alert)

        old_hashes[file_path] = current_hash

        save_hashes(old_hashes)

    def on_deleted(self, event):

        if event.is_directory:
            return

        file_path = event.src_path

        old_hashes = load_old_hashes()

        if file_path in old_hashes:
            alert = f"FILE DELETED: {os.path.basename(file_path)}"

            notify(alert)

            write_log(alert)

            del old_hashes[file_path]

            save_hashes(old_hashes)

    def on_moved(self, event):
        if event.is_directory:
            return
        old_path = event.src_path
        new_path = event.dest_path
        alert = f"FILE RENAMED/MOVED: {os.path.basename(old_path)} -> {os.path.basename(new_path)}"
        notify(alert)
        write_log(alert)


def create_baseline():
    hashes = {}
    try:
        for filename in os.listdir(config.MONITORING_FOLDER):
            file_path = os.path.join(config.MONITORING_FOLDER, filename)
            if os.path.isfile(file_path):
                file_hash = calculate_hash(file_path)
                if file_hash:
                    hashes[file_path] = file_hash
        save_hashes(hashes)
        print("Baseline created successfully.")
    except Exception as e:
        print(f"Error creating baseline: {e}")
        write_log(f"Baseline creation failed: {e}")


if __name__ == "__main__":
    print("Starting Real-Time File Integrity Monitor...")
    print("Monitoring folder:", config.MONITORING_FOLDER)
    if not os.path.exists(config.MONITORING_FOLDER):
        print(f"Error: Monitoring folder '{config.MONITORING_FOLDER}' does not exist.")
        sys.exit(1)
    try:
        create_baseline()

    except Exception as e:
        print(f"Error creating baseline: {e}")
        sys.exit(1)

    event_handler = MonitorHandler()
    observer = Observer()
    observer.schedule(event_handler, config.MONITORING_FOLDER, recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping server.")

    finally:
        observer.stop()
        observer.join()

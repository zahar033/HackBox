import json
import os
import sys

from PySide6.QtWidgets import QApplication

from database.database import Database
from ui.main_window import MainWindow
from ui.styles import DARK_THEME_QSS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "settings.json")


def load_settings() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        settings = json.load(f)

    settings["results_dir_nuclei"] = os.path.join(BASE_DIR, settings["results_dir"], "nuclei")
    settings["results_dir_logs"] = os.path.join(BASE_DIR, settings["results_dir"], "logs")
    settings["database"]["path"] = os.path.join(BASE_DIR, settings["database"]["path"])
    return settings


def main() -> None:
    settings = load_settings()
    database = Database(settings["database"]["path"])

    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_THEME_QSS)

    window = MainWindow(settings, database)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

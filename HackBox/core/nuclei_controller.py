import datetime
import os

from PySide6.QtCore import QObject, Signal

from core.process_manager import ProcessManager
from modules.nuclei import scanner, parser
from modules.nuclei.profiles import get_profile


class NucleiController(QObject):
    finding_found = Signal(dict)
    log_line = Signal(str)
    scan_started = Signal(str)
    scan_finished = Signal(int)
    scan_failed = Signal(str)

    def __init__(self, settings: dict, database, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.database = database
        self.process = ProcessManager(self)
        self.process.output_received.connect(self._on_output)
        self.process.error_received.connect(self._on_error)
        self.process.finished.connect(self._on_finished)

        self._buffer = ""
        self._scan_id = None
        self._raw_lines = []
        self._results_dir = settings.get("results_dir_nuclei")

    def is_running(self) -> bool:
        return self.process.is_running()

    def start_scan(self, target: str, profile_id: str, severities) -> None:
        nuclei_cfg = self.settings.get("nuclei", {})
        binary = nuclei_cfg.get("binary", "nuclei")

        if not ProcessManager.binary_available(binary):
            self.scan_failed.emit(
                f"Утиліту '{binary}' не знайдено в системі. Встанови nuclei, щоб сканувати."
            )
            return

        try:
            bin_name, args = scanner.build_command(
                target=target,
                profile_id=profile_id,
                severities=severities,
                binary=binary,
                templates_dir=nuclei_cfg.get("templates_dir") or None,
                rate_limit=nuclei_cfg.get("rate_limit"),
                timeout=nuclei_cfg.get("timeout"),
            )
        except ValueError as exc:
            self.scan_failed.emit(str(exc))
            return

        self._buffer = ""
        self._raw_lines = []
        started_at = datetime.datetime.now().isoformat(timespec="seconds")
        command_text = " ".join([bin_name] + args)

        self._scan_id = self.database.create_scan(
            tool="nuclei",
            target=target,
            command=command_text,
            profile=get_profile(profile_id)["label"],
            started_at=started_at,
        )

        self.scan_started.emit(command_text)
        self.process.start(bin_name, args)

    def stop_scan(self) -> None:
        self.process.stop()

    def _on_output(self, text: str) -> None:
        self._buffer += text
        *complete_lines, self._buffer = self._buffer.split("\n")
        for line in complete_lines:
            self._handle_line(line)

    def _on_error(self, text: str) -> None:
        for line in text.splitlines():
            if line.strip():
                self.log_line.emit(line)

    def _handle_line(self, line: str) -> None:
        if not line.strip():
            return
        self._raw_lines.append(line)
        finding = parser.parse_line(line)
        if finding:
            if self._scan_id is not None:
                self.database.add_finding(self._scan_id, finding)
            self.finding_found.emit(finding)
        else:
            self.log_line.emit(line)

    def _on_finished(self, exit_code: int) -> None:
        if self._buffer.strip():
            self._handle_line(self._buffer)
            self._buffer = ""

        finished_at = datetime.datetime.now().isoformat(timespec="seconds")
        status = "finished" if exit_code == 0 else "error"
        if self._scan_id is not None:
            self.database.finish_scan(self._scan_id, finished_at, status)
            self._save_raw_log()

        self.scan_finished.emit(exit_code)

    def _save_raw_log(self) -> None:
        if not self._results_dir:
            return
        os.makedirs(self._results_dir, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(self._results_dir, f"scan_{self._scan_id}_{timestamp}.jsonl")
        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(self._raw_lines))

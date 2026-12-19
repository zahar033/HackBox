import shutil

from PySide6.QtCore import QObject, QProcess, Signal


class ProcessManager(QObject):
    output_received = Signal(str)
    error_received = Signal(str)
    started = Signal()
    finished = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.process = QProcess(self)
        self.process.readyReadStandardOutput.connect(self._read_stdout)
        self.process.readyReadStandardError.connect(self._read_stderr)
        self.process.started.connect(self.started.emit)
        self.process.finished.connect(self._on_finished)

    def is_running(self) -> bool:
        return self.process.state() != QProcess.ProcessState.NotRunning

    def start(self, binary: str, args, use_sudo: bool = False) -> None:
        if self.is_running():
            raise RuntimeError("Процес вже виконується")

        if use_sudo:
            self.process.start("pkexec", [binary] + list(args))
        else:
            self.process.start(binary, list(args))

    def stop(self) -> None:
        if self.is_running():
            self.process.kill()

    @staticmethod
    def binary_available(binary: str) -> bool:
        return shutil.which(binary) is not None

    def _read_stdout(self) -> None:
        data = self.process.readAllStandardOutput()
        text = bytes(data).decode("utf-8", errors="replace")
        self.output_received.emit(text)

    def _read_stderr(self) -> None:
        data = self.process.readAllStandardError()
        text = bytes(data).decode("utf-8", errors="replace")
        self.error_received.emit(text)

    def _on_finished(self, exit_code, exit_status) -> None:
        self.finished.emit(exit_code)

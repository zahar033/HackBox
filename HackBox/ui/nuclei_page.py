from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QFrame, QScrollArea, QTextEdit,
)

from modules.nuclei.profiles import SEVERITIES, profile_choices

SEVERITY_COLORS = {
    "info": "#60a5fa",
    "low": "#34d399",
    "medium": "#fbbf24",
    "high": "#fb923c",
    "critical": "#f87171",
    "unknown": "#9ca3af",
}


class SeverityChip(QPushButton):
    def __init__(self, severity, parent=None):
        super().__init__(severity.capitalize(), parent)
        self.severity = severity
        self.setCheckable(True)
        color = SEVERITY_COLORS.get(severity, "#9ca3af")
        self.setStyleSheet(f"""
            QPushButton {{
                border: 1px solid {color};
                color: {color};
                border-radius: 10px;
                padding: 4px 12px;
                background: transparent;
            }}
            QPushButton:checked {{
                background: {color};
                color: #0f1115;
                font-weight: bold;
                border-color: {color};
            }}
        """)


class StatCard(QFrame):
    def __init__(self, title, color="#e5e7eb", parent=None):
        super().__init__(parent)
        self.setObjectName("statCard")
        layout = QVBoxLayout(self)
        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {color};")
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #9ca3af; font-size: 11px;")
        layout.addWidget(self.value_label)
        layout.addWidget(title_label)

    def set_value(self, value) -> None:
        self.value_label.setText(str(value))


class FindingCard(QFrame):
    def __init__(self, finding: dict, parent=None):
        super().__init__(parent)
        self.setObjectName("findingCard")
        color = SEVERITY_COLORS.get(finding.get("severity", "unknown"), "#9ca3af")

        layout = QVBoxLayout(self)

        top_row = QHBoxLayout()
        sev_label = QLabel(finding.get("severity", "unknown").upper())
        sev_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 11px;")
        top_row.addWidget(sev_label)
        top_row.addStretch()
        layout.addLayout(top_row)

        name_label = QLabel(finding.get("name", "Без назви"))
        name_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        name_label.setWordWrap(True)
        layout.addWidget(name_label)

        meta_parts = []
        if finding.get("matched_at"):
            meta_parts.append(finding["matched_at"])
        meta_parts.append(f"Шаблон: {finding.get('template_id', '—')}")
        meta_label = QLabel("  ·  ".join(meta_parts))
        meta_label.setStyleSheet("color: #9ca3af; font-size: 11px;")
        meta_label.setWordWrap(True)
        layout.addWidget(meta_label)


class NucleiPage(QWidget):
    def __init__(self, controller, parent=None):
        super().__init__(parent)
        self.controller = controller
        self.findings_count = {sev: 0 for sev in SEVERITIES}
        self.total_findings = 0

        self._build_ui()
        self._connect_controller()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setSpacing(12)

        header_row = QHBoxLayout()
        title = QLabel("HackBox / Nuclei Scanner")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        header_row.addWidget(title)
        header_row.addStretch()
        engine_badge = QLabel("Local engine")
        engine_badge.setObjectName("engineBadge")
        header_row.addWidget(engine_badge)
        root.addLayout(header_row)

        root.addWidget(self._section_label("TARGET (лабораторне середовище)"))
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("http://192.168.0.102")
        root.addWidget(self.target_input)

        root.addWidget(self._section_label("SCAN PROFILE"))
        self.profile_combo = QComboBox()
        for profile_id, label in profile_choices():
            self.profile_combo.addItem(label, profile_id)
        root.addWidget(self.profile_combo)

        root.addWidget(self._section_label("SEVERITY"))
        severity_row = QHBoxLayout()
        self.severity_chips = {}
        for sev in SEVERITIES:
            chip = SeverityChip(sev)
            if sev in ("high", "critical"):
                chip.setChecked(True)
            severity_row.addWidget(chip)
            self.severity_chips[sev] = chip
        severity_row.addStretch()
        root.addLayout(severity_row)

        buttons_row = QHBoxLayout()
        self.start_btn = QPushButton("Start scan")
        self.start_btn.setStyleSheet(
            "background:#16a34a; color:white; font-weight:bold; padding:8px; border-radius:6px;"
        )
        self.start_btn.clicked.connect(self._on_start_clicked)
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet("padding:8px; border-radius:6px;")
        self.stop_btn.clicked.connect(self._on_stop_clicked)
        buttons_row.addWidget(self.start_btn, stretch=1)
        buttons_row.addWidget(self.stop_btn, stretch=1)
        root.addLayout(buttons_row)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background-color: #2a2e37; max-height: 1px;")
        root.addWidget(divider)

        root.addWidget(self._section_label("SCAN RESULTS"))

        stats_row = QHBoxLayout()
        self.stat_total = StatCard("Findings")
        self.stat_high = StatCard("High", color="#fb923c")
        self.stat_critical = StatCard("Critical", color="#f87171")
        stats_row.addWidget(self.stat_total)
        stats_row.addWidget(self.stat_high)
        stats_row.addWidget(self.stat_critical)
        root.addLayout(stats_row)

        self.findings_container = QVBoxLayout()
        self.findings_container.setSpacing(8)
        self.findings_container.addStretch()
        findings_widget = QWidget()
        findings_widget.setLayout(self.findings_container)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(findings_widget)
        root.addWidget(scroll, stretch=1)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(80)
        self.log_text.setPlaceholderText("Журнал сканування (stderr, нерозпізнані рядки)...")
        root.addWidget(self.log_text)

    @staticmethod
    def _section_label(text: str) -> QLabel:
        label = QLabel(text)
        label.setStyleSheet("color: #9ca3af; font-size: 11px; letter-spacing: 1px;")
        return label

    def _connect_controller(self) -> None:
        self.controller.finding_found.connect(self._on_finding)
        self.controller.log_line.connect(self.log_text.append)
        self.controller.scan_started.connect(self._on_scan_started)
        self.controller.scan_finished.connect(self._on_scan_finished)
        self.controller.scan_failed.connect(self._on_scan_failed)

    def _on_start_clicked(self) -> None:
        target = self.target_input.text().strip()
        if not target:
            self.log_text.append("[Увага] Вкажи ціль перед запуском сканування.")
            return

        severities = [sev for sev, chip in self.severity_chips.items() if chip.isChecked()]
        if not severities:
            self.log_text.append("[Увага] Обери хоча б один рівень критичності.")
            return

        profile_id = self.profile_combo.currentData()
        self._reset_results()
        self.controller.start_scan(target, profile_id, severities)

    def _on_stop_clicked(self) -> None:
        self.controller.stop_scan()

    def _reset_results(self) -> None:
        self.findings_count = {sev: 0 for sev in SEVERITIES}
        self.total_findings = 0
        self._update_stats()
        while self.findings_container.count() > 1:
            item = self.findings_container.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.log_text.clear()

    def _update_stats(self) -> None:
        self.stat_total.set_value(self.total_findings)
        self.stat_high.set_value(self.findings_count.get("high", 0))
        self.stat_critical.set_value(self.findings_count.get("critical", 0))

    def _on_finding(self, finding: dict) -> None:
        self.total_findings += 1
        sev = finding.get("severity", "unknown")
        self.findings_count[sev] = self.findings_count.get(sev, 0) + 1
        self._update_stats()

        card = FindingCard(finding)
        self.findings_container.insertWidget(self.findings_container.count() - 1, card)

    def _on_scan_started(self, command_text: str) -> None:
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.log_text.append(f"Запускаю: {command_text}")

    def _on_scan_finished(self, exit_code: int) -> None:
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.log_text.append(f"--- Сканування завершено (код {exit_code}) ---")

    def _on_scan_failed(self, message: str) -> None:
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.log_text.append(f"[Помилка] {message}")

import datetime
import os

from PySide6.QtCore import Qt, QRect, QSize, QPoint
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLayout,
    QLabel, QPushButton, QFrame, QListWidget, QListWidgetItem, QTextEdit,
    QLineEdit, QCheckBox, QMessageBox, QScrollArea, QFileDialog, QSizePolicy,
    QStackedWidget,
)

from core.process_manager import ProcessManager
from core.nuclei_controller import NucleiController
from modules.common.tools_data import TOOLS_DATA
from ui.nuclei_page import NucleiPage

NUCLEI_GROUP = "Сканування вразливостей"
NUCLEI_TOOL = "nuclei"


class FlowLayout(QLayout):
    def __init__(self, parent=None, margin=0, h_spacing=6, v_spacing=6):
        super().__init__(parent)
        self._h_spacing = h_spacing
        self._v_spacing = v_spacing
        self._items = []
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item):
        self._items.append(item)

    def horizontalSpacing(self):
        return self._h_spacing

    def verticalSpacing(self):
        return self._v_spacing

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._do_layout(QRect(0, 0, width, 0), test_only=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._do_layout(rect, test_only=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        margins = self.contentsMargins()
        size += QSize(margins.left() + margins.right(), margins.top() + margins.bottom())
        return size

    def _do_layout(self, rect, test_only):
        left, top, right, bottom = self.getContentsMargins()
        effective_rect = rect.adjusted(left, top, -right, -bottom)
        x = effective_rect.x()
        y = effective_rect.y()
        line_height = 0

        for item in self._items:
            space_x = self._h_spacing
            space_y = self._v_spacing
            next_x = x + item.sizeHint().width() + space_x
            if next_x - space_x > effective_rect.right() and line_height > 0:
                x = effective_rect.x()
                y = y + line_height + space_y
                next_x = x + item.sizeHint().width() + space_x
                line_height = 0

            if not test_only:
                item.setGeometry(QRect(QPoint(x, y), item.sizeHint()))

            x = next_x
            line_height = max(line_height, item.sizeHint().height())

        return y + line_height - rect.y() + bottom


class MainWindow(QMainWindow):
    def __init__(self, settings: dict, database):
        super().__init__()
        self.settings = settings
        self.database = database
        self.setWindowTitle("HackBox")

        screen = QApplication.primaryScreen()
        available = screen.availableGeometry() if screen else QRect(0, 0, 1280, 720)
        width = max(900, min(1280, int(available.width() * 0.9)))
        height = max(600, min(800, int(available.height() * 0.9)))
        self.resize(width, height)
        self.setMinimumSize(900, 560)
        self.move(
            available.x() + (available.width() - width) // 2,
            available.y() + (available.height() - height) // 2,
        )

        self.process_manager = ProcessManager(self)
        self.process_manager.output_received.connect(self.read_output)
        self.process_manager.error_received.connect(self.read_error)
        self.process_manager.finished.connect(self.process_finished)

        self.current_group = None
        self.current_tool = None
        self.method_buttons = {}
        self.active_methods = set()
        self.run_binary = None
        self.run_args = []
        self.output_buffer = []

        self.nuclei_controller = NucleiController(settings, database, self)
        self.nuclei_page = NucleiPage(self.nuclei_controller)

        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)

        root.addWidget(self.build_left_panel())

        v_line = QFrame()
        v_line.setFrameShape(QFrame.Shape.VLine)
        v_line.setFrameShadow(QFrame.Shadow.Sunken)
        v_line.setStyleSheet("background-color: #2a2e37; max-width: 1px;")
        root.addWidget(v_line)

        right_content = QWidget()
        right_content.setLayout(self.build_generic_panel())

        self.generic_scroll = QScrollArea()
        self.generic_scroll.setWidgetResizable(True)
        self.generic_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.generic_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.generic_scroll.setWidget(right_content)

        self.stack = QStackedWidget()
        self.stack.addWidget(self.generic_scroll)
        self.stack.addWidget(self.nuclei_page)

        root.addWidget(self.stack, stretch=1)

    def build_left_panel(self):
        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title = QLabel("Інструменти")
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        left_layout.addWidget(title)

        self.tool_list = QListWidget()
        self.tool_list.itemClicked.connect(self.on_tool_selected)

        for group_name, tools in TOOLS_DATA.items():
            self._add_group_to_list(group_name, tools)

        self._add_group_to_list(
            NUCLEI_GROUP,
            {NUCLEI_TOOL: {"desc": "Сканер вразливостей на базі шаблонів nuclei"}},
        )

        left_layout.addWidget(self.tool_list)
        left_layout.addStretch()

        version = QLabel("HackBox version Alpha 0.2.0")
        version.setStyleSheet("color: #6b7280; font-size: 11px;")
        left_layout.addWidget(version)

        left_widget = QWidget()
        left_widget.setFixedWidth(260)
        left_widget.setLayout(left_layout)
        return left_widget

    def _add_group_to_list(self, group_name, tools):
        header = QListWidgetItem(f"— {group_name} —")
        header.setFlags(Qt.ItemFlag.NoItemFlags)
        header.setForeground(Qt.GlobalColor.gray)
        self.tool_list.addItem(header)

        for tool_name, tool_data in tools.items():
            item = QListWidgetItem(f"  {tool_name}")
            item.setToolTip(tool_data["desc"])
            item.setData(Qt.ItemDataRole.UserRole, (group_name, tool_name))
            self.tool_list.addItem(item)

    def build_generic_panel(self):
        self.right_layout = QVBoxLayout()

        top_row = QHBoxLayout()
        self.tool_title = QLabel("Оберіть інструмент зліва")
        self.tool_title.setStyleSheet("font-weight: bold; font-size: 16px;")
        top_row.addWidget(self.tool_title)
        top_row.addStretch()

        self.command_preview = QLineEdit()
        self.command_preview.setReadOnly(True)
        self.command_preview.setPlaceholderText("Команда з'явиться тут...")
        self.command_preview.setMinimumWidth(380)
        top_row.addWidget(self.command_preview)

        copy_btn = QPushButton("Копіювати")
        copy_btn.clicked.connect(self.copy_command)
        top_row.addWidget(copy_btn)

        self.right_layout.addLayout(top_row)

        self.methods_container = QVBoxLayout()
        self.right_layout.addLayout(self.methods_container)
        self.methods_row_widget = None

        self.examples_text = QTextEdit()
        self.examples_text.setReadOnly(True)
        self.examples_text.setMaximumHeight(110)
        self.examples_text.setStyleSheet("font-family: monospace; font-size: 11px; color: #9ca3af;")
        self.examples_text.setVisible(False)
        self.right_layout.addWidget(self.examples_text)

        options_row = QHBoxLayout()
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("ціль (IP / хост / файл)")
        self.target_input.textChanged.connect(self.update_command_preview)
        options_row.addWidget(self.target_input)

        self.browse_btn = QPushButton("Огляд...")
        self.browse_btn.setToolTip("Обрати файл через файловий провідник")
        self.browse_btn.clicked.connect(self.browse_file)
        self.browse_btn.setVisible(False)
        options_row.addWidget(self.browse_btn)

        self.sudo_checkbox = QCheckBox("Запустити з правами адміністратора (sudo)")
        self.sudo_checkbox.stateChanged.connect(self.update_command_preview)
        options_row.addWidget(self.sudo_checkbox)
        self.right_layout.addLayout(options_row)

        self.run_btn = QPushButton("Запустити")
        self.run_btn.setEnabled(False)
        self.run_btn.setStyleSheet(
            "background:#2563eb; color:white; font-weight:bold; padding:8px; border-radius:6px;"
        )
        self.run_btn.clicked.connect(self.run_current_tool)
        self.right_layout.addWidget(self.run_btn)

        output_label = QLabel("Результат:")
        self.right_layout.addWidget(output_label)

        self.content_text = QTextEdit()
        self.content_text.setReadOnly(True)
        self.content_text.setMinimumHeight(220)
        self.right_layout.addWidget(self.content_text)

        return self.right_layout

    def on_tool_selected(self, item):
        data = item.data(Qt.ItemDataRole.UserRole)
        if not data:
            return

        group_name, tool_name = data

        if group_name == NUCLEI_GROUP:
            self.stack.setCurrentWidget(self.nuclei_page)
            return

        self.stack.setCurrentWidget(self.generic_scroll)
        self.current_group = group_name
        self.current_tool = tool_name
        self.active_methods = set()

        tool_data = TOOLS_DATA[group_name][tool_name]
        self.tool_title.setText(f"{tool_name} — {tool_data['desc']}")

        if self.methods_row_widget is not None:
            self.methods_container.removeWidget(self.methods_row_widget)
            self.methods_row_widget.setParent(None)
            self.methods_row_widget.deleteLater()
            self.methods_row_widget = None
        self.method_buttons = {}

        methods_row_widget = QWidget()
        methods_row = FlowLayout(margin=0, h_spacing=6, v_spacing=6)
        methods_row_widget.setLayout(methods_row)

        for method in tool_data["methods"]:
            btn = QPushButton(method["label"])
            btn.setCheckable(True)
            btn.setToolTip(method["desc"])
            btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
            btn.clicked.connect(lambda checked, m=method: self.toggle_method(m, checked))
            methods_row.addWidget(btn)
            self.method_buttons[method["id"]] = btn

        self.methods_container.addWidget(methods_row_widget)
        self.methods_row_widget = methods_row_widget

        examples = tool_data.get("examples")
        if examples:
            self.examples_text.setPlainText(examples)
            self.examples_text.setVisible(True)
        else:
            self.examples_text.clear()
            self.examples_text.setVisible(False)

        if tool_data.get("needs_target"):
            self.target_input.setVisible(True)
            self.target_input.setPlaceholderText(tool_data.get("target_placeholder", "ціль"))
            self.target_input.clear()
        else:
            self.target_input.setVisible(False)

        self.browse_btn.setVisible(bool(tool_data.get("file_browse")))

        binary = tool_data["binary"]
        if not ProcessManager.binary_available(binary):
            self.content_text.append(
                f"[Увага] Утиліту '{binary}' не знайдено в системі (PATH). "
                f"Встанови її, щоб запустити цей інструмент.\n"
            )

        self.run_btn.setEnabled(True)
        self.update_command_preview()

    def toggle_method(self, method, checked):
        method_id = method["id"]
        if checked:
            self.active_methods.add(method_id)
        else:
            self.active_methods.discard(method_id)

        for other_id, other_btn in self.method_buttons.items():
            if other_id == method_id:
                continue
            other_method = self._find_method(other_id)
            conflicts_with_active = any(
                other_id in self._find_method(active_id).get("conflicts", [])
                or active_id in other_method.get("conflicts", [])
                for active_id in self.active_methods
            )
            other_btn.setEnabled(not conflicts_with_active)

        if method.get("sudo"):
            self.sudo_checkbox.setChecked(checked or self.sudo_checkbox.isChecked())

        self.update_command_preview()

    def _find_method(self, method_id):
        tool_data = TOOLS_DATA[self.current_group][self.current_tool]
        for m in tool_data["methods"]:
            if m["id"] == method_id:
                return m
        return {}

    def build_command(self):
        if not self.current_tool:
            return None, [], False

        tool_data = TOOLS_DATA[self.current_group][self.current_tool]
        args = []
        for method_id in self.active_methods:
            method = self._find_method(method_id)
            args.extend(method["flag"].split())

        if tool_data.get("needs_target"):
            target = self.target_input.text().strip()
            if target:
                if "target_flag" in tool_data:
                    args.extend([tool_data["target_flag"], target])
                else:
                    args.append(target)

        binary = tool_data["binary"]
        needs_sudo = bool(tool_data.get("sudo") or self.sudo_checkbox.isChecked())

        return binary, args, needs_sudo

    def update_command_preview(self):
        binary, args, needs_sudo = self.build_command()
        if binary:
            prefix = "pkexec " if needs_sudo else ""
            self.command_preview.setText(prefix + " ".join([binary] + args))
        else:
            self.command_preview.clear()

    def copy_command(self):
        QApplication.clipboard().setText(self.command_preview.text())

    def browse_file(self):
        start_dir = os.path.expanduser("~")
        path, _ = QFileDialog.getOpenFileName(self, "Обрати файл", start_dir, "Усі файли (*)")
        if path:
            self.target_input.setText(path)

    def run_current_tool(self):
        if self.process_manager.is_running():
            QMessageBox.warning(self, "HackBox", "Процес вже виконується.")
            return

        binary, args, needs_sudo = self.build_command()
        if not binary:
            return

        self.run_binary = binary
        self.run_args = args
        self.output_buffer = []

        self.content_text.clear()
        prefix = "pkexec " if needs_sudo else ""
        self.content_text.append(f"Запускаю: {prefix}{binary} {' '.join(args)}\n")
        self.run_btn.setEnabled(False)

        self.process_manager.start(binary, args, use_sudo=needs_sudo)

    def read_error(self, text):
        self.content_text.append(text)
        self.output_buffer.append(text)

    def read_output(self, text):
        self.content_text.append(text)
        self.output_buffer.append(text)

    def process_finished(self, exit_code):
        self.content_text.append(f"\n--- {self.current_tool} завершив роботу (код {exit_code}) ---")
        self.run_btn.setEnabled(True)
        self.save_log()

    def save_log(self):
        logs_dir = self.settings.get("results_dir_logs")
        os.makedirs(logs_dir, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(logs_dir, f"{self.current_tool}_{timestamp}.txt")
        full_command = f"{self.run_binary} {' '.join(self.run_args)}"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"Утиліта: {self.current_tool}\n")
            f.write(f"Команда: {full_command}\n")
            f.write(f"Час: {timestamp}\n")
            f.write("-" * 40 + "\n")
            f.write("".join(self.output_buffer))
        self.content_text.append(f"[Лог збережено: {filename}]")

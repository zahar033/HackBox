DARK_THEME_QSS = """
QWidget {
    background-color: #0f1115;
    color: #e5e7eb;
    font-family: "Segoe UI", "Noto Sans", sans-serif;
    font-size: 12px;
}

QMainWindow {
    background-color: #0f1115;
}

QListWidget, QTextEdit, QLineEdit, QComboBox {
    background-color: #181b21;
    border: 1px solid #2a2e37;
    border-radius: 6px;
    padding: 4px;
    selection-background-color: #2563eb;
}

QComboBox::drop-down {
    border: none;
}

QPushButton {
    background-color: #1f232b;
    border: 1px solid #2a2e37;
    border-radius: 6px;
    padding: 6px 10px;
}

QPushButton:hover {
    background-color: #272b34;
}

QPushButton:pressed {
    background-color: #2a2e37;
}

QPushButton:checked {
    background-color: #2563eb;
    border-color: #2563eb;
    color: white;
}

QPushButton:disabled {
    color: #6b7280;
    background-color: #15171c;
}

QLabel#engineBadge {
    color: #34d399;
    border: 1px solid #34d399;
    border-radius: 8px;
    padding: 2px 10px;
}

QFrame#statCard, QFrame#findingCard {
    background-color: #181b21;
    border: 1px solid #2a2e37;
    border-radius: 8px;
}

QScrollArea {
    border: none;
    background: transparent;
}

QScrollArea > QWidget > QWidget {
    background: transparent;
}
"""

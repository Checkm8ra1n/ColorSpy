from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QApplication
from PySide6.QtCore import Qt


class OverlayWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.frozen = False

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(180, 80)

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - 200, 40)

        layout = QVBoxLayout()
        layout.setContentsMargins(10, 8, 10, 8)

        self.hex_label = QLabel("#FFFFFF")
        self.rgb_label = QLabel("255, 255, 255")

        self.hex_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.rgb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.hex_label)
        layout.addWidget(self.rgb_label)

        self.setLayout(layout)

        self.apply_style(255, 255, 255)

    def update_color(self, r, g, b, hex_color):
        self.hex_label.setText(hex_color)
        self.rgb_label.setText(f"{r}, {g}, {b}")
        self.apply_style(r, g, b)

    def set_frozen(self, frozen):
        self.frozen = frozen

    def apply_style(self, r, g, b):
        brightness = (r * 299 + g * 587 + b * 114) / 1000
        text_color = "#000000" if brightness > 128 else "#FFFFFF"

        border = "3px solid red" if self.frozen else "none"

        self.setStyleSheet(f"""
            QWidget {{
                background-color: rgb({r}, {g}, {b});
                border-radius: 12px;
                border: {border};
            }}
            QLabel {{
                color: {text_color};
                font-family: Menlo;
            }}
        """)

        self.hex_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        self.rgb_label.setStyleSheet("font-size: 12px;")
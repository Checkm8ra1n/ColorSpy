import sys
import platform
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QCursor, QIcon, QAction
from PySide6.QtCore import QThread, Signal
import mss

from pynput import keyboard
from overlay import OverlayWidget


class ColorWorker(QThread):
    color_ready = Signal(int, int, int, str)

    def __init__(self):
        super().__init__()
        self.running = True
        self.frozen = False
        self.sct = mss.mss()

    def run(self):
        while self.running:
            if not self.frozen:
                try:
                    pos = QCursor.pos()
                    x, y = pos.x(), pos.y()

                    monitor = {"top": y, "left": x, "width": 1, "height": 1}
                    img = self.sct.grab(monitor)
                    r, g, b = img.pixel(0, 0)
                    hex_color = '#%02X%02X%02X' % (r, g, b)

                    self.color_ready.emit(r, g, b, hex_color)
                except Exception:
                    pass

            self.msleep(30)

    def toggle_freeze(self):
        self.frozen = not self.frozen


class ColorSpyApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)

        # Overlay
        self.overlay = OverlayWidget()
        self.overlay.show()

        # Worker
        self.worker = ColorWorker()
        self.worker.color_ready.connect(self.overlay.update_color)
        self.worker.start()

        # Tray
        self.tray = QSystemTrayIcon(QIcon.fromTheme("applications-graphics"))
        self.menu = QMenu()

        self.freeze_action = QAction("Freeze / Unfreeze")
        self.quit_action = QAction("Quit")

        self.freeze_action.triggered.connect(self.toggle_freeze)
        self.quit_action.triggered.connect(self.quit)

        self.menu.addAction(self.freeze_action)
        self.menu.addSeparator()
        self.menu.addAction(self.quit_action)

        self.tray.setContextMenu(self.menu)
        self.tray.setToolTip("ColorSpy")
        self.tray.show()

        # 🔥 HOTKEY GLOBALI
        self.setup_hotkeys()

    def setup_hotkeys(self):
        system = platform.system()

        if system == "Darwin":
            combo = {
                keyboard.Key.cmd,
                keyboard.Key.alt,
                keyboard.KeyCode.from_char('f')
            }
        else:
            combo = {
                keyboard.Key.ctrl,
                keyboard.Key.alt,
                keyboard.KeyCode.from_char('f')
            }

        self.current_keys = set()

        def on_press(key):
            if key in combo:
                self.current_keys.add(key)
            if all(k in self.current_keys for k in combo):
                self.toggle_freeze()

        def on_release(key):
            if key in self.current_keys:
                self.current_keys.remove(key)

        self.listener = keyboard.Listener(
            on_press=on_press,
            on_release=on_release
        )
        self.listener.start()

    def toggle_freeze(self):
        self.worker.toggle_freeze()
        self.overlay.set_frozen(self.worker.frozen)

    def quit(self):
        self.worker.running = False
        self.worker.quit()
        self.worker.wait()

        if hasattr(self, "listener"):
            self.listener.stop()

        self.app.quit()

    def run(self):
        sys.exit(self.app.exec())


if __name__ == "__main__":
    ColorSpyApp().run()
import sys
import requests
import webbrowser
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QMessageBox, QListWidget, QSystemTrayIcon, QMenu
)
from PySide6.QtGui import QFont, QPalette, QColor, QIcon
from PySide6.QtCore import Qt, QTimer, QDateTime

API_BASE = "https://api.jikan.moe/v4/anime"

class CyberAnimeUpdater(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡ Cyber Anime Updater ⚡")
        self.setGeometry(150, 150, 800, 600)
        self.setWindowIcon(QIcon("anime_icon.png"))  # Add your icon

        # Neon Colors
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#0a0f1c"))
        palette.setColor(QPalette.WindowText, Qt.white)
        self.setPalette(palette)
        self.setFont(QFont("Consolas", 12))

        # Central Widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        layout.setSpacing(10)

        # Animated Title
        self.title = QLabel("⚡ Cyber Anime Updater ⚡")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Consolas", 26, QFont.Bold))
        self.title_colors = ["#00ffff", "#ff00ff", "#ff0044", "#00ff88"]
        self.title_index = 0
        self.animate_title_color()
        layout.addWidget(self.title)

        # Search Box
        self.input = QLineEdit()
        self.input.setPlaceholderText("Search Anime (e.g., Naruto)")
        self.input.setStyleSheet("""
            QLineEdit { background-color: #101524; color: #00ffff; padding: 8px; border: 2px solid #ff0044; border-radius: 8px; }
            QLineEdit:focus { border: 2px solid #00ffff; }
        """)
        layout.addWidget(self.input)

        # Search Button
        self.search_btn = QPushButton("Search & Show Trailer")
        self.search_btn.setStyleSheet("""
            QPushButton { background-color: #ff0044; color: white; border-radius: 10px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #00ffff; color: black; }
            QPushButton:pressed { background-color: #ff00aa; }
        """)
        self.search_btn.clicked.connect(self.search_anime)
        layout.addWidget(self.search_btn)

        # Result Feed
        self.feed = QListWidget()
        self.feed.setStyleSheet("""
            QListWidget { background-color: #0f1628; color: #00ff88; border: 2px solid #00ffff; border-radius: 8px; padding: 5px; }
        """)
        self.feed.itemClicked.connect(self.open_trailer)
        layout.addWidget(self.feed)

        central.setLayout(layout)

        # Tray Icon for Notifications
        self.tray = QSystemTrayIcon(QIcon("anime_icon.png"), self)
        self.tray.setVisible(True)
        tray_menu = QMenu()
        tray_menu.addAction("Quit", self.close)
        self.tray.setContextMenu(tray_menu)

        # Auto-update timer (checks every 60 seconds for demo; can increase)
        self.timer = QTimer()
        self.timer.timeout.connect(self.fetch_updates)
        self.timer.start(60000)

        self.followed_anime = {}  # title: trailer_url

    def animate_title_color(self):
        self.title.setStyleSheet(f"color: {self.title_colors[self.title_index]}; font-weight: bold;")
        self.title_index = (self.title_index + 1) % len(self.title_colors)
        QTimer.singleShot(500, self.animate_title_color)

    def search_anime(self):
        query = self.input.text().strip()
        if not query:
            QMessageBox.warning(self, "Input Error", "Enter an anime title")
            return
        try:
            url = f"{API_BASE}?q={query}&limit=1"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            if not data["data"]:
                QMessageBox.information(self, "No Results", "No anime found")
                return
            anime = data["data"][0]
            title = anime.get("title", "N/A")
            trailer_url = anime.get("trailer", {}).get("url", "")
            self.followed_anime[title] = trailer_url or "https://www.youtube.com"
            self.feed.addItem(f"{title} - Click to watch trailer")
        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "API Error", str(e))

    def open_trailer(self, item):
        title = item.text().split(" - ")[0]
        trailer = self.followed_anime.get(title, "")
        if trailer:
            webbrowser.open(trailer)

    def fetch_updates(self):
        # For demo, notify followed anime (in real app, check episode release dates via API)
        for title in self.followed_anime:
            self.tray.showMessage("Anime Update", f"New update for {title}!", QSystemTrayIcon.Information, 5000)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CyberAnimeUpdater()
    window.show()
    sys.exit(app.exec())
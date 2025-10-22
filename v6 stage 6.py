import sys
import requests
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QHBoxLayout, QGridLayout, QScrollArea, QFrame, QMessageBox
)
from PySide6.QtGui import QFont, QPalette, QColor, QPixmap, QCursor
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWebEngineWidgets import QWebEngineView
import re

API_BASE = "https://api.jikan.moe/v4/anime"


class TrailerWindow(QMainWindow):
    def __init__(self, trailer_url):
        super().__init__()
        self.setWindowTitle("Anime Trailer")
        self.setGeometry(250, 200, 850, 480)
        self.setWindowFlag(Qt.Window)
        self.setStyleSheet(
            "background-color: #0a0f1c; border: 4px solid #00ffff; border-radius: 12px;"
        )

        # Close Button
        self.close_btn = QPushButton("✕", self)
        self.close_btn.setStyleSheet(
            """
            QPushButton {
                color: #ff0044; 
                background-color: transparent; 
                font-size: 18px; 
                font-weight: bold; 
            }
            QPushButton:hover { color: #00ffff; }
        """
        )
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.move(self.width() - 40, 10)
        self.close_btn.clicked.connect(self.close)

        # Trailer Player
        self.trailer = QWebEngineView(self)
        self.trailer.setGeometry(10, 50, self.width() - 20, self.height() - 60)
        self.trailer.setStyleSheet("border-radius:10px;")

        # If it's a YouTube URL, embed in iframe for autoplay
        if trailer_url and "youtube.com" in trailer_url:
            match = re.search(r"(?:v=|be/)([a-zA-Z0-9_-]{11})", trailer_url)
            video_id = match.group(1) if match else None
            if video_id:
                html = f"""
                <html>
                    <body style="margin:0; background-color:#000;">
                        <iframe width="100%" height="100%" 
                            src="https://www.youtube.com/embed/{video_id}?autoplay=1&controls=1"
                            frameborder="0" allow="autoplay; encrypted-media" allowfullscreen>
                        </iframe>
                    </body>
                </html>
                """
                self.trailer.setHtml(html)
            else:
                self.trailer.setUrl(trailer_url)
        else:
            self.trailer.setUrl(trailer_url)

        self.show()


class CyberAnimeHub(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡ Cyber Anime Hub ⚡")
        self.setGeometry(100, 100, 1000, 750)

        # Cyber-neon palette
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#0a0f1c"))
        palette.setColor(QPalette.WindowText, Qt.white)
        self.setPalette(palette)
        self.setFont(QFont("Consolas", 12))

        # Central Widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)

        # Dashboard Bar (Buttons)
        dashboard_layout = QHBoxLayout()
        self.exit_btn = QPushButton("Exit")
        self.exit_btn.setStyleSheet(self.button_style())
        self.exit_btn.clicked.connect(self.close)
        self.about_btn = QPushButton("About")
        self.about_btn.setStyleSheet(self.button_style())
        self.about_btn.clicked.connect(self.show_about)
        dashboard_layout.addWidget(self.exit_btn)
        dashboard_layout.addWidget(self.about_btn)
        dashboard_layout.addStretch()
        main_layout.addLayout(dashboard_layout)

        # Animated Title
        self.title = QLabel("⚡ Cyber Anime Hub ⚡")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Consolas", 28, QFont.Bold))
        self.title_colors = ["#00ffff", "#ff00ff", "#ff0044", "#00ff88"]
        self.title_index = 0
        self.animate_title()
        main_layout.addWidget(self.title)

        # Search Bar
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search Anime (e.g. Naruto)")
        self.search_input.setStyleSheet(
            """
            QLineEdit {background-color:#101524;color:#00ffff;padding:8px;border:2px solid #ff0044;border-radius:8px;}
            QLineEdit:focus {border:2px solid #00ffff;}
        """
        )
        self.search_btn = QPushButton("Search")
        self.search_btn.setStyleSheet(self.button_style())
        self.search_btn.clicked.connect(self.search_anime)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)
        main_layout.addLayout(search_layout)

        # Scrollable Anime Grid
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.scroll_content.setLayout(self.grid_layout)
        self.scroll_area.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll_area)

        central.setLayout(main_layout)

        # Store anime: title -> trailer_url
        self.followed_anime = {}

        # Auto-fetch latest anime every 60 seconds
        self.timer = QTimer()
        self.timer.timeout.connect(self.fetch_latest_anime)
        self.timer.start(60000)
        self.fetch_latest_anime()

    def button_style(self):
        return """
            QPushButton {
                background-color:#ff0044;color:white;border-radius:8px;padding:6px;font-weight:bold;
            }
            QPushButton:hover {
                background-color:#00ffff;color:black;
            }
        """

    def animate_title(self):
        self.title.setStyleSheet(
            f"color:{self.title_colors[self.title_index]}; font-weight:bold;"
        )
        self.title_index = (self.title_index + 1) % len(self.title_colors)
        QTimer.singleShot(500, self.animate_title)

    def show_about(self):
        QMessageBox.information(
            self, "About", "Cyber Anime Hub\nPowered by Jikan API\nAll content is free and legal."
        )

    def fetch_latest_anime(self):
        try:
            url = f"{API_BASE}?order_by=popularity&sort=desc&limit=12"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_anime_grid(data["data"])
        except Exception as e:
            QMessageBox.critical(self, "API Error", str(e))

    def search_anime(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "Input Error", "Enter an anime title to search")
            return
        try:
            url = f"{API_BASE}?q={query}&limit=12"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_anime_grid(data["data"])
        except Exception as e:
            QMessageBox.critical(self, "API Error", str(e))

    def display_anime_grid(self, anime_list):
        # Clear previous grid
        for i in reversed(range(self.grid_layout.count())):
            widget = self.grid_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        self.followed_anime.clear()

        for index, anime in enumerate(anime_list):
            row = index // 4
            col = index % 4

            # Anime Frame
            frame = QFrame()
            frame.setStyleSheet(
                "background-color:#101524;border:2px solid #00ffff;border-radius:10px;"
            )
            frame_layout = QVBoxLayout()
            frame_layout.setAlignment(Qt.AlignCenter)

            # Poster
            img_url = anime.get("images", {}).get("jpg", {}).get("image_url", "")
            pixmap = QPixmap()
            try:
                img_data = requests.get(img_url).content
                pixmap.loadFromData(img_data)
            except:
                pass
            poster = QLabel()
            poster.setPixmap(
                pixmap.scaled(180, 250, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            frame_layout.addWidget(poster)

            # Title Label
            title = anime.get("title", "N/A")
            trailer_url = anime.get("trailer", {}).get("url")
            if trailer_url is None:
                trailer_url = "https://www.youtube.com"

            self.followed_anime[title] = trailer_url
            title_label = QLabel(title)
            title_label.setWordWrap(True)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("color:#00ff88;font-weight:bold;")
            frame_layout.addWidget(title_label)

            # Clickable frame
            frame.setLayout(frame_layout)
            frame.setCursor(QCursor(Qt.PointingHandCursor))
            frame.mousePressEvent = lambda e, t=title: self.open_trailer_popup(t)

            self.grid_layout.addWidget(frame, row, col)

    def open_trailer_popup(self, title):
        trailer_url = self.followed_anime.get(title, "https://www.youtube.com")
        self.trailer_popup = TrailerWindow(trailer_url)
        self.trailer_popup.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CyberAnimeHub()
    window.show()
    sys.exit(app.exec())
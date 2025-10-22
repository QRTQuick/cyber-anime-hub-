import sys
import requests
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QHBoxLayout, QGridLayout, QScrollArea, QFrame, QMessageBox
)
from PySide6.QtGui import QFont, QPalette, QColor, QPixmap, QCursor
from PySide6.QtCore import Qt, QTimer

API_BASE = "https://api.jikan.moe/v4/anime"

class AnimeDetailWindow(QMainWindow):
    def __init__(self, anime_data):
        super().__init__()
        self.setWindowTitle(anime_data.get("title", "Anime Details"))
        self.setGeometry(250, 150, 900, 600)
        self.setStyleSheet("background-color:#0a0f1c; color:white;")

        central = QWidget()
        layout = QVBoxLayout()
        central.setLayout(layout)
        self.setCentralWidget(central)

        # Title
        title_label = QLabel(anime_data.get("title", "N/A"))
        title_label.setFont(QFont("Consolas", 22, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color:#00ff88;")
        layout.addWidget(title_label)

        # Poster
        poster_label = QLabel()
        pixmap = QPixmap()
        try:
            img_url = anime_data.get("images", {}).get("jpg", {}).get("image_url", "")
            img_data = requests.get(img_url).content
            pixmap.loadFromData(img_data)
        except:
            pass
        poster_label.setPixmap(pixmap.scaled(250, 350, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        poster_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(poster_label)

        # Synopsis
        synopsis = anime_data.get("synopsis", "No synopsis available.")
        synopsis_label = QLabel(synopsis)
        synopsis_label.setWordWrap(True)
        synopsis_label.setAlignment(Qt.AlignTop)
        synopsis_label.setStyleSheet("color:#00ffff;")
        layout.addWidget(synopsis_label)

        # Info row
        info_text = (
            f"Episodes: {anime_data.get('episodes', 'N/A')} | "
            f"Score: {anime_data.get('score', 'N/A')} | "
            f"Status: {anime_data.get('status', 'N/A')} | "
            f"Release: {anime_data.get('aired', {}).get('string', 'N/A')}"
        )
        info_label = QLabel(info_text)
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("color:#ff00ff; font-weight:bold;")
        layout.addWidget(info_label)

        # Genres
        genres = ", ".join([g["name"] for g in anime_data.get("genres", [])])
        genres_label = QLabel(f"Genres: {genres if genres else 'N/A'}")
        genres_label.setAlignment(Qt.AlignCenter)
        genres_label.setStyleSheet("color:#ff0044;")
        layout.addWidget(genres_label)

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

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout()
        main_layout.setSpacing(10)
        central.setLayout(main_layout)

        # Dashboard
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

        # Category Buttons
        category_layout = QHBoxLayout()
        self.latest_btn = QPushButton("Latest Anime")
        self.latest_btn.setStyleSheet(self.button_style())
        self.latest_btn.clicked.connect(self.fetch_latest_anime)
        self.upcoming_btn = QPushButton("Upcoming Anime")
        self.upcoming_btn.setStyleSheet(self.button_style())
        self.upcoming_btn.clicked.connect(self.fetch_upcoming_anime)
        self.popular_btn = QPushButton("Popular Anime")
        self.popular_btn.setStyleSheet(self.button_style())
        self.popular_btn.clicked.connect(self.fetch_popular_anime)
        category_layout.addWidget(self.latest_btn)
        category_layout.addWidget(self.upcoming_btn)
        category_layout.addWidget(self.popular_btn)
        main_layout.addLayout(category_layout)

        # Part 2 continued...
        # Search Bar
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search Anime (e.g. Naruto)")
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color:#101524;
                color:#00ffff;
                padding:8px;
                border:2px solid #ff0044;
                border-radius:8px;
            }
            QLineEdit:focus { border:2px solid #00ffff; }
        """)
        self.search_btn = QPushButton("Search")
        self.search_btn.setStyleSheet(self.button_style())
        self.search_btn.clicked.connect(self.search_anime)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)
        central.layout().addLayout(search_layout)

        # Scrollable Anime Grid
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.scroll_content.setLayout(self.grid_layout)
        self.scroll_area.setWidget(self.scroll_content)
        central.layout().addWidget(self.scroll_area)

        # Store anime data
        self.anime_data_store = []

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

    def show_about(self):
            about_text = """
                ⚡ Cyber Anime Hub ⚡

                Welcome to Cyber Anime Hub! This app is designed to help anime fans
                discover, search, and explore information about the latest, upcoming,
                and most popular anime, all sourced legally from the Jikan API.

            Features:
            - Browse currently airing, upcoming, and popular anime
            - Search for any anime by title
            - View anime details: episodes, score, status, genres, release dates

            Terms & Conditions:
            1. All content displayed is for informational and personal use only.
            2. This app does NOT host or stream any anime videos.
            3. Users are responsible for complying with their local copyright laws.
            4. The app fetches data from the public Jikan API (MyAnimeList).

            Thank you for using Cyber Anime Hub! Enjoy exploring anime safely.
            """
            QMessageBox.information(self, "About & Terms", about_text)

    # ---------------- API Fetch Methods ----------------

    def fetch_latest_anime(self):
        try:
            url = "https://api.jikan.moe/v4/seasons/now"  # Currently airing anime
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_anime_grid(data["data"])
        except Exception as e:
            QMessageBox.critical(self, "API Error", str(e))

    def fetch_upcoming_anime(self):
        try:
            url = "https://api.jikan.moe/v4/seasons/upcoming"  # Upcoming anime
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_anime_grid(data["data"])
        except Exception as e:
            QMessageBox.critical(self, "API Error", str(e))

    def fetch_popular_anime(self):
        try:
            url = f"{API_BASE}?order_by=popularity&sort=desc&limit=12"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            self.display_anime_grid(data["data"])
        except Exception as e:
            QMessageBox.critical(self, "API Error", str(e))

    # ---------------- Search & Display ----------------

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

        self.anime_data_store = anime_list

        for index, anime in enumerate(anime_list):
            row = index // 4
            col = index % 4

            frame = QFrame()
            frame.setStyleSheet("background-color:#101524;border:2px solid #00ffff;border-radius:10px;")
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
            poster.setPixmap(pixmap.scaled(180, 250, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            frame_layout.addWidget(poster)

            # Title
            title = anime.get("title", "N/A")
            title_label = QLabel(title)
            title_label.setWordWrap(True)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("color:#00ff88;font-weight:bold;")
            frame_layout.addWidget(title_label)

            # Episodes, status, score
            info_text = (
                f"Episodes: {anime.get('episodes', 'N/A')} | "
                f"Score: {anime.get('score', 'N/A')} | "
                f"Status: {anime.get('status', 'N/A')} | "
                f"Release: {anime.get('aired', {}).get('string', 'N/A')}"
            )
            info_label = QLabel(info_text)
            info_label.setAlignment(Qt.AlignCenter)
            info_label.setWordWrap(True)
            info_label.setStyleSheet("color:#ff00ff;")
            frame_layout.addWidget(info_label)

            # Clickable frame
            frame.setLayout(frame_layout)
            frame.setCursor(QCursor(Qt.PointingHandCursor))
            frame.mousePressEvent = lambda e, a=anime: self.open_anime_details(a)

            self.grid_layout.addWidget(frame, row, col)

    def open_anime_details(self, anime_data):
        self.detail_window = AnimeDetailWindow(anime_data)
        self.detail_window.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CyberAnimeHub()
    window.show()
    sys.exit(app.exec())
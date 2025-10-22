import sys
import requests
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QTextEdit, QMessageBox, QScrollBar,
    QMainWindow, QMenuBar, QToolBar
)
from PySide6.QtGui import QFont, QPalette, QColor, QIcon, QAction
from PySide6.QtCore import Qt, QTimer
API_BASE = "https://api.jikan.moe/v4/anime"

class QuickAnime(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⚡ Quick-Anime ⚡")
        self.setGeometry(200, 200, 700, 550)
        self.setWindowIcon(QIcon("anime_icon.png"))  # Add your icon file here

        # Neon Cyber Colors
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#0a0f1c"))
        palette.setColor(QPalette.WindowText, Qt.white)
        self.setPalette(palette)

        font = QFont("Consolas", 12)
        self.setFont(font)

        # Central Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Animated Neon Title
        self.title = QLabel("⚡ Quick-Anime ⚡")
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Consolas", 26, QFont.Bold))
        self.title_colors = ["#00ffff", "#ff00ff", "#ff0044", "#00ff88"]
        self.title_index = 0
        self.animate_title_color()

        # Input Field
        self.input = QLineEdit()
        self.input.setPlaceholderText("Enter Anime Title (e.g. Naruto)")
        self.input.setStyleSheet("""
            QLineEdit {
                background-color: #101524;
                color: #00ffff;
                padding: 8px;
                border: 2px solid #ff0044;
                border-radius: 8px;
            }
            QLineEdit:focus {
                border: 2px solid #00ffff;
            }
        """)

        # Search Button
        self.search_btn = QPushButton("Search Anime")
        self.search_btn.setIcon(QIcon("search_icon.png"))  # Add search icon
        self.search_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff0044;
                color: white;
                border-radius: 10px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00ffff;
                color: black;
            }
            QPushButton:pressed {
                background-color: #ff00aa;
            }
        """)
        self.search_btn.clicked.connect(self.search_anime)

        # Result Box
        self.result = QTextEdit()
        self.result.setReadOnly(True)
        self.result.setStyleSheet("""
            QTextEdit {
                background-color: #0f1628;
                color: #00ff88;
                border: 2px solid #00ffff;
                border-radius: 8px;
                padding: 8px;
            }
            QScrollBar:vertical {
                border: none;
                background: #101524;
                width: 14px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #ff0044;
                min-height: 20px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical:hover {
                background: #00ffff;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        layout.addWidget(self.title)
        layout.addWidget(self.input)
        layout.addWidget(self.search_btn)
        layout.addWidget(self.result)
        central_widget.setLayout(layout)

        # Menu Bar
        self.menu = self.menuBar()
        file_menu = self.menu.addMenu("File")
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        help_menu = self.menu.addMenu("Help")
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

        # Toolbar
        self.toolbar = QToolBar("Main Toolbar")
        self.addToolBar(Qt.TopToolBarArea, self.toolbar)
        self.toolbar.setStyleSheet("QToolBar { background-color: #101524; border: none; }")
        self.toolbar.addAction(QIcon("search_icon.png"), "Search", self.search_anime)
        self.toolbar.addAction(QIcon("clear_icon.png"), "Clear", self.result.clear)

    def animate_title_color(self):
        self.title.setStyleSheet(f"color: {self.title_colors[self.title_index]}; font-weight: bold;")
        self.title_index = (self.title_index + 1) % len(self.title_colors)
        QTimer.singleShot(500, self.animate_title_color)

    def search_anime(self):
        query = self.input.text().strip()
        if not query:
            QMessageBox.warning(self, "Input Error", "Please enter an anime title.")
            return
        try:
            url = f"{API_BASE}?q={query}&limit=1"
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            if "data" not in data or len(data["data"]) == 0:
                self.result.setText("No results found.")
                return
            anime = data["data"][0]
            title = anime.get("title", "N/A")
            type_ = anime.get("type", "N/A")
            episodes = anime.get("episodes", "N/A")
            status = anime.get("status", "N/A")
            synopsis = anime.get("synopsis", "N/A")
            url = anime.get("url", "")
            result_text = f"Title: {title}\nType: {type_}\nEpisodes: {episodes}\nStatus: {status}\n\nSynopsis:\n{synopsis}\n\nMore Info: {url}"
            self.result.setText(result_text)
        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "API Error", f"Failed to fetch data:\n{e}")

    def show_about(self):
        QMessageBox.information(self, "About Quick-Anime", "Quick-Anime v1.0\nCyber Neon Anime Search App\nPowered by Jikan API")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuickAnime()
    window.show()
    sys.exit(app.exec())
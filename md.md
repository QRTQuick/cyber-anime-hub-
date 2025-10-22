
Prompt for Grok / AI Code Generator

> Build a PySide6 desktop app called “Cyber Anime Hub” with the following features:

1. Layout & UI:

Cyber-neon theme with animated glowing title.

Dark background (#0a0f1c), neon buttons (#ff0044 hover #00ffff), glowing borders.

Scrollable feed/list to display latest anime releases.

Input search box for users to search any anime.

Toolbar with Search and Clear actions.

Menu bar: File → Exit, Help → About.


2. Data / Backend:

Use Jikan API (MyAnimeList) to fetch latest anime and search results.

For each anime: display title, type, episodes, status, release date, and score.

Keep a “followed anime” list where users can bookmark anime.


3. Trailer Player:

Embed a YouTube trailer player inside the app (use PySide6 WebEngineView).

When a user clicks an anime in the feed or search result, play its trailer inside the app.


4. Notifications:

Use system tray icon (QSystemTrayIcon) to notify the user when a new episode of a followed anime is available.

Check updates periodically (e.g., every hour).


5. Styling & Animations:

Animated color-changing neon title.

Hover effects on buttons and clickable items.

Styled scrollbars matching cyber-neon theme.

Optional animated GIF background behind the feed.


6. Requirements:

Use only Python + PySide6 + requests + webbrowser (or PySide6.QtWebEngineWidgets for embedded trailers).

Fully legal: only fetch public API data and official YouTube trailers.


7. Bonus:

Display release countdown for upcoming episodes.

Clicking an anime shows a detailed panel with synopsis, score, and trailer.


Generate full working code ready to run, including all necessary imports and GUI setup.


pip install --upgrade PySide6 PySide6-QtWebEngine
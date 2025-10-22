import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.image import AsyncImage
import requests

API_BASE = "https://api.jikan.moe/v4/anime"

class AnimeDetailPopup(Popup):
    def __init__(self, anime_data, **kwargs):
        super().__init__(**kwargs)
        self.title = anime_data.get("title", "Anime Details")
        self.size_hint = (0.9, 0.9)

        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Title
        content.add_widget(Label(text=anime_data.get("title", "N/A"), font_size=24, bold=True, color=[0,1,0,1], size_hint_y=None, height=40))
        
        # Poster
        img_url = anime_data.get("images", {}).get("jpg", {}).get("image_url", "")
        if img_url:
            content.add_widget(AsyncImage(source=img_url, size_hint_y=None, height=300))
        
        # Info
        info_text = f"Episodes: {anime_data.get('episodes','N/A')}\nScore: {anime_data.get('score','N/A')}\nStatus: {anime_data.get('status','N/A')}\nRelease: {anime_data.get('aired',{}).get('string','N/A')}"
        content.add_widget(Label(text=info_text, size_hint_y=None, height=80, color=[1,0,1,1]))
        
        # Synopsis
        content.add_widget(Label(text=anime_data.get("synopsis","No synopsis available."), size_hint_y=None, height=150, text_size=(self.width*0.8, None)))
        
        self.content = content

class CyberAnimeHubApp(App):
    def build(self):
        self.root_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Top Buttons
        top_layout = BoxLayout(size_hint_y=None, height=40, spacing=10)
        Button(text="Latest Anime", on_press=lambda x:self.fetch_anime("latest"), background_color=[1,0,0,1]).bind(on_release=self.fetch_anime)
        self.latest_btn = Button(text="Latest Anime", background_color=[1,0,0,1])
        self.latest_btn.bind(on_release=lambda x:self.fetch_anime("latest"))
        self.upcoming_btn = Button(text="Upcoming Anime", background_color=[0,1,1,1])
        self.upcoming_btn.bind(on_release=lambda x:self.fetch_anime("upcoming"))
        self.popular_btn = Button(text="Popular Anime", background_color=[1,0,1,1])
        self.popular_btn.bind(on_release=lambda x:self.fetch_anime("popular"))
        top_layout.add_widget(self.latest_btn)
        top_layout.add_widget(self.upcoming_btn)
        top_layout.add_widget(self.popular_btn)
        self.root_layout.add_widget(top_layout)
        
        # Search Bar
        search_layout = BoxLayout(size_hint_y=None, height=40, spacing=10)
        self.search_input = TextInput(hint_text="Search Anime...", multiline=False)
        self.search_btn = Button(text="Search")
        self.search_btn.bind(on_release=lambda x:self.search_anime())
        search_layout.add_widget(self.search_input)
        search_layout.add_widget(self.search_btn)
        self.root_layout.add_widget(search_layout)
        
        # Scrollable Grid
        self.scroll = ScrollView()
        self.grid = GridLayout(cols=2, spacing=10, size_hint_y=None)
        self.grid.bind(minimum_height=self.grid.setter('height'))
        self.scroll.add_widget(self.grid)
        self.root_layout.add_widget(self.scroll)
        
        # Load latest by default
        self.fetch_anime("latest")
        return self.root_layout

    def fetch_anime(self, category):
        try:
            if category=="latest":
                url = "https://api.jikan.moe/v4/seasons/now"
            elif category=="upcoming":
                url = "https://api.jikan.moe/v4/seasons/upcoming"
            else:  # popular
                url = f"{API_BASE}?order_by=popularity&sort=desc&limit=20"
            data = requests.get(url).json()
            anime_list = data.get("data", [])
            self.display_anime(anime_list)
        except Exception as e:
            popup = Popup(title="API Error", content=Label(text=str(e)), size_hint=(0.8,0.3))
            popup.open()

    def search_anime(self):
        query = self.search_input.text.strip()
        if not query:
            return
        try:
            url = f"{API_BASE}?q={query}&limit=20"
            data = requests.get(url).json()
            anime_list = data.get("data", [])
            self.display_anime(anime_list)
        except Exception as e:
            popup = Popup(title="API Error", content=Label(text=str(e)), size_hint=(0.8,0.3))
            popup.open()

    def display_anime(self, anime_list):
        self.grid.clear_widgets()
        for anime in anime_list:
            btn = Button(size_hint_y=None, height=250)
            layout = BoxLayout(orientation='vertical')
            # Poster
            img_url = anime.get("images", {}).get("jpg", {}).get("image_url", "")
            if img_url:
                layout.add_widget(AsyncImage(source=img_url, size_hint_y=None, height=180))
            # Title
            layout.add_widget(Label(text=anime.get("title","N/A"), size_hint_y=None, height=40))
            btn.add_widget(layout)
            btn.bind(on_release=lambda x,a=anime: AnimeDetailPopup(a).open())
            self.grid.add_widget(btn)

if __name__ == "__main__":
    CyberAnimeHubApp().run()
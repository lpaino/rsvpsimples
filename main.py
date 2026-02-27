from pathlib import Path

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.uix.screenmanager import ScreenManager

from rsvp_app.screens import ConfigScreen, LAYOUTS, MainScreen, ConfirmScreen, THEMES
from rsvp_app.storage import DataStore
from rsvp_app.utils import normalize_name

KV_PATH = Path(__file__).parent / "rsvp_app" / "rsvp.kv"


class RSVPApp(App):
    message = StringProperty("")
    message_color = ListProperty([0.2, 0.6, 0.2, 1])
    guest_count = NumericProperty(0)
    total_invites = NumericProperty(0)
    total_confirmations = NumericProperty(0)
    theme_rgba = ListProperty([0.19, 0.44, 0.73, 1])
    current_layout = StringProperty("Compacto")

    def build(self):
        Builder.load_file(str(KV_PATH))

        self.store = DataStore(Path.home() / ".rsvp_kivy")
        self.guests, self.config = self.store.load()

        manager = ScreenManager()
        manager.add_widget(ConfigScreen(name="config", app=self))
        manager.add_widget(MainScreen(name="main", app=self))
        manager.add_widget(ConfirmScreen(name="confirm", app=self))

        self.refresh_ui()
        return manager

    def on_start(self):
        self.show_message("Sistema RSVP pronto.", "success")

    def refresh_ui(self):
        self.guest_count = len(self.guests)
        companion_total = sum(max(g.companions, 0) for g in self.guests)
        self.total_invites = self.guest_count + companion_total
        confirmed_guests = sum(1 for g in self.guests if g.confirmed)
        confirmed_companions = sum(g.companions for g in self.guests if g.confirmed)
        self.total_confirmations = confirmed_guests + confirmed_companions

        self.theme_rgba = list(THEMES.get(self.config.theme_color, THEMES["Azul"]))
        self.current_layout = self.config.layout_style if self.config.layout_style in LAYOUTS else LAYOUTS[0]

        main = self.root.get_screen("main") if self.root else None
        config = self.root.get_screen("config") if self.root else None

        if main:
            main.ids.logo_image.source = self.config.logo_path
        if config:
            config.ids.theme_spinner.text = self.config.theme_color
            config.ids.layout_spinner.text = self.current_layout
            config.ids.logo_path.text = self.config.logo_path

        self.save_state()

    def save_state(self):
        self.store.save(self.guests, self.config)

    def show_message(self, text: str, level: str):
        palette = {
            "success": [0.16, 0.56, 0.2, 1],
            "warning": [0.9, 0.55, 0.15, 1],
            "error": [0.8, 0.15, 0.12, 1],
        }
        self.message = text
        self.message_color = palette.get(level, [0.2, 0.2, 0.2, 1])

    def find_guest_exact(self, name: str):
        target = normalize_name(name)
        for guest in self.guests:
            if normalize_name(guest.name) == target:
                return guest
        return None


if __name__ == "__main__":
    RSVPApp().run()

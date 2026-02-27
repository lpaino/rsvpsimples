from pathlib import Path

from kivy.clock import Clock
from kivy.metrics import dp
from kivy.properties import ObjectProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from .models import AppConfig, Guest
from .utils import find_similar_names, normalize_name, validate_email, validate_phone

THEMES = {
    "Azul": (0.19, 0.44, 0.73, 1),
    "Verde": (0.15, 0.6, 0.32, 1),
    "Roxo": (0.43, 0.26, 0.68, 1),
    "Laranja": (0.85, 0.46, 0.12, 1),
}

LAYOUTS = ["Compacto", "Cartões", "Tabela simples"]


class ConfigScreen(Screen):
    app = ObjectProperty(None)

    def apply_config(self):
        theme = self.ids.theme_spinner.text
        layout = self.ids.layout_spinner.text
        logo_path = self.ids.logo_path.text.strip()

        self.app.config = AppConfig(theme_color=theme, layout_style=layout, logo_path=logo_path)
        self.app.save_state()
        self.app.refresh_ui()
        self.app.show_message("Configurações salvas com sucesso.", "success")

    def open_logo_chooser(self):
        chooser = FileChooserIconView(filters=["*.png", "*.jpg", "*.jpeg"], path=str(Path.home()))

        body = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))
        body.add_widget(chooser)

        actions = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))

        popup = Popup(title="Selecione um logo", content=body, size_hint=(0.9, 0.9))

        def choose_file(*_):
            if chooser.selection:
                self.ids.logo_path.text = chooser.selection[0]
                popup.dismiss()

        actions.add_widget(Button(text="Cancelar", on_release=lambda *_: popup.dismiss()))
        actions.add_widget(Button(text="Selecionar", on_release=choose_file))
        body.add_widget(actions)
        popup.open()


class MainScreen(Screen):
    app = ObjectProperty(None)

    def add_guest(self):
        name = self.ids.name_input.text.strip()
        phone = self.ids.phone_input.text.strip()
        email = self.ids.email_input.text.strip()

        if not name:
            self.app.show_message("Nome é obrigatório.", "error")
            return

        if not validate_phone(phone):
            self.app.show_message("Telefone inválido. Use apenas dígitos/símbolos comuns.", "error")
            return

        if not validate_email(email):
            self.app.show_message("Email inválido.", "error")
            return

        self.app.guests.append(Guest(name=name, phone=phone, email=email))
        self.app.save_state()
        self.app.refresh_ui()

        self.ids.name_input.text = ""
        self.ids.phone_input.text = ""
        self.ids.email_input.text = ""
        self.app.show_message("Convidado cadastrado com sucesso.", "success")

    def export_csv(self):
        destination = Path(self.app.store.base_dir) / "exports" / "convidados_confirmacoes.csv"
        csv_path = self.app.store.export_csv(self.app.guests, destination)
        self.app.show_message(f"CSV exportado em: {csv_path}", "success")


class ConfirmScreen(Screen):
    app = ObjectProperty(None)

    def confirm_by_name(self):
        input_name = self.ids.search_name_input.text.strip()
        if not input_name:
            self.app.show_message("Informe um nome para confirmar.", "warning")
            return

        exact = self.app.find_guest_exact(input_name)
        if exact:
            self._confirm_guest(exact)
            return

        similar = find_similar_names(input_name, [guest.name for guest in self.app.guests], threshold=3)[:5]
        if not similar:
            self.app.show_message("Convidado não encontrado.", "error")
            return

        self._ask_similar(input_name, similar)

    def _ask_similar(self, typed_name: str, similar):
        body = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(12))
        body.add_widget(Label(text=f"Não encontrei '{typed_name}'. É algum destes?", size_hint_y=None, height=dp(36)))

        scroll = ScrollView()
        options = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6), padding=dp(4))
        options.bind(minimum_height=options.setter("height"))

        popup = Popup(title="Sugestões", content=body, size_hint=(0.85, 0.75))

        for name, score in similar:
            btn = Button(
                text=f"{name} (distância {score})",
                size_hint_y=None,
                height=dp(42),
                on_release=lambda _btn, n=name: self._select_suggestion(n, popup),
            )
            options.add_widget(btn)

        options.add_widget(Button(text="Nenhum deles", size_hint_y=None, height=dp(42), on_release=lambda *_: popup.dismiss()))

        scroll.add_widget(options)
        body.add_widget(scroll)
        popup.open()

    def _select_suggestion(self, name: str, popup: Popup):
        popup.dismiss()
        guest = self.app.find_guest_exact(name)
        if guest:
            self._confirm_guest(guest)

    def _confirm_guest(self, guest: Guest):
        if guest.confirmed:
            self.app.show_message(f"{guest.name} já está confirmado.", "warning")
            return

        guest.confirmed = True
        self.app.show_message(f"Presença confirmada para {guest.name}.", "success")
        self.app.save_state()
        self.app.refresh_ui()
        self._ask_companion(guest)

    def _ask_companion(self, guest: Guest):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        content.add_widget(Label(text=f"Adicionar acompanhante para {guest.name}?"))

        buttons = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        popup = Popup(title="Acompanhante", content=content, size_hint=(0.7, 0.35))

        buttons.add_widget(Button(text="Não", on_release=lambda *_: popup.dismiss()))
        buttons.add_widget(Button(text="Sim", on_release=lambda *_: self._open_companion_input(guest, popup)))
        content.add_widget(buttons)
        popup.open()

    def _open_companion_input(self, guest: Guest, previous_popup: Popup):
        previous_popup.dismiss()

        layout = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))
        companion_name = TextInput(hint_text="Nome do acompanhante", multiline=False)
        layout.add_widget(companion_name)

        buttons = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        popup = Popup(title="Novo acompanhante", content=layout, size_hint=(0.75, 0.38))

        def add_and_repeat(*_):
            if not companion_name.text.strip():
                self.app.show_message("Informe o nome do acompanhante.", "warning")
                return
            guest.companions += 1
            self.app.save_state()
            self.app.refresh_ui()
            self.app.show_message(f"Acompanhante adicionado para {guest.name}.", "success")
            popup.dismiss()
            Clock.schedule_once(lambda *_: self._ask_companion(guest), 0.1)

        buttons.add_widget(Button(text="Cancelar", on_release=lambda *_: popup.dismiss()))
        buttons.add_widget(Button(text="Adicionar", on_release=add_and_repeat))
        layout.add_widget(buttons)
        popup.open()

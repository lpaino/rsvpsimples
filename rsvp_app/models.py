from dataclasses import dataclass, asdict


@dataclass
class Guest:
    """Representa um convidado cadastrado no sistema RSVP."""

    name: str
    phone: str
    email: str
    confirmed: bool = False
    companions: int = 0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Guest":
        return cls(
            name=data.get("name", ""),
            phone=data.get("phone", ""),
            email=data.get("email", ""),
            confirmed=bool(data.get("confirmed", False)),
            companions=int(data.get("companions", 0)),
        )


@dataclass
class AppConfig:
    """Configurações visuais e de layout da aplicação."""

    theme_color: str = "Azul"
    layout_style: str = "Compacto"
    logo_path: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "AppConfig":
        return cls(
            theme_color=data.get("theme_color", "Azul"),
            layout_style=data.get("layout_style", "Compacto"),
            logo_path=data.get("logo_path", ""),
        )

# RSVP Simples (Kivy)

Sistema RSVP em Python/Kivy com suporte a desktop e mobile (Windows, macOS, Linux, Android e iOS via empacotadores Kivy).

## Funcionalidades

- Configuração de interface:
  - Escolha de tema por cor.
  - Seleção de 3 layouts (`Compacto`, `Cartões`, `Tabela simples`).
  - Upload de logo/imagem (`.png`, `.jpg`, `.jpeg`).
- Tela principal para cadastro de convidados:
  - Campos: Nome, Telefone, Email.
  - Contador de convidados, convites e confirmações em tempo real.
- Tela de confirmação de presença:
  - Busca por nome exato.
  - Sugestões por similaridade com Levenshtein quando não encontra exato.
  - Fluxo para adicionar acompanhantes repetidamente.
- Extras:
  - Mensagens de sucesso/aviso/erro.
  - Exportação em CSV.
  - Validação básica de telefone e email.

## Estrutura

- `main.py`: ponto de entrada da aplicação.
- `rsvp_app/models.py`: modelos de dados (`Guest`, `AppConfig`).
- `rsvp_app/utils.py`: validações e algoritmo de similaridade.
- `rsvp_app/storage.py`: persistência JSON e exportação CSV.
- `rsvp_app/screens.py`: regras e eventos das telas.
- `rsvp_app/rsvp.kv`: layout visual Kivy.

## Execução local

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Build para mobile/desktop

- **Android**: use `buildozer`.
- **iOS**: use `kivy-ios` no macOS.
- **Windows/macOS/Linux**: use `PyInstaller` ou empacotamento nativo conforme necessidade.

> O app grava dados em `~/.rsvp_kivy/rsvp_data.json` e exporta CSV em `~/.rsvp_kivy/exports/convidados_confirmacoes.csv`.

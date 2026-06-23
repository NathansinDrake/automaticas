"""Color themes and font definitions for the entire app."""

FONT_HEADER = ("Segoe UI", 18, "bold")
FONT_BUTTON = ("Bahnschrift", 14, "bold")
FONT_LABEL = ("Bahnschrift", 13, "normal")
FONT_ENTRY = ("Consolas", 14, "normal")
FONT_CONSOLE = ("Consolas", 11, "normal")
FONT_SMALL = (None, 11, "bold")

ENTRY_WIDTH = 280
ENTRY_HEIGHT = 38
BUTTON_HEIGHT = 45
BUTTON_WIDTH = None
PROGRESS_WIDTH = 470
PROGRESS_HEIGHT = 10

THEME_VIOLETA = {
    "accent": "#680148",
    "hover": "#7B0E59",
    "console": "#D946EF",
}

THEME_FUSHSIA = {
    "accent": "#B90F83",
    "hover": "#8E0061",
    "console": "#D946EF",
}

THEME_AZUL = {
    "accent": "#0C4A6E",
    "hover": "#075985",
    "console": "#22D3EE",
}

THEME_CYAN = {
    "accent": "#07537E",
    "hover": "#1481BB",
    "console": "#22D3EE",
}

THEME_AZUL_OSCURO = {
    "accent": "#0C4A6E",
    "hover": "#075985",
    "console": "#22D3EE",
}

THEME_GREEN = {
    "accent": "#22C55E",
    "hover": "#16A34A",
    "console": "#22C55E",
}

THEME_DEFAULT = {
    "accent": "#3B82F6",
    "hover": "#2563EB",
    "console": "#10B981",
}

THEMES: dict[str, dict] = {
    "violeta": THEME_VIOLETA,
    "fuchsia": THEME_FUSHSIA,
    "azul": THEME_AZUL,
    "cyan": THEME_CYAN,
    "azul_oscuro": THEME_AZUL_OSCURO,
    "green": THEME_GREEN,
    "default": THEME_DEFAULT,
}

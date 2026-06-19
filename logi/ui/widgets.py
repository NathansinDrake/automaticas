"""Reusable styled widget helpers for consistency."""

import customtkinter as ctk
from .themes import (
    FONT_HEADER, FONT_BUTTON, FONT_LABEL, FONT_ENTRY,
    ENTRY_WIDTH, ENTRY_HEIGHT, BUTTON_HEIGHT,
)


def _make_font(spec) -> ctk.CTkFont:
    family, size, weight = spec
    return ctk.CTkFont(family=family, size=size, weight=weight)


def make_header(parent, text: str, color: str = "#F8FAFC", size: int = 18) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent, text=text,
        font=ctk.CTkFont(family="Segoe UI", size=size, weight="bold"),
        text_color=color
    )


def make_input_frame(parent) -> ctk.CTkFrame:
    return ctk.CTkFrame(
        parent, fg_color="#1E293B", corner_radius=15,
        border_width=1, border_color="#334155"
    )


def make_label(parent, text: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent, text=text, font=_make_font(FONT_LABEL)
    )


def make_entry(parent, placeholder: str = "", width: int = ENTRY_WIDTH, default: str = "") -> ctk.CTkEntry:
    e = ctk.CTkEntry(
        parent, placeholder_text=placeholder,
        width=width, height=ENTRY_HEIGHT, font=_make_font(FONT_ENTRY)
    )
    if default:
        e.insert(0, default)
    return e


def make_button(parent, text: str, color: str, hover: str, command, width=None) -> ctk.CTkButton:
    kwargs = {"width": width} if width is not None else {}
    return ctk.CTkButton(
        parent, text=text,
        fg_color=color, hover_color=hover,
        height=BUTTON_HEIGHT, font=_make_font(FONT_BUTTON),
        command=command, **kwargs
    )


def make_console(parent, color: str, height: int) -> ctk.CTkTextbox:
    return ctk.CTkTextbox(
        parent, height=height,
        fg_color="#020617", text_color=color, font=_make_font(FONT_CONSOLE)
    )

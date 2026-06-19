import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from base_api_gui import BaseApiGUI
from ui.themes import THEME_FUSHSIA


class UploaderGUI(BaseApiGUI):
    APP_TITLE = "Asignador de Actividades"
    WIDTH = 700
    HEIGHT = 740
    THEME = THEME_FUSHSIA
    CONSOLE_HEIGHT = 130
    DELAY = 0.6
    API_TOKEN_VAR = "API_TOKEN_PABBLO"
    API_ENDPOINT_VAR = "URL_ENDPOINT_CREATE_ATCTIVITY"

    NIVELES_MAP = {
        "Nivel 1": 0, "Nivel 2": 0, "Nivel 3": 0,
        "Nivel 4": 0, "Nivel 5": 0, "Nivel 6": 0,
        "Nivel 7": 580, "Nivel 8": 583, "Nivel 9": 584, "Nivel 10": 585,
    }

    def build_api_fields(self):
        self.build_nivel_selector(self.NIVELES_MAP)
        self.build_file_picker()

        ctk.CTkLabel(
            self.frame_inputs, text="",
            font=ctk.CTkFont(size=6)
        ).pack()

        ctk.CTkLabel(
            self.frame_inputs, text="─── FECHAS DEL PERIODO ───",
            font=ctk.CTkFont(family="Bahnschrift", size=11, weight="bold"),
            text_color="#64748B"
        ).pack(pady=(5, 8))

        ctk.CTkLabel(
            self.frame_inputs, text="Fecha Inicio (AAAA-MM-DD):",
            font=ctk.CTkFont(family="Bahnschrift", size=12)
        ).pack()
        self.start_date_entry = ctk.CTkEntry(
            self.frame_inputs, width=220, height=34,
            font=ctk.CTkFont(family="Consolas", size=12),
            placeholder_text="2026-01-01"
        )
        self.start_date_entry.insert(0, "2026-01-01")
        self.start_date_entry.pack(pady=(2, 4))
        self.bind_enter(self.start_date_entry, self.confirmar_y_ejecutar)

        ctk.CTkLabel(
            self.frame_inputs, text="Fecha Final (AAAA-MM-DD):",
            font=ctk.CTkFont(family="Bahnschrift", size=12)
        ).pack()
        self.final_date_entry = ctk.CTkEntry(
            self.frame_inputs, width=220, height=34,
            font=ctk.CTkFont(family="Consolas", size=12),
            placeholder_text="2026-12-31"
        )
        self.final_date_entry.insert(0, "2026-12-31")
        self.final_date_entry.pack(pady=(2, 5))
        self.bind_enter(self.final_date_entry, self.confirmar_y_ejecutar)

    def validar_campos(self):
        for campo, nombre in [(self.start_date_entry, "Inicio"), (self.final_date_entry, "Final")]:
            try:
                datetime.strptime(campo.get().strip(), "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Fecha inválida", f"Fecha {nombre}: formato AAAA-MM-DD.")
                return False
        return True

    def get_metodo(self):
        return "POST"

    def get_payload(self, uid):
        return {
            "id_group": self.NIVELES_MAP[self.nivel_var.get()],
            "id_activity": int(uid),
            "start_date": self.start_date_entry.get().strip(),
            "final_date": self.final_date_entry.get().strip(),
        }


if __name__ == "__main__":
    app = UploaderGUI()
    app.mainloop()

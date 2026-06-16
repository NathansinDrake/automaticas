import customtkinter as ctk
from tkinter import messagebox
from base_api_gui import BaseApiGUI


class ChangeGroup(BaseApiGUI):
    APP_TITLE = "Cambio de Grupo"
    COLOR_ACCENT = "#680148"
    COLOR_HOVER = "#7B0E59"
    COLOR_BARRA = "#680148"
    COLOR_CONSOLE = "#D946EF"
    DELAY = 0.5
    API_TOKEN_VAR = "API_TOKEN_ABBLO"
    API_ENDPOINT_VAR = "URL_ENDPOINT_CHANGE_GROUP"

    NIVELES_MAP = {
        "Nivel 1": 1,  "Nivel 2": 2,  "Nivel 3": 3,
        "Nivel 4": 4,  "Nivel 5": 5,  "Nivel 6": 6,
        "Nivel 7": 7,  "Nivel 8": 8,  "Nivel 9": 9,  "Nivel 10": 10,
    }

    def build_api_fields(self):
        ctk.CTkLabel(
            self.frame_inputs, text="Periodo:",
            font=ctk.CTkFont(family="Bahnschrift", size=14)
        ).pack(pady=(14, 2))
        self.period_entry = ctk.CTkEntry(
            self.frame_inputs, width=220, placeholder_text="Ej: 20261"
        )
        self.period_entry.insert(0, "20261")
        self.period_entry.pack(pady=(0, 10))
        self.bind_enter(self.period_entry, self.confirmar_y_ejecutar)

        self.build_nivel_selector(self.NIVELES_MAP)
        self.build_file_picker()

    def validar_campos(self):
        period = self.period_entry.get().strip()
        if not (period.isdigit() and len(period) == 5):
            messagebox.showerror(
                "Periodo inválido",
                f"'{period}' debe ser exactamente 5 dígitos. Ej: 20261"
            )
            return False
        return True

    def get_metodo(self):
        return "GET"

    def get_params(self, uid):
        return {
            "identification_number": uid,
            "period": self.period_entry.get().strip(),
            "id_level_course": self.NIVELES_MAP[self.nivel_var.get()],
        }


if __name__ == "__main__":
    app = ChangeGroup()
    app.mainloop()

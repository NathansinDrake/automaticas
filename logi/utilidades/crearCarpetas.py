import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import os
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
from shared import PATHS
from base_window import BaseWindow
from ui.themes import THEME_FUSHSIA


class CrearCarpetasGUI(BaseWindow):
    APP_TITLE = "Crear Carpeta de Trabajo"
    WIDTH = 500
    HEIGHT = 400
    THEME = THEME_FUSHSIA

    def build_ui(self):
        self.build_header("📁 CREAR CARPETA DE TRABAJO")

        self.frame_info = ctk.CTkFrame(
            self, fg_color="#1E293B", corner_radius=15,
            border_width=1, border_color="#334155"
        )
        self.frame_info.pack(padx=40, pady=10, fill="x")

        self.preview_label = ctk.CTkLabel(
            self.frame_info, text="",
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color="#F8FAFC", justify="left"
        )
        self.preview_label.pack(pady=20, padx=20)

        self.build_console(alto=100)

        self.btn_crear = ctk.CTkButton(
            self, text="📁 CREAR CARPETA",
            fg_color="#B90F83", hover_color="#8E0061",
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            command=self.crear_carpeta
        )
        self.btn_crear.pack(pady=15)

    def _calcular_nombre(self):
        base_path = os.path.join(PATHS["PERIODOS_DIR"], "Junio")
        fecha = datetime.now().strftime("%d-%m-%Y")
        os.makedirs(base_path, exist_ok=True)

        carpetas = [c for c in os.listdir(base_path) if c.startswith(fecha)]
        max_num = 0
        mapa = {"primero": 1, "segundo": 2, "tercero": 3,
                "cuarto": 4, "quinto": 5, "sexto": 6}
        mapa_inverso = {v: k for k, v in mapa.items()}

        for c in carpetas:
            resto = c.replace(f"{fecha}", "").strip(" -")
            if resto == "":
                num = 1
            elif resto.isdigit():
                num = int(resto)
            else:
                num = mapa.get(resto, 0)
            max_num = max(max_num, num)

        siguiente = max_num + 1
        nombre_final = f"{fecha}" if siguiente == 1 else (
            f"{fecha} - {mapa_inverso.get(siguiente, siguiente)}"
        )
        return os.path.join(base_path, nombre_final), nombre_final

    def crear_carpeta(self):
        try:
            ruta_final, nombre = self._calcular_nombre()
            dirname = os.path.basename(os.path.dirname(ruta_final))

            self.preview_label.configure(
                text=f"📂 Se creará:\n\n{dirname}/\n  📁 {nombre}/\n    📁 logs/"
            )

            if messagebox.askyesno("Confirmar", f"Crear carpeta: {nombre}?"):
                os.makedirs(os.path.join(ruta_final, "logs"), exist_ok=True)
                self.log(f"✅ Carpeta creada: {ruta_final}")
                self.log("📁 Subcarpeta 'logs' incluida")

                self.preview_label.configure(
                    text=f"📂 Creada:\n\n{dirname}/\n  ✅ {nombre}/\n    ✅ logs/"
                )
            else:
                self.log("⏭️ Operación cancelada.")

        except Exception as e:
            self.log(f"❌ Error al crear carpeta: {e}")
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = CrearCarpetasGUI()
    app.mainloop()

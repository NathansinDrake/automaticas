import customtkinter as ctk


class BaseWindow(ctk.CTk):
    APP_TITLE = "App"
    WIDTH = 600
    HEIGHT = 500
    COLOR_ACCENT = "#3B82F6"
    COLOR_HOVER = "#2563EB"
    COLOR_BARRA = "#3B82F6"
    COLOR_CONSOLE = "#10B981"
    CONSOLE_HEIGHT = 180

    def __init__(self):
        super().__init__()
        self.title(self.APP_TITLE)
        self.centrar_ventana(self.WIDTH, self.HEIGHT)
        self.configure(fg_color="#0F172A")
        self._cancelar = False
        self.build_ui()
        self.bind("<Escape>", lambda e: self.on_escape())
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_close(self):
        self._cancelar = True
        self.destroy()

    # ── Window geometry ────────────────────────────────────────

    def centrar_ventana(self, ancho, alto):
        self.update_idletasks()
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    # ── UI builders (override build_ui en subclases) ────────────

    def build_ui(self):
        pass

    def build_header(self, text, color="#F8FAFC", size=20):
        self.header = ctk.CTkLabel(
            self, text=text,
            font=ctk.CTkFont(family="Segoe UI", size=size, weight="bold"),
            text_color=color
        )
        self.header.pack(pady=(20, 15))

    def build_progress(self, color=None):
        color = color or self.COLOR_BARRA
        self.progress_label = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="#94A3B8",
        )
        self.progress_label.pack(anchor="w", padx=45)

        self.progress_bar = ctk.CTkProgressBar(
            self, width=470, height=10, progress_color=color
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(padx=40, pady=(2, 8))

    def build_console(self, color=None, alto=None):
        color = color or self.COLOR_CONSOLE
        alto = alto or self.CONSOLE_HEIGHT

        ctk.CTkLabel(
            self, text="DETALLE DE LA OPERACIÓN:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#94A3B8",
        ).pack(anchor="w", padx=35)

        self.consola = ctk.CTkTextbox(
            self, height=alto,
            fg_color="#020617", text_color=color,
            font=ctk.CTkFont(family="Consolas", size=11),
        )
        self.consola.pack(padx=40, pady=(5, 10), fill="x")

    def build_action_buttons(self, texto_ejecutar, color_ejecutar, hover_ejecutar,
                              cmd_ejecutar, cmd_cancelar):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(pady=(0, 10))

        self.btn_ejecutar = ctk.CTkButton(
            frame, text=texto_ejecutar, height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color=color_ejecutar, hover_color=hover_ejecutar,
            command=cmd_ejecutar,
        )
        self.btn_ejecutar.pack(side="left", padx=(0, 10))

        self.btn_cancelar = ctk.CTkButton(
            frame, text="✖ CANCELAR", height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color="#DC2626", hover_color="#B91C1C",
            state="disabled", command=cmd_cancelar,
        )
        self.btn_cancelar.pack(side="left")

    def build_input_frame(self):
        frame = ctk.CTkFrame(
            self, fg_color="#1E293B", corner_radius=15,
            border_width=1, border_color="#334155"
        )
        frame.pack(padx=40, pady=10, fill="both", expand=True)
        return frame

    # ── Thread-safe helpers ─────────────────────────────────────

    def log(self, msg):
        self.after(0, self._log_ui, msg)

    def _log_ui(self, msg):
        if hasattr(self, 'consola'):
            self.consola.insert("end", f"> {msg}\n")
            self.consola.see("end")

    def update_progress(self, actual, total):
        self.after(0, self._progress_ui, actual, total)

    def _progress_ui(self, actual, total):
        if hasattr(self, 'progress_bar') and hasattr(self, 'progress_label'):
            p = actual / total if total else 0
            self.progress_bar.set(p)
            self.progress_label.configure(
                text=f"Progreso: {actual}/{total}  ({p * 100:.1f}%)"
            )

    def reset_buttons(self, texto_reset=None):
        self.after(0, lambda: self._reset_buttons_ui(texto_reset))

    def _reset_buttons_ui(self, texto_reset):
        if hasattr(self, 'btn_ejecutar'):
            self.btn_ejecutar.configure(state="normal", text=texto_reset or "▶ INICIAR")
        if hasattr(self, 'btn_cancelar'):
            self.btn_cancelar.configure(state="disabled")

    def disable_controls(self, disabled=True):
        if hasattr(self, 'btn_ejecutar'):
            self.btn_ejecutar.configure(state="disabled")
        if hasattr(self, 'btn_cancelar'):
            self.btn_cancelar.configure(state="normal" if disabled else "disabled")

    def clear_console(self):
        if hasattr(self, 'consola'):
            self.after(0, lambda: self.consola.delete("1.0", "end"))

    def focus_first(self, widget):
        self.after(100, lambda: widget.focus_set())

    # ── Keyboard shortcuts ──────────────────────────────────────

    def on_escape(self):
        self._cancelar = True

    def on_enter(self):
        pass

    def bind_enter(self, widget, comando):
        widget.bind("<Return>", lambda e: comando())

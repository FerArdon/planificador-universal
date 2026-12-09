"""
Generador de licencias con interfaz gráfica — USO EXCLUSIVO DEL DESARROLLADOR.
NO incluir en el paquete de distribución.
"""
import os
import sys
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

from license_manager import generate_license, validate_license

BG = "#121212"
PANEL = "#1E1E1E"
FG = "#F2F2F2"
GOLD = "#D4AF37"


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Generador de Licencias - Planificador Universal")
        self.geometry("620x560")
        self.minsize(560, 480)
        self.configure(bg=BG)
        try:
            self.iconbitmap(resource_path(os.path.join("assets", "icon.ico")))
        except Exception:
            pass

        self._logo = None
        try:
            self._logo = tk.PhotoImage(file=resource_path(os.path.join("assets", "logo.png")))
            f = max(1, self._logo.width() // 72)
            self._logo = self._logo.subsample(f, f)
        except Exception:
            pass

        self._build()

    def _build(self):
        head = tk.Frame(self, bg=BG)
        head.pack(fill="x", padx=20, pady=(16, 8))
        if self._logo:
            tk.Label(head, image=self._logo, bg=BG).pack(side="left", padx=(0, 12))
        box = tk.Frame(head, bg=BG)
        box.pack(side="left")
        tk.Label(box, text="Generador de Licencias", bg=BG, fg=GOLD,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(box, text="Planificador Universal", bg=BG, fg=FG,
                 font=("Segoe UI", 10)).pack(anchor="w")

        ctl = tk.Frame(self, bg=PANEL)
        ctl.pack(fill="x", padx=20, pady=8, ipady=8)
        tk.Label(ctl, text="Cantidad:", bg=PANEL, fg=FG,
                 font=("Segoe UI", 10)).pack(side="left", padx=(12, 6))
        self.qty = tk.Spinbox(ctl, from_=1, to=500, width=6, font=("Segoe UI", 11))
        self.qty.pack(side="left")
        tk.Button(ctl, text="Generar", command=self.generate, bg=GOLD, fg="#000",
                  font=("Segoe UI", 10, "bold"), relief="flat", padx=16).pack(side="left", padx=12)
        tk.Button(ctl, text="Limpiar", command=self.clear, bg="#333", fg=FG,
                  relief="flat", padx=12).pack(side="left")

        lst = tk.Frame(self, bg=BG)
        lst.pack(fill="both", expand=True, padx=20, pady=4)
        self.listbox = tk.Listbox(lst, bg=PANEL, fg=FG, selectbackground=GOLD,
                                  selectforeground="#000", font=("Consolas", 12),
                                  activestyle="none", relief="flat", selectmode="extended")
        sb = ttk.Scrollbar(lst, command=self.listbox.yview)
        self.listbox.config(yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.listbox.bind("<Double-Button-1>", lambda e: self.copy_selected())

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=20, pady=(8, 4))
        for text, cmd in (("Copiar seleccionada(s)", self.copy_selected),
                          ("Copiar todas", self.copy_all),
                          ("Guardar .txt", self.save_txt)):
            tk.Button(bar, text=text, command=cmd, bg="#333", fg=FG,
                      relief="flat", padx=12).pack(side="left", padx=(0, 8))

        self.status = tk.Label(self, text="Doble clic en una clave para copiarla.",
                               bg=BG, fg="#9A9A9A", anchor="w", font=("Segoe UI", 9))
        self.status.pack(fill="x", padx=20, pady=(2, 12))

    def _keys(self, selected_only=False):
        if selected_only:
            return [self.listbox.get(i) for i in self.listbox.curselection()]
        return list(self.listbox.get(0, "end"))

    def generate(self):
        try:
            n = max(1, min(500, int(self.qty.get())))
        except ValueError:
            messagebox.showerror("Cantidad inválida", "Escribe un número entre 1 y 500.")
            return
        for _ in range(n):
            key = generate_license()
            assert validate_license(key)
            self.listbox.insert("end", key)
        self.listbox.see("end")
        self.status.config(text=f"{n} clave(s) generada(s). Total: {self.listbox.size()}")

    def clear(self):
        self.listbox.delete(0, "end")
        self.status.config(text="Lista vacía.")

    def _to_clipboard(self, keys):
        if not keys:
            self.status.config(text="No hay claves para copiar.")
            return
        self.clipboard_clear()
        self.clipboard_append("\n".join(keys))
        self.status.config(text=f"{len(keys)} clave(s) copiada(s) al portapapeles.")

    def copy_selected(self):
        self._to_clipboard(self._keys(True))

    def copy_all(self):
        self._to_clipboard(self._keys())

    def save_txt(self):
        keys = self._keys()
        if not keys:
            self.status.config(text="No hay claves para guardar.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Texto", "*.txt")],
            initialfile=f"licencias_{datetime.now():%Y%m%d_%H%M%S}.txt")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(keys) + "\n")
            self.status.config(text=f"Guardado en {path}")


if __name__ == "__main__":
    App().mainloop()

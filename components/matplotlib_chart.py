import flet as ft
import io
import base64


class MatplotlibChart(ft.Container):
    """
    Renderiza una figura Matplotlib como data URI en ft.Image.

    FIX Flet 0.84 (web renderer):
    - No usa src_base64 (ya no existe como kwarg de constructor)
    - No usa src="" (Flutter rechaza strings vacíos)
    - Usa 'data:image/png;base64,...' directamente en src
      → funciona en cualquier renderer web moderno
    """

    def __init__(self, fig, expand=False, **kwargs):
        self.fig = fig
        self._img = ft.Image(
            src=self._fig_to_data_uri(fig),
            expand=True,
        )
        super().__init__(content=self._img, expand=expand, **kwargs)

    # ── Actualización ──────────────────────────────────────────────────────────

    def update(self):
        """Recalcula el data URI y actualiza el widget si está montado."""
        self._img.src = self._fig_to_data_uri(self.fig)
        try:
            self._img.update()
        except Exception:
            pass
        try:
            super().update()
        except Exception:
            pass

    def update_chart(self):
        """Alias de compatibilidad con el resto de la app."""
        try:
            self.update()
        except Exception:
            self._img.src = self._fig_to_data_uri(self.fig)

    # ── Helper ─────────────────────────────────────────────────────────────────

    @staticmethod
    def _fig_to_data_uri(fig) -> str:
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches="tight", transparent=True)
        buf.seek(0)
        b64 = base64.b64encode(buf.read()).decode("utf-8")
        buf.close()
        return f"data:image/png;base64,{b64}"

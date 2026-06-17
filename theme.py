class AppTheme:
    THEMES = {
        "gold": {
            "name": "Dorado Ejecutivo",
            "primary": "#D4AF37",
            "accent": "#F4D03F",
            "bg_dark": "#121212",
            "bg_medium": "#1E1E26",
            "bg_light": "#2A2A35",
            "text_primary": "#FFFFFF",
            "text_secondary": "#B0B0B0",
            "success": "#4CAF50",
            "error": "#E53935",
            "info": "#2196F3",
            "warning": "#FF9800"
        },
        "blue": {
            "name": "Azul Profundo",
            "primary": "#2980B9",
            "accent": "#3498DB",
            "bg_dark": "#0B1622",
            "bg_medium": "#152232",
            "bg_light": "#1E2D3E",
            "text_primary": "#E0E0E0",
            "text_secondary": "#8A99A8",
            "success": "#27AE60",
            "error": "#C0392B",
            "info": "#2980B9",
            "warning": "#F39C12"
        },
        "neon": {
            "name": "Ciber Neón",
            "primary": "#00FF41",
            "accent": "#FF00FF",
            "bg_dark": "#0D0208",
            "bg_medium": "#003B00",
            "bg_light": "#008F11",
            "text_primary": "#00FF41",
            "text_secondary": "#008F11",
            "success": "#00FF41",
            "error": "#FF0000",
            "info": "#00A8F3",
            "warning": "#FFFF00"
        },
        "pastel": {
            "name": "Pastel Suave",
            "primary": "#FFB7B2",
            "accent": "#FFDAC1",
            "bg_dark": "#FAF9F6",
            "bg_medium": "#FFFFFF",
            "bg_light": "#E2F0CB",
            "text_primary": "#4A4A4A",
            "text_secondary": "#7D7D7D",
            "success": "#B5EAD7",
            "error": "#FF9AA2",
            "info": "#C7CEEA",
            "warning": "#E2F0CB"
        },
        "high_contrast": {
            "name": "Alto Contraste",
            "primary": "#FFFF00",
            "accent": "#FFFFFF",
            "bg_dark": "#000000",
            "bg_medium": "#000000",
            "bg_light": "#000000",
            "text_primary": "#FFFFFF",
            "text_secondary": "#FFFFFF",
            "success": "#00FF00",
            "error": "#FF0000",
            "info": "#00FFFF",
            "warning": "#FFFF00",
            "border_color": "#FFFFFF"
        },
        "forest": {
            "name": "Bosque Vital",
            "primary": "#2ECC71",
            "accent": "#27AE60",
            "bg_dark": "#1B2621",
            "bg_medium": "#26322D",
            "bg_light": "#313F38",
            "text_primary": "#ECF0F1",
            "text_secondary": "#95A5A6",
            "success": "#2ECC71",
            "error": "#E74C3C",
            "info": "#3498DB",
            "warning": "#F1C40F"
        },
        "midnight": {
            "name": "Media Noche",
            "primary": "#9B59B6",
            "accent": "#8E44AD",
            "bg_dark": "#0F0F1F",
            "bg_medium": "#1A1A2E",
            "bg_light": "#16213E",
            "text_primary": "#E94560",
            "text_secondary": "#A2A2A2",
            "success": "#00FF7F",
            "error": "#FF2E63",
            "info": "#08D9D6",
            "warning": "#FFD700"
        },
        "rose": {
            "name": "Rosa Cuarzo",
            "primary": "#F06292",
            "accent": "#F8BBD0",
            "bg_dark": "#2D1B22",
            "bg_medium": "#3D262F",
            "bg_light": "#4D313C",
            "text_primary": "#FCE4EC",
            "text_secondary": "#D81B60",
            "success": "#81C784",
            "error": "#E57373",
            "info": "#64B5F6",
            "warning": "#FFB74D"
        },
        "solarized": {
            "name": "Solarizado",
            "primary": "#2AA198",
            "accent": "#268BD2",
            "bg_dark": "#002B36",
            "bg_medium": "#073642",
            "bg_light": "#586E75",
            "text_primary": "#93A1A1",
            "text_secondary": "#586E75",
            "success": "#859900",
            "error": "#DC322F",
            "info": "#268BD2",
            "warning": "#CB4B16"
        },
        "mono": {
            "name": "Monocromo",
            "primary": "#FFFFFF",
            "accent": "#A0A0A0",
            "bg_dark": "#000000",
            "bg_medium": "#1A1A1A",
            "bg_light": "#333333",
            "text_primary": "#FFFFFF",
            "text_secondary": "#808080",
            "success": "#FFFFFF",
            "error": "#808080",
            "info": "#FFFFFF",
            "warning": "#A0A0A0"
        }
    }

    def __init__(self, initial="gold"):
        self.current_name = initial
        self.current = self.THEMES.get(initial, self.THEMES["gold"])

    def change_theme(self, name):
        if name in self.THEMES:
            self.current_name = name
            self.current = self.THEMES[name]
            return self.current
        return self.current

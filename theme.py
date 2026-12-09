class AppTheme:
    THEMES = {
        "dark": {
            "name": "Oscuro",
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
        "light": {
            "name": "Claro",
            "primary": "#B8941F",
            "accent": "#D4AF37",
            "bg_dark": "#F5F5F7",
            "bg_medium": "#FFFFFF",
            "bg_light": "#E8E8EC",
            "text_primary": "#1A1A1A",
            "text_secondary": "#5F6368",
            "success": "#2E7D32",
            "error": "#C62828",
            "info": "#1565C0",
            "warning": "#EF6C00"
        },
    }

    def __init__(self, initial="dark"):
        self.current_name = initial
        self.current = self.THEMES.get(initial, self.THEMES["dark"])

    def change_theme(self, name):
        if name in self.THEMES:
            self.current_name = name
            self.current = self.THEMES[name]
            return self.current
        return self.current

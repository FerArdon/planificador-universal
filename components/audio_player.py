import flet as ft
from database import PreferenciaAudio, UsoSonido
from utils import format_fer 
import asyncio

class AudioPlayer(ft.Container):
    def __init__(self, db, theme):
        super().__init__()
        self.db = db
        self.theme = theme
        self.current_sound = "none"
        self.is_playing = False
        
        # Audio controls (Placeholder URIs for now)
        self.sounds = {
            "lluvia": "https://www.soundjay.com/nature/rain-01.mp3",
            "bosque": "https://www.soundjay.com/nature/forest-wind-01.mp3",
            "cafe": "https://www.soundjay.com/misc/sounds/coffee-shop-chatter-01.mp3"
        }
        
        self.audio_controls = {
            name: ft.Audio(src=url) 
            for name, url in self.sounds.items()
        }

        self._load_prefs()
        self._build_ui()

    def _load_prefs(self):
        self.prefs = self.db.query(PreferenciaAudio).first()
        if not self.prefs:
            self.prefs = PreferenciaAudio()
            self.db.add(self.prefs)
            self.db.commit()
            
        # Ensure usage records exist
        for name in self.sounds.keys():
            if not self.db.query(UsoSonido).filter_by(nombre_sonido=name).first():
                self.db.add(UsoSonido(nombre_sonido=name))
        self.db.commit()

    def _build_ui(self):
        self.usage_text = ft.Text(f"Uso: {format_fer(0, True)} min", size=12, color=self.theme.text_secondary)
        
        def create_sound_btn(name, icon, label):
            return ft.IconButton(
                icon=icon,
                icon_color=self.theme.accent if self.prefs.sonido_id == name else self.theme.text_secondary,
                tooltip=label,
                on_click=lambda e: self._select_sound(name)
            )

        self.btn_row = ft.Row([
            create_sound_btn("lluvia", ft.icons.WATER_DROP_ROUNDED, "Lluvia"),
            create_sound_btn("bosque", ft.icons.NATURE_PEOPLE_ROUNDED, "Bosque"),
            create_sound_btn("cafe", ft.icons.COFFEE_ROUNDED, "Café"),
        ], alignment="center")

        self.vol_slider = ft.Slider(
            min=0, max=1, value=self.prefs.volumen,
            active_color=self.theme.accent,
            on_change=self._change_volume
        )

        self.content = ft.Column([
            ft.Text("Paisajes Sonoros", weight="bold", size=16),
            self.btn_row,
            ft.Row([ft.Icon(ft.icons.VOLUME_UP_ROUNDED, size=16), self.vol_slider], spacing=10),
            self.usage_text
        ], spacing=10, horizontal_alignment="center")
        
        self.padding = 20
        self.bgcolor = "white"
        self.border_radius = 20
        self.border = ft.border.all(1, "rgba(0,0,0,0.05)")

    def did_mount(self):
        for audio in self.audio_controls.values():
            if audio not in self._pg.overlay:
                self._pg.overlay.append(audio)
        # self._pg.update() # Avoid update in did_mount to prevent hangs
        self._update_usage_display()

    def _select_sound(self, name):
        if self.current_sound != "none":
            self.audio_controls[self.current_sound].pause()
        
        self.current_sound = name
        self.prefs.sonido_id = name
        self.db.commit()
        
        # Update UI icons
        for btn in self.btn_row.controls:
            btn.icon_color = self.theme.accent if btn.tooltip.lower() == name else self.theme.text_secondary
        
        if self.is_playing:
            self._play()
        self.update()
        self._update_usage_display()

    def _change_volume(self, e):
        vol = e.control.value
        self.prefs.volumen = vol
        self.db.commit()
        if self.current_sound != "none":
            self.audio_controls[self.current_sound].volume = vol
            self.audio_controls[self.current_sound].update()

    def play(self):
        self.is_playing = True
        self._play()
        self._pg.run_task(self._track_usage)

    def stop(self):
        self.is_playing = False
        if self.current_sound != "none":
            self.audio_controls[self.current_sound].pause()

    def _play(self):
        if self.current_sound == "none":
            self.current_sound = self.prefs.sonido_id
            
        audio = self.audio_controls[self.current_sound]
        audio.volume = self.prefs.volumen
        audio.play()

    async def _track_usage(self):
        while self.is_playing:
            await asyncio.sleep(60) # Track every minute
            if not self.is_playing: break
            
            usage = self.db.query(UsoSonido).filter_by(nombre_sonido=self.current_sound).first()
            if usage:
                usage.minutos_totales += 1
                self.db.commit()
                self._update_usage_display()

    def _update_usage_display(self):
        usage = self.db.query(UsoSonido).filter_by(nombre_sonido=self.current_sound if self.current_sound != "none" else self.prefs.sonido_id).first()
        if usage:
            self.usage_text.value = f"Uso: {format_fer(usage.minutos_totales, True)} min"
            self.update()

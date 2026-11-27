"""
SIGEPIROS V1.2.3 - Aplicación Android (Kivy)
================================================
Generador de pistas para robot seguidor de líneas.
Versión adaptada para Android usando Kivy + Buildozer.

Proyecto original: https://github.com/eduroboticave/sigepiros
Apoyo institucional: MINCYT Venezuela - https://mincyt.gob.ve/
Licencia: CC BY-NC-SA 4.0
"""

import os
import sys
import threading
import time
import json
import datetime as dt
from io import BytesIO

# Kivy imports
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image as KivyImage
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pista_creator

# Detectar directorio de recursos (Android o escritorio)
def resource_path(filename):
    """Obtiene la ruta de un recurso, compatible con Android."""
    # En Android, los archivos de datos están en la raíz de la app
    paths = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), filename),
        os.path.join(os.getcwd(), filename),
        filename,
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return filename


class SigepirossApp(App):
    title = 'SIGEPIROS V1.2.3'

    def build(self):
        self.title = 'SIGEPIROS V1.2.3'
        self.icon = resource_path('presentacion.png')

        # Cargar configuracion de piezas
        self.sets = []
        self.images = []
        self.load_resources()

        # Layout principal
        root = BoxLayout(orientation='vertical', padding=dp(8), spacing=dp(8))

        # --- Panel de controles ---
        controls = GridLayout(cols=2, size_hint_y=None, height=dp(180), spacing=dp(6))

        controls.add_widget(Label(text='Dificultad:', font_size=dp(16)))
        self.difficulty_spinner = Spinner(
            text='Aventura',
            values=['Aventura', 'Desafío', 'Innovación'],
            font_size=dp(16),
        )
        controls.add_widget(self.difficulty_spinner)

        controls.add_widget(Label(text='Ronda:', font_size=dp(16)))
        self.round_spinner = Spinner(
            text='Ronda 1',
            values=['Ronda 1', 'Ronda 2', 'Ronda Final'],
            font_size=dp(16),
        )
        controls.add_widget(self.round_spinner)

        # Boton generar
        self.btn_generate = Button(
            text='Generar Pista',
            font_size=dp(18),
            background_color=(0.0, 0.24, 0.65, 1),
            size_hint_y=None,
            height=dp(50),
        )
        self.btn_generate.bind(on_press=self.on_generate)
        controls.add_widget(self.btn_generate)
        controls.add_widget(Label(text=''))  # espaciador

        root.add_widget(controls)

        # --- Estado / reporte ---
        self.status_label = Label(
            text='Selecciona dificultad y ronda, luego presiona Generar Pista.',
            font_size=dp(13),
            size_hint_y=None,
            height=dp(60),
            text_size=(Window.width - dp(20), None),
            halign='left',
            valign='top',
        )
        root.add_widget(self.status_label)

        # --- Scroll para la imagen ---
        scroll = ScrollView(size_hint=(1, 1))
        self.image_widget = KivyImage(
            source=resource_path('presentacion.png'),
            allow_stretch=True,
            keep_ratio=True,
        )
        scroll.add_widget(self.image_widget)
        root.add_widget(scroll)

        # --- Boton guardar ---
        self.btn_save = Button(
            text='Guardar Imagen',
            font_size=dp(16),
            background_color=(0.8, 0.1, 0.17, 1),
            size_hint_y=None,
            height=dp(45),
        )
        self.btn_save.bind(on_press=self.on_save)
        self.btn_save.disabled = True
        root.add_widget(self.btn_save)

        # Estado interno
        self.current_pixmap = None
        self.current_dict = {}
        self.current_start = None
        self.generation_time = 0
        self.worker_thread = None

        return root

    # ------------------------------------------------------------------
    def load_resources(self):
        """Carga config_pista.yaml e imagenes de piezas."""
        try:
            with open(resource_path('config_pista.yaml'), 'r', encoding='utf-8') as f:
                self.sets = list(yaml.safe_load_all(f))
            for i, ref in enumerate(self.sets):
                self.sets[i]['reference'] = np.asarray(ref.get('reference'))

            self.images = []
            for ref in self.sets:
                num = ref.get('num')
                img_path = resource_path(f'{num}.png')
                img = Image.open(img_path)
                img = img.resize((128, 128))
                self.images.append(img)
            print(f'[Android] {len(self.images)} piezas cargadas')
        except Exception as e:
            print(f'[Android] Error cargando recursos: {e}')

    # ------------------------------------------------------------------
    def get_params(self):
        """Devuelve (difficulty, dim_row, dim_col, input_randoms) segun UI."""
        difficulty = {'Aventura': 1, 'Desafío': 2, 'Innovación': 3}[self.difficulty_spinner.text]
        ronda = self.round_spinner.text

        import random
        if ronda == 'Ronda 1':
            if difficulty == 1:
                return 1, 3, 3, 9
            elif difficulty == 2:
                if random.choice([True, False]):
                    return 2, 5, 3, 15
                else:
                    return 2, 3, 5, 15
            else:
                if random.choice([True, False]):
                    return 3, 5, 4, 20
                else:
                    return 3, 4, 5, 20
        elif ronda == 'Ronda 2':
            if difficulty == 1:
                return 1, 4, 4, 16
            elif difficulty == 2:
                if random.choice([True, False]):
                    return 2, 5, 4, 20
                else:
                    return 2, 4, 5, 20
            else:
                return 3, 5, 5, 25
        else:  # Ronda Final
            if difficulty == 1:
                return 1, 5, 5, 25
            elif difficulty == 2:
                return 2, 5, 5, 25
            else:
                return 3, 6, 6, 36

    # ------------------------------------------------------------------
    def on_generate(self, instance):
        """Inicia la generacion en un hilo aparte."""
        if self.worker_thread and self.worker_thread.is_alive():
            self.status_label.text = 'Ya hay una generación en curso...'
            return

        difficulty, dim_row, dim_col, input_randoms = self.get_params()
        self.status_label.text = (
            f'Generando pista...\n'
            f'Dificultad: {self.difficulty_spinner.text} | '
            f'Ronda: {self.round_spinner.text} | '
            f'Tablero: {dim_row}x{dim_col}'
        )
        self.btn_generate.disabled = True
        self.btn_save.disabled = True
        self.generation_time = time.time()

        self.worker_thread = threading.Thread(
            target=self._generate_worker,
            args=(difficulty, dim_row, dim_col, input_randoms),
            daemon=True,
        )
        self.worker_thread.start()

    def _generate_worker(self, difficulty, dim_row, dim_col, input_randoms):
        """Hilo de generacion."""
        try:
            canvas, dict_pieces, start_pos = pista_creator.generate_pista_retry(
                difficulty, dim_row, dim_col, input_randoms, self.sets, self.images
            )
            elapsed = time.time() - self.generation_time

            if canvas is None:
                Clock.schedule_once(lambda dt: self._on_generate_error('Generación cancelada o error'), 0)
                return

            # Guardar temporalmente y programar actualizacion
            tmp_path = os.path.join(App.get_running_app().user_data_dir, 'pista_generada.png')
            canvas.save(tmp_path)

            Clock.schedule_once(
                lambda dt: self._on_generate_done(canvas, tmp_path, dict_pieces, start_pos, elapsed, difficulty, dim_row, dim_col),
                0,
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            Clock.schedule_once(lambda dt: self._on_generate_error(str(e)), 0)

    def _on_generate_done(self, canvas, tmp_path, dict_pieces, start_pos, elapsed, difficulty, dim_row, dim_col):
        """Callback en el hilo de UI cuando termina la generacion."""
        self.image_widget.source = tmp_path
        self.image_widget.reload()
        self.current_pixmap = canvas
        self.current_dict = dict_pieces
        self.current_start = start_pos
        self.generation_time = elapsed
        self.btn_generate.disabled = False
        self.btn_save.disabled = False

        # Construir reporte
        dict_sorted = dict(sorted(dict_pieces.items()))
        lines = [
            f'Pista {self.difficulty_spinner.text} - {self.round_spinner.text} - [{dim_row} x {dim_col}]',
            '- Reporte de fichas:',
        ]
        fichas1 = fichas2 = fichas3 = 0
        for key, value in dict_sorted.items():
            if int(key) < 7:
                lines.append(f'    - C1.0{key}  ->  {value}')
                fichas1 += value
                if int(key) < 1:
                    fichas1 -= value
            elif 6 < int(key) < 10:
                lines.append(f'    - C2.0{key}  ->  {value}')
                fichas2 += value
            else:
                if int(key) < 12:
                    lines.append(f'    - C2.{key}  ->  {value}')
                    fichas2 += value
                if int(key) > 11:
                    lines.append(f'    - C3.{key}  ->  {value}')
                    fichas3 += value
        total = sum(dict_pieces.values())
        lines.append(f'     > {total} fichas, {dim_row * 35}cm x {dim_col * 35}cm')

        if self.round_spinner.text == 'Ronda 1':
            puntaje = (fichas1 * 5 + fichas2 * 10 + fichas3 * 15) * 2
            lines.append(f' * Puntaje Máximo: {puntaje}')
        elif self.round_spinner.text == 'Ronda 2':
            puntaje = (fichas1 * 5 + fichas2 * 10 + fichas3 * 15) + (fichas1 * 10 + fichas2 * 20 + fichas3 * 30)
            lines.append(f' * Puntaje Máximo: {puntaje}')
        else:
            puntaje = (fichas1 * 5 + fichas2 * 10 + fichas3 * 15) + (fichas1 * 10 + fichas2 * 20 + fichas3 * 30)
            lines.append(f' * Puntaje Máximo: {puntaje}')

        now = dt.datetime.now()
        lines.append(f'   Generación: {now.day}/{now.month}/{now.year} | {now.hour}:{now.minute}:{now.second}')
        lines.append(f'   Tiempo: {elapsed:.2f} seg. | F{start_pos[0]+1} - C{start_pos[1]+1}')
        self.status_label.text = '\n'.join(lines)

    def _on_generate_error(self, msg):
        self.status_label.text = f'Error: {msg}'
        self.btn_generate.disabled = False
        self.btn_save.disabled = True

    # ------------------------------------------------------------------
    def on_save(self, instance):
        """Guarda la imagen generada en el almacenamiento del dispositivo."""
        if self.current_pixmap is None:
            return
        try:
            import datetime
            stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            # Intentar guardar en Pictures (Android) o en home
            candidates = [
                '/storage/emulated/0/Pictures',
                '/storage/emulated/0/Download',
                os.path.expanduser('~'),
                App.get_running_app().user_data_dir,
            ]
            saved = None
            for folder in candidates:
                if os.path.isdir(folder):
                    path = os.path.join(folder, f'SIGEPIROS_{stamp}.png')
                    try:
                        self.current_pixmap.save(path)
                        saved = path
                        break
                    except Exception:
                        continue
            if saved:
                self.status_label.text = f'Imagen guardada en:\n{saved}'
            else:
                self.status_label.text = 'No se pudo guardar la imagen (sin permisos).'
        except Exception as e:
            self.status_label.text = f'Error al guardar: {e}'


if __name__ == '__main__':
    SigepirossApp().run()

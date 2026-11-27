# ============================================================================
#  SIGEPIROS V1.2.3 - Generador de pistas para robot seguidor de linea
# ----------------------------------------------------------------------------
#  main_1.py  |  Punto de entrada de la aplicacion (interfaz grafica PySide6)
#
#  PROCEDENCIA
#    Este archivo se obtuvo descompilando "Sigepiros-V1.2.3.exe" (paquete
#    PyInstaller, CPython 3.13, magic 3571) con pycdc 0.8.2 (Decompyle++).
#    Fichero de origen en el ejecutable: main_1.pyc
#
#  VERIFICACION
#    El fuente reconstruido se recompilo con CPython 3.13.16 y se comparo su
#    bytecode con el original: 24/24 code objects con el mismo flujo de
#    instrucciones. Las unicas diferencias son 4 instrucciones NOP (sin
#    efecto en ejecucion) y los numeros de linea.
#
#  PROYECTO ORIGINAL
#    https://github.com/eduroboticave/sigepiros
#    Apoyo institucional: MINCYT Venezuela - https://mincyt.gob.ve/
#    Licencia CC BY-NC-SA 4.0
# ============================================================================

import sys
import os
import io
import json
import yaml
import datetime as dt
from PIL import ImageQt, Image
from numpy import asarray
import time
import numpy as np
from PySide6 import QtCore
from PySide6.QtCore import (Qt, QSize, QRunnable, QThread, Signal)
from PySide6.QtWidgets import (QApplication, QMainWindow, QPushButton, QRadioButton, QLabel, QWidget, QHBoxLayout, QVBoxLayout, QSizePolicy, QFileDialog, QMessageBox, QMenu, QScrollArea, QComboBox, QCheckBox, QSpinBox, QFrame)
from PySide6.QtGui import QPixmap, QAction
import pista_creator5

class Worker(QThread):
    result_signal = Signal(QPixmap, str, tuple)
    def __init__(self, difficulty, dim_row, dim_col, input_randoms, sets, images):
        super().__init__()
        self._is_running = True
        self.diff = difficulty
        self.row_dim = dim_row
        self.col_dim = dim_col
        self.randoms_input = input_randoms
        self.images_list = images
        self.sets_pieces = sets

    def run(self):
        if not self._is_running:
            print('detenido hilo')
            return
        pil_image, dict_pieces, start_pos = pista_creator5.generate_pista_retry(self.diff, self.row_dim, self.col_dim, self.randoms_input, self.sets_pieces, self.images_list)
        if not self._is_running:
            return
        dict_pieces = {int(k): int(v) for k, v in dict_pieces.items()}
        dict_pieces_json = json.dumps(dict_pieces)
        with io.BytesIO() as byte_io:
            pil_image.save(byte_io, format='PNG')
            byte_io.seek(0)
            qpixmap = QPixmap()
            qpixmap.loadFromData(byte_io.read())
        self.result_signal.emit(qpixmap, dict_pieces_json, start_pos)

    def stop(self):
        self._is_running = False
        if pista_creator5.stop_button == True:
            self.wait()
            pista_creator5.stop_button = False


class ImageViewerWindow(QMainWindow):
    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Pista Generada')
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.setCentralWidget(self.scroll_area)
        self.image_label = ImageLabel()
        self.image_label.set_pixmap(pixmap)
        self.scroll_area.setWidget(self.image_label)
        self.resize_image_window(pixmap)

    def resize_image_window(self, pixmap):
        screen = QApplication.primaryScreen().availableGeometry()
        max_width = screen.width() - 100
        max_height = screen.height() - 100
        if pixmap.width() > max_width or pixmap.height() > max_height:
            scaled = pixmap.scaled(QSize(max_width, max_height), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.resize(scaled.size())
            return
        self.resize(pixmap.size())


class ImageLabel(QLabel):
    def __init__(self):
        super().__init__()
        self.original_pixmap = None
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.setMinimumSize(0, 0)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.viewer_windows = []

    def set_pixmap(self, pixmap):
        self.original_pixmap = pixmap
        self.update_pixmap()

    def update_pixmap(self):
        if self.original_pixmap is None:
            print('None pixmap')
            return
        scaled_pixmap = self.original_pixmap.scaled(self.width(), self.height(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        super().setPixmap(scaled_pixmap)
        print(scaled_pixmap)

    def resizeEvent(self, event):
        self.update_pixmap()
        super().resizeEvent(event)

    def sizeHint(self):
        return QSize(0, 0)

    def show_context_menu(self, pos):
        if not self.original_pixmap:
            return
        menu = QMenu(self)
        view_action = QAction('Ver en otra ventana', self)
        view_action.triggered.connect(self.open_image_viewer)
        menu.addAction(view_action)
        save_action = QAction('Guardar como...', self)
        save_action.triggered.connect(self.save_image_dialog)
        menu.addAction(save_action)
        menu.exec(self.mapToGlobal(pos))

    def open_image_viewer(self):
        viewer = ImageViewerWindow(self.original_pixmap, self.window())
        viewer.show()
        self.viewer_windows.append(viewer)
        self.viewer_windows = [w for w in self.viewer_windows if w.isVisible()]

    def save_image_dialog(self):
        parent = self.window()
        file_dialog = QFileDialog(parent, 'Guardar Imagen')
        file_dialog.setAcceptMode(QFileDialog.AcceptSave)
        file_dialog.setNameFilter('PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp);;TIFF (*.tiff *.tif);;Todos los Archivos (*)')
        file_dialog.setDefaultSuffix('png')
        if file_dialog.exec():
            selected_file = file_dialog.selectedFiles()[0]
            success = self.original_pixmap.save(selected_file)
            if not success:
                QMessageBox.warning(parent, 'Error al guardar', 'No se pudo guardar imagen en:\n' + selected_file, QMessageBox.StandardButton.Ok)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            print('running in a PyInstaller bundle')
            with open(os.path.abspath(os.path.join(os.path.dirname(__file__), 'config_pista.yaml')), 'r') as f:
                self.sets = yaml.safe_load_all(f)
                self.sets = list(self.sets)
                for i, ref in enumerate(self.sets):
                    self.sets[i]['reference'] = asarray(ref.get('reference'))
                image_paths = []
                for ref in self.sets:
                    image_paths.append(os.path.abspath(os.path.join(os.path.dirname(__file__), f'{ref.get('num')}.png')))
                self.images = [Image.open(path) for path in image_paths]
                width = 128
                height = 128
                for i, img in enumerate(self.images):
                    self.images[i] = img.resize((width, height))
                print('Información de Piezas cargada...')
                print('')
        else:
            print('running in a normal Python process')
            with open('config_pista.yaml', 'r') as f:
                self.sets = yaml.safe_load_all(f)
                self.sets = list(self.sets)
                for i, ref in enumerate(self.sets):
                    self.sets[i]['reference'] = asarray(ref.get('reference'))
                image_paths = []
                for ref in self.sets:
                    image_paths.append(f'{ref.get('num')}.png')
                self.images = [Image.open(path) for path in image_paths]
                print('Información de Piezas cargadas...')
                print('')
                width = 128
                height = 128
                for i, img in enumerate(self.images):
                    self.images[i] = img.resize((width, height))
                print('Información de Piezas cargadas...')
                print('')
        self.setWindowTitle('Generador de Pistas Robot Seguidor de Líneas - SIGEPIROS V1.2.3 | 16-04-2025')
        self.setGeometry(100, 100, 1000, 600)
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        left_column = QVBoxLayout()
        main_layout.addLayout(left_column, stretch=1)
        text_scroll = QScrollArea()
        text_scroll.setWidgetResizable(True)
        text_label = QLabel('                                        SIGEPIROS V1.2.3')
        text_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        text_label.setWordWrap(True)
        text_scroll.setWidget(text_label)
        left_column.addWidget(text_scroll, stretch=2)
        self.text_box = text_label
        config_frame = QFrame()
        config_frame.setFrameShape(QFrame.StyledPanel)
        config_layout = QVBoxLayout(config_frame)
        difficulty_combo = QComboBox()
        difficulty_combo.addItems(['Aventura', 'Desafío', 'Innovación'])
        if difficulty_combo == 'Aventura':
            self.difficutycombo = 1
            nivelcomplejidad = 'Aventura'
        if difficulty_combo == 'Desafío':
            self.difficutycombo = 2
            nivelcomplejidad = 'Desafío'
        if difficulty_combo == 'Innovación':
            self.difficutycombo = 3
            nivelcomplejidad = 'Innovación'
        config_layout.addWidget(difficulty_combo)
        self.difficulty_combo = difficulty_combo
        ronda1 = QRadioButton('Ronda 1')
        ronda2 = QRadioButton('Ronda 2')
        rondafinal = QRadioButton('Ronda Final')
        config_layout.addWidget(ronda1)
        config_layout.addWidget(ronda2)
        config_layout.addWidget(rondafinal)
        self.ronda1 = ronda1
        self.ronda2 = ronda2
        self.rondafinal = rondafinal
        self.ronda1.setChecked(True)
        left_column.addWidget(config_frame, stretch=2)
        self.action_button = QPushButton('Generar Pista')
        left_column.addWidget(self.action_button, stretch=1)
        self.action_button.clicked.connect(self.the_button_was_clicked)
        self.action_button_stop = QPushButton('Detener Generación')
        left_column.addWidget(self.action_button_stop, stretch=1)
        self.action_button_stop.clicked.connect(self.stop_button_clicked)
        self.action_button_stop.setEnabled(False)
        self.image_label = ImageLabel()
        main_layout.addWidget(self.image_label, stretch=2)
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            print('running in a PyInstaller bundle')
            path_to_dat = os.path.abspath(os.path.join(os.path.dirname(__file__), 'presentacion.png'))
            pixmap = QPixmap(path_to_dat)
            if not pixmap.isNull():
                self.image_label.set_pixmap(pixmap)
            else:
                QMessageBox.critical(self, 'Error', 'No se pudo cargar imagen presentación')
        else:
            print('running in a normal Python process')
            pixmap = QPixmap('presentacion.png')
            if not pixmap.isNull():
                self.image_label.set_pixmap(pixmap)
            else:
                QMessageBox.critical(self, 'Error', 'No se pudo cargar imagen presentación')
        self.worker = None
        self.stop_button_pressed = False
        self.experimental = False

    def update_max_pieces(self):
        if self.ronda1.isChecked():
            print('Ronda 1')
            if self.difficulty_combo.currentIndex() == 0:
                self.difficulty = 1
                self.dim_row = 3
                self.dim_col = 3
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 1:
                var = np.random.choice([1, 2])
                if var == 1:
                    self.dim_row = 5
                    self.dim_col = 3
                else:
                    self.dim_row = 3
                    self.dim_col = 5
                self.difficulty = 2
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 2:
                var = np.random.choice([1, 2])
                if var == 1:
                    self.dim_row = 5
                    self.dim_col = 4
                else:
                    self.dim_row = 4
                    self.dim_col = 5
                self.difficulty = 3
                self.input_randoms = self.dim_row * self.dim_col
        if self.ronda2.isChecked():
            print('Ronda 2')
            if self.difficulty_combo.currentIndex() == 0:
                self.difficulty = 1
                self.dim_row = 4
                self.dim_col = 4
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 1:
                var = np.random.choice([1, 2])
                if var == 1:
                    self.dim_row = 5
                    self.dim_col = 4
                else:
                    self.dim_row = 4
                    self.dim_col = 5
                self.difficulty = 2
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 2:
                self.difficulty = 3
                self.dim_row = 5
                self.dim_col = 5
                self.input_randoms = self.dim_row * self.dim_col
        if self.rondafinal.isChecked():
            print('Ronda Final')
            if self.difficulty_combo.currentIndex() == 0:
                self.difficulty = 1
                self.dim_row = 5
                self.dim_col = 5
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 1:
                self.difficulty = 2
                self.dim_row = 5
                self.dim_col = 5
                self.input_randoms = self.dim_row * self.dim_col
            if self.difficulty_combo.currentIndex() == 2:
                self.difficulty = 3
                self.dim_row = 6
                self.dim_col = 6
                self.input_randoms = self.dim_row * self.dim_col

    def the_button_was_clicked(self):
        self.action_button_stop.setEnabled(False)
        self.update_max_pieces()
        print('Dificultad: ', self.difficulty)
        print('Filas: ', self.dim_row)
        print('Columnas: ', self.dim_col)
        print('Fichas línea: ', self.input_randoms)
        self.text_box.setText("                                   Generando pista...\n\n  - Dependiendo del equipo, la generación puede tardar...\n\n  - Sólo si es necesario, presione botón 'Detener Generación.'")
        self.worker = Worker(self.difficulty, self.dim_row, self.dim_col, self.input_randoms, self.sets, self.images)
        self.worker.result_signal.connect(self.show_pista)
        self.action_button.setEnabled(False)
        self.action_button_stop.setEnabled(True)
        self.generation_time = time.time()
        self.worker.start()

    def stop_button_clicked(self):
        pista_creator5.stop_button = True
        self.stop_button_pressed = True
        print('Variable cambiada')
        self.text_box.setText('Deteniendo...')
        self.worker.stop()
        self.action_button.setEnabled(True)
        self.action_button_stop.setEnabled(False)
        self.text_box.setText('                       ¡La generación ha sido detenida!')
        pista_creator5.stop_button = False
        self.stop_button_pressed = False

    def closeEvent(self, event):
        if self.worker is not None:
            self.worker.stop()
        event.accept()

    def show_pista(self, canvas, dict_pieces, start_pos):
        self.generation_time = time.time() - self.generation_time
        self.action_button_stop.setEnabled(False)
        if self.stop_button_pressed:
            canvas = None
            dict_pieces = None
            start_pos = None
            pista_creator5.stop_button = False
            self.stop_button_pressed = False
            print('Detenido por GUI en variable')
        if canvas == None or dict_pieces == None or start_pos == None:
            self.worker.stop()
            self.action_button_stop.setEnabled(False)
            self.action_button.setEnabled(True)
            self.text_box.setText('Generación detenida')
            pista_creator5.stop_button = False
            self.stop_button_pressed = False
            print('Detenido GUI por variable')
            return
        dict_pieces = json.loads(dict_pieces)
        print('RECEIVE PIECES:', dict_pieces)
        print('canvas es:')
        print(canvas)
        image_pista = QPixmap(canvas)
        self.image_label.set_pixmap(image_pista)
        print('dict pieces: ', dict_pieces)
        dict_pieces = {int(k): int(v) for k, v in dict_pieces.items()}
        dict_pieces = dict(sorted(dict_pieces.items()))
        fichas0 = 0
        fichas1 = 0
        fichas2 = 0
        fichas3 = 0
        if self.ronda1.isChecked():
            ronda_ = 'Ronda 1'
        if self.ronda2.isChecked():
            ronda_ = 'Ronda 2'
        if self.rondafinal.isChecked():
            ronda_ = 'Ronda Final'
        string_box = f' Pista {self.difficulty_combo.currentText()} - {ronda_} - [{self.dim_row} x {self.dim_col}]\n - Reporte de fichas:'
        for key, value in dict_pieces.items():
            if int(key) < 7:
                string_box += f'\n    - C1.0{key}  ->  {value}'
                fichas1 = fichas1 + value
                if int(key) < 1:
                    fichas0 = value
                    fichas1 = fichas1 - value
            elif 6 < int(key) < 10:
                string_box += f'\n    - C2.0{key}  ->  {value}'
                fichas2 = fichas2 + value
            else:
                if int(key) < 12:
                    string_box += f'\n    - C2.{key}  ->  {value}'
                    fichas2 = fichas2 + value
                if int(key) > 11:
                    string_box += f'\n    - C3.{key}  ->  {value}'
                    fichas3 = fichas3 + value
        string_box += f'\n     > {sum(dict_pieces.values())} fichas, '
        string_box += f'{self.dim_row * 35}cm x {self.dim_col * 35}cm\n'
        dict_pieces[0] = 0
        if self.ronda1.isChecked():
            string_box += f'\n * Puntaje Máximo {self.difficulty_combo.currentText()}, Ronda 1:  {(fichas1 * 5 + fichas2 * 10 + fichas3 * 15) * 2}'
            string_box += f'\n    . Intento 1:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15}'
            string_box += f'\n    . Intento 2:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15}'
            ronda_ = 'Ronda 1'
        if self.ronda2.isChecked():
            string_box += f'\n * Puntaje Máximo {self.difficulty_combo.currentText()}, Ronda 2:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15 + fichas1 * 10 + fichas2 * 20 + fichas3 * 30}'
            string_box += f'\n    . Intento 1:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15}'
            string_box += f'\n    . Intento 2:  {fichas1 * 10 + fichas2 * 20 + fichas3 * 30}'
            ronda_ = 'Ronda 2'
        if self.rondafinal.isChecked():
            string_box += f'\n * Puntaje Máximo {self.difficulty_combo.currentText()}, Ronda Final:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15 + fichas1 * 10 + fichas2 * 20 + fichas3 * 30}'
            string_box += f'\n    . Intento 1:  {fichas1 * 5 + fichas2 * 10 + fichas3 * 15}'
            string_box += f'\n    . Intento 2:  {fichas1 * 10 + fichas2 * 20 + fichas3 * 30}'
            ronda_ = 'Ronda Final'
        datetime = dt.datetime.today()
        string_box += f'\n\n   Generación: {datetime.day}/{datetime.month}/{datetime.year} | {datetime.hour}:{datetime.minute}:{datetime.second} |'
        string_box += f' {self.generation_time:.2f} seg. | F{start_pos[0] + 1} - C{start_pos[1] + 1} |\n'
        self.text_box.setText(string_box)
        self.action_button.setEnabled(True)
        self.worker.stop()


app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec())

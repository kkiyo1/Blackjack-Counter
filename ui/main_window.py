# ui/main_window.py

import time
import os
import cv2
import keyboard
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QCheckBox, QGroupBox, QApplication
)
from PyQt6.QtCore import Qt
from config import TRANSLATIONS
from ui.styles import MAIN_WINDOW_STYLE, LANG_BTN_STYLE
from ui.overlay import FloatingOverlay
from ui.roi_selector import ROISelector
from utils.screen_grab import ScreenGrabber
from utils.worker import ProcessingThread
from ui.debug_window import DebugWindow
from utils.updater import AutoUpdater
from PyQt6.sip import isdeleted

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.selected_roi = None
        self.roi_window = None
        self.grabber = ScreenGrabber()
        self.overlay = FloatingOverlay()
        self.overlay.reset_requested.connect(self.reset_counter)   
        self.worker_thread = None
        self.current_lang = 'RU'
        self.debug_window = None
        self.last_save_time = 0
        self.save_interval = 2.0
        AutoUpdater.check_for_updates(self)
        self.init_ui()
        self.setup_global_hotkeys()

    def setup_global_hotkeys(self):
        """Регистрация глобальной горячей клавиши '0' для сброса во всей системе"""
        try:
            keyboard.add_hotkey('0', self.reset_counter)
        except Exception as e:
            print(f"Не удалось зарегистрировать хоткей: {e}")

    def handle_debug_frame(self, frame):
        if self.chk_show_bboxes.isChecked():
            if self.debug_window is None:
                self.debug_window = DebugWindow()
                self.debug_window.closed_by_user.connect(self.on_debug_closed_by_user)
            
            if not self.debug_window.isVisible():
                self.debug_window.show()
                
            self.debug_window.update_frame(frame)

    def on_debug_closed_by_user(self):
        """Снимаем галочку, если пользователь сам закрыл окно на крестик"""
        self.chk_show_bboxes.blockSignals(True)
        self.chk_show_bboxes.setChecked(False)
        self.chk_show_bboxes.blockSignals(False)

    def toggle_bboxes_visibility(self, state):
        """Реакция на переключение чекбокса ручками"""
        if not self.chk_show_bboxes.isChecked():
            if self.debug_window and self.debug_window.isVisible():
                self.debug_window.close()

    def init_ui(self):
        self.setFixedSize(380, 380)
        self.setStyleSheet(MAIN_WINDOW_STYLE)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        lang_layout = QHBoxLayout()
        self.btn_lang_ru = QPushButton("RU")
        self.btn_lang_eng = QPushButton("ENG")
        
        for btn in (self.btn_lang_ru, self.btn_lang_eng):
            btn.setFixedWidth(45)
            btn.setCheckable(True)
            btn.setStyleSheet(LANG_BTN_STYLE)

        self.btn_lang_ru.setChecked(True)
        self.btn_lang_ru.clicked.connect(lambda: self.set_language('RU'))
        self.btn_lang_eng.clicked.connect(lambda: self.set_language('ENG'))

        lang_layout.addWidget(self.btn_lang_ru)
        lang_layout.addWidget(self.btn_lang_eng)
        lang_layout.addStretch()

        self.view_group = QGroupBox()
        view_layout = QVBoxLayout()
        self.chk_show_bboxes = QCheckBox()
        self.chk_show_bboxes.stateChanged.connect(self.toggle_bboxes_visibility)
        self.chk_hotkeys = QCheckBox()
        self.chk_hotkeys.setChecked(True)
        view_layout.addWidget(self.chk_show_bboxes)
        view_layout.addWidget(self.chk_hotkeys)
        self.view_group.setLayout(view_layout)

        self.roi_group = QGroupBox()
        roi_layout = QVBoxLayout()
        self.btn_select_roi = QPushButton()
        self.btn_select_roi.clicked.connect(self.start_roi_selection)
        self.lbl_roi_status = QLabel()
        self.lbl_roi_status.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        roi_layout.addWidget(self.btn_select_roi)
        roi_layout.addWidget(self.lbl_roi_status)
        self.roi_group.setLayout(roi_layout)

        self.btn_start = QPushButton()
        self.btn_start.setEnabled(False)
        self.btn_start.setStyleSheet("font-size: 14px; padding: 12px;")
        self.btn_start.clicked.connect(self.toggle_overlay)

        main_layout.addLayout(lang_layout)
        main_layout.addWidget(self.view_group)
        main_layout.addWidget(self.roi_group)
        main_layout.addStretch()
        main_layout.addWidget(self.btn_start)

        self.update_texts()

    def start_roi_selection(self):
        """Запуск/перезапуск выделения области экрана"""
        # 1. Безопасно закрываем старый селектор, если он ещё живет в C++ памяти
        if self.roi_window is not None:
            if not isdeleted(self.roi_window):
                try:
                    self.roi_window.close()
                except RuntimeError:
                    pass
            self.roi_window = None

        screen = QApplication.primaryScreen()
        self.roi_window = ROISelector()
        
        self.roi_window.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        
        self.roi_window.destroyed.connect(lambda: setattr(self, 'roi_window', None))
        
        self.roi_window.region_selected.connect(self.on_roi_selected)
        self.roi_window.show_full_screen(screen.geometry())

    def on_roi_selected(self, region):
        self.selected_roi = region
        self.update_roi_status_text()
        
        if self.selected_roi and self.selected_roi.get('width', 0) > 0:
            self.btn_start.setEnabled(True)

    def update_roi_status_text(self):
        if self.selected_roi:
            self.lbl_roi_status.setText(
                f"ROI: {self.selected_roi['width']}x{self.selected_roi['height']} "
                f"({self.selected_roi['left']},{self.selected_roi['top']})"
            )
        else:
            t = TRANSLATIONS[self.current_lang]
            self.lbl_roi_status.setText(t['roi_status_default'])

    def set_language(self, lang):
        self.btn_lang_ru.setChecked(lang == 'RU')
        self.btn_lang_eng.setChecked(lang == 'ENG')
        self.change_language(lang)

    def change_language(self, lang):
        self.current_lang = lang
        self.update_texts()
        self.overlay.update_language(lang)

    def update_texts(self):
        t = TRANSLATIONS[self.current_lang]
        self.setWindowTitle(t['title_main'])
        self.view_group.setTitle(t['view_group'])
        self.chk_show_bboxes.setText(t['chk_bboxes'])
        self.chk_hotkeys.setText(t['chk_hotkeys'])
        self.roi_group.setTitle(t['roi_group'])
        self.btn_select_roi.setText(t['btn_select_roi'])
        self.update_roi_status_text()
        
        if self.overlay.isVisible():
            self.btn_start.setText(t['btn_start_hide'])
        else:
            self.btn_start.setText(t['btn_start_show'])

    def update_overlay_data(self, running_count):
        r_str = f"+{running_count}" if running_count > 0 else str(running_count)
        self.overlay.lbl_running_count.setText(r_str)

    def reset_counter(self):
        if self.chk_hotkeys.isChecked():
            if self.worker_thread and self.worker_thread.isRunning():
                self.worker_thread.reset_counter()
            self.update_overlay_data(0)

    def toggle_overlay(self):
        t = TRANSLATIONS[self.current_lang]
        if self.overlay.isVisible():
            if self.worker_thread and self.worker_thread.isRunning():
                self.worker_thread.stop()

            if self.debug_window and self.debug_window.isVisible():
                self.debug_window.close()

            self.overlay.hide()
            self.btn_start.setText(t['btn_start_show'])
            self.btn_start.setObjectName("")
            self.btn_start.setStyle(self.btn_start.style())
            self.btn_select_roi.setEnabled(True)
        else:
            if not self.selected_roi:
                return

            show_bboxes_init = self.chk_show_bboxes.isChecked()
            self.worker_thread = ProcessingThread(self.selected_roi, show_bboxes_init)
            self.worker_thread.counts_updated.connect(self.update_overlay_data)
            self.worker_thread.frame_processed.connect(self.handle_debug_frame)
            self.worker_thread.start()

            screen_geometry = QApplication.primaryScreen().geometry()
            self.overlay.move(screen_geometry.width() - 180, 100)
            self.overlay.show()
            self.btn_start.setText(t['btn_start_hide'])
            self.btn_start.setObjectName("btn_stop")
            self.btn_start.setStyle(self.btn_start.style())
            self.btn_select_roi.setEnabled(False)

    def closeEvent(self, event):
        keyboard.unhook_all()
        if self.worker_thread and self.worker_thread.isRunning():
            self.worker_thread.stop()
        if self.debug_window:
            self.debug_window.close()
        if self.roi_window:
            self.roi_window.close()
        event.accept()
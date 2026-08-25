# utils/updater.py

import requests
from PyQt6.QtWidgets import QMessageBox

CURRENT_VERSION = "1.0.0"
VERSION_URL = "..."

class AutoUpdater:
    @staticmethod
    def check_for_updates(parent_widget=None):
        try:
            response = requests.get(VERSION_URL, timeout=3)
            if response.status_code == 200:
                data = response.json()
                latest_version = data.get("latest_version")
                download_url = data.get("download_url")
                changelog = data.get("changelog", "")

                if latest_version and latest_version > CURRENT_VERSION:
                    AutoUpdater.show_update_dialog(parent_widget, latest_version, download_url, changelog)
        except Exception as e:
            print(f"[UPDATER] Не удалось проверить обновления: {e}")

    @staticmethod
    def show_update_dialog(parent, version, url, changelog):
        msg = QMessageBox(parent)
        msg.setWindowTitle("Доступно обновление!")
        msg.setText(f"Вышла новая версия: <b>v{version}</b>")
        msg.setInformativeText(f"Что нового:\n{changelog}\n\nХотите скачать обновление?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if msg.exec() == QMessageBox.StandardButton.Yes:
            import webbrowser
            webbrowser.open(url)
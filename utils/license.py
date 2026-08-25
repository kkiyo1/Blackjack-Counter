import os
import base64
import subprocess
import hashlib
import requests
from PyQt6.QtWidgets import QInputDialog, QLineEdit, QMessageBox

CHECK_LICENSE_URL = base64.b64decode("aHR0cDovLzE5NS4xMzMuOTQuMjI2OjgwODAvYXBpL2NoZWNrX2xpY2Vuc2U=").decode('utf-8')

def get_hwid():
    """Возвращает хэш уникального идентификатора ПК (Windows)"""
    try:
        cmd = "wmic csproduct get uuid"
        uuid = subprocess.check_output(cmd, shell=True).decode().split('\n')[1].strip()
        if not uuid:
            raise ValueError("Empty UUID")
    except Exception:
        uuid = str(os.environ.get('COMPUTERNAME', '')) + str(os.environ.get('USERNAME', ''))

    return hashlib.sha256(uuid.encode()).hexdigest()[:16].upper()


class LicenseManager:
    @staticmethod
    def verify_license(parent_widget=None):
        """Проверяет лицензию при старте программы"""
        hwid = get_hwid()
        config_file = "license.dat"
        saved_tg_id = None
        
        if os.path.exists(config_file):
            with open(config_file, "r") as f:
                saved_tg_id = f.read().strip()

        if not saved_tg_id:
            tg_id, ok = QInputDialog.getText(
                parent_widget,
                "Активация BJ Counter",
                f"Ваш HWID: {hwid}\n\nВведите ваш Telegram ID для проверки подписки:",
                QLineEdit.EchoMode.Normal
            )
            if not ok or not tg_id.strip():
                return False
            saved_tg_id = tg_id.strip()
        try:
            payload = {
                "telegram_id": saved_tg_id,
                "hwid": hwid
            }
            response = requests.post(CHECK_LICENSE_URL, json=payload, timeout=5)
            
            if response.status_code == 200 and response.json().get("status") == "success":
                with open(config_file, "w") as f:
                    f.write(saved_tg_id)
                return True
            else:
                error_msg = response.json().get("message", "Лицензия не найдена или привязана к другому ПК.")
                QMessageBox.critical(parent_widget, "Ошибка лицензии", error_msg)
                if os.path.exists(config_file):
                    os.remove(config_file)
                return False

        except Exception as e:
            QMessageBox.warning(parent_widget, "Ошибка связи", "Не удалось связаться с сервером проверки лицензии.")
            return False
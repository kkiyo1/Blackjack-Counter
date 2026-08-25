import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")

class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Создает таблицу пользователей, если ее еще нет"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    telegram_id INTEGER PRIMARY KEY,
                    username TEXT,
                    language TEXT DEFAULT 'ru',
                    has_paid INTEGER DEFAULT 0,
                    hwid TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def add_or_update_user(self, telegram_id: int, username: str = None, has_paid: int = None):
        """Регистрирует юзера или обновляет статус оплаты"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT has_paid, language FROM users WHERE telegram_id = ?", (telegram_id,))
            row = cursor.fetchone()

            if row is None:
                paid_val = has_paid if has_paid is not None else 0
                cursor.execute(
                    "INSERT INTO users (telegram_id, username, has_paid) VALUES (?, ?, ?)",
                    (telegram_id, username, paid_val)
                )
            else:
                if has_paid is not None:
                    cursor.execute(
                        "UPDATE users SET username = ?, has_paid = ? WHERE telegram_id = ?",
                        (username, has_paid, telegram_id)
                    )
                else:
                    cursor.execute(
                        "UPDATE users SET username = ? WHERE telegram_id = ?",
                        (username, telegram_id)
                    )
            conn.commit()

    def get_user_language(self, telegram_id: int) -> str:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT language FROM users WHERE telegram_id = ?", (telegram_id,))
            row = cursor.fetchone()
            return row[0] if row and row[0] else 'ru'

    def set_user_language(self, telegram_id: int, lang: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET language = ? WHERE telegram_id = ?", (lang, telegram_id))
            conn.commit()

    def check_license(self, telegram_id: int, hwid: str) -> tuple[bool, str]:
        """
        Главная функция проверки подписки и привязки к железу (HWID).
        Возвращает (Успех: bool, Сообщение: str)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT has_paid, hwid FROM users WHERE telegram_id = ?", (telegram_id,))
            row = cursor.fetchone()

            # 1. Если пользователя нет в базе или у него нет подписки
            if not row or row[0] != 1:
                return False, "У вас нет активной подписки. Оплатите доступ в Telegram-боте."

            saved_hwid = row[1]

            # 2. Если HWID ещё не привязан — привязываем первый ПК
            if not saved_hwid:
                cursor.execute("UPDATE users SET hwid = ? WHERE telegram_id = ?", (hwid, telegram_id))
                conn.commit()
                return True, "Лицензия успешно активирована и привязана к данному ПК!"

            # 3. Если HWID уже привязан, проверяем совпадение
            if saved_hwid == hwid:
                return True, "Лицензия подтверждена!"
            else:
                return False, "Ваша подписка привязана к другому ПК. Смена устройства через поддержку."
            
    def get_stats_registered(self, start_date: str, end_date: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT count(*) FROM users WHERE DATE(created_at) BETWEEN ? AND ?",
                (start_date, end_date)
            )
            return cursor.fetchone()[0]

    def get_stats_paid(self, start_date: str, end_date: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT count(*) FROM users WHERE has_paid = 1 AND DATE(created_at) BETWEEN ? AND ?",
                (start_date, end_date)
            )
            return cursor.fetchone()[0]
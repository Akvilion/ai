import sqlite3
import json
import os
from typing import Dict, Any, List, Optional


# Шлях до бази даних
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "objects.db")


def init_database():
    """
    Ініціалізує базу даних та створює необхідні таблиці
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Таблиця для базових об'єктів
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS objects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            english_name TEXT NOT NULL,
            class_name TEXT NOT NULL,
            світ TEXT NOT NULL,
            абстракція TEXT NOT NULL,
            фізичний TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Таблиця для додаткових характеристик
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS characteristics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            object_id INTEGER NOT NULL,
            key TEXT NOT NULL,
            value TEXT NOT NULL,
            FOREIGN KEY (object_id) REFERENCES objects(id) ON DELETE CASCADE,
            UNIQUE(object_id, key)
        )
    """)

    # Індекс для швидкого пошуку
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_object_name ON objects(name)
    """)

    conn.commit()
    conn.close()


def save_object(
    name: str,
    english_name: str,
    class_name: str,
    світ: str,
    абстракція: str,
    фізичний: str,
    characteristics: Dict[str, str]
) -> bool:
    """
    Зберігає об'єкт у базу даних

    Args:
        name: Назва об'єкта українською
        english_name: Англійська назва
        class_name: Назва класу (напр. AppleObject)
        світ: Категорія світу
        абстракція: Рівень абстракції
        фізичний: Чи є фізичним
        characteristics: Словник додаткових характеристик

    Returns:
        True якщо збереження успішне, False якщо помилка
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Зберігаємо базовий об'єкт
        cursor.execute("""
            INSERT INTO objects (name, english_name, class_name, світ, абстракція, фізичний)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, english_name, class_name, світ, абстракція, фізичний))

        object_id = cursor.lastrowid

        # Зберігаємо характеристики
        for key, value in characteristics.items():
            cursor.execute("""
                INSERT INTO characteristics (object_id, key, value)
                VALUES (?, ?, ?)
            """, (object_id, key, value))

        conn.commit()
        conn.close()
        return True

    except sqlite3.IntegrityError as e:
        print(f"Помилка: об'єкт з такою назвою вже існує")
        return False
    except Exception as e:
        print(f"Помилка при збереженні об'єкта: {e}")
        return False


def object_exists(name: str) -> bool:
    """
    Перевіряє чи існує об'єкт в базі даних

    Args:
        name: Назва об'єкта українською

    Returns:
        True якщо об'єкт існує, False якщо ні
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM objects WHERE name = ?", (name,))
        count = cursor.fetchone()[0]

        conn.close()
        return count > 0

    except Exception as e:
        print(f"Помилка при перевірці існування об'єкта: {e}")
        return False


def get_object(name: str) -> Optional[Dict[str, Any]]:
    """
    Отримує інформацію про об'єкт з бази даних

    Args:
        name: Назва об'єкта українською

    Returns:
        Словник з інформацією про об'єкт або None якщо не знайдено
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Отримуємо базову інформацію
        cursor.execute("""
            SELECT id, name, english_name, class_name, світ, абстракція, фізичний
            FROM objects WHERE name = ?
        """, (name,))

        row = cursor.fetchone()
        if not row:
            conn.close()
            return None

        object_id, name, english_name, class_name, світ, абстракція, фізичний = row

        # Отримуємо характеристики
        cursor.execute("""
            SELECT key, value FROM characteristics WHERE object_id = ?
        """, (object_id,))

        characteristics = {}
        for key, value in cursor.fetchall():
            characteristics[key] = value

        conn.close()

        return {
            'name': name,
            'english_name': english_name,
            'class_name': class_name,
            'світ': світ,
            'абстракція': абстракція,
            'фізичний': фізичний,
            'characteristics': characteristics
        }

    except Exception as e:
        print(f"Помилка при отриманні об'єкта: {e}")
        return None


def get_all_objects() -> List[Dict[str, Any]]:
    """
    Отримує всі об'єкти з бази даних

    Returns:
        Список словників з інформацією про об'єкти
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, english_name, class_name, світ, абстракція, фізичний
            FROM objects ORDER BY created_at DESC
        """)

        objects = []
        for row in cursor.fetchall():
            object_id, name, english_name, class_name, світ, абстракція, фізичний = row

            # Отримуємо характеристики для кожного об'єкта
            cursor.execute("""
                SELECT key, value FROM characteristics WHERE object_id = ?
            """, (object_id,))

            characteristics = {}
            for key, value in cursor.fetchall():
                characteristics[key] = value

            objects.append({
                'name': name,
                'english_name': english_name,
                'class_name': class_name,
                'світ': світ,
                'абстракція': абстракція,
                'фізичний': фізичний,
                'characteristics': characteristics
            })

        conn.close()
        return objects

    except Exception as e:
        print(f"Помилка при отриманні списку об'єктів: {e}")
        return []


def delete_object(name: str) -> bool:
    """
    Видаляє об'єкт з бази даних

    Args:
        name: Назва об'єкта українською

    Returns:
        True якщо видалення успішне, False якщо помилка
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM objects WHERE name = ?", (name,))

        conn.commit()
        deleted = cursor.rowcount > 0
        conn.close()

        return deleted

    except Exception as e:
        print(f"Помилка при видаленні об'єкта: {e}")
        return False


# Ініціалізуємо базу даних при імпорті модуля
init_database()

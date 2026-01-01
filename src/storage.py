"""
Модуль для роботи зі збереженням об'єктів.
Використовує базу даних SQLite через модуль database.
"""

from src.database import (
    object_exists as db_object_exists,
    save_object as db_save_object,
    get_object as db_get_object,
    get_all_objects as db_get_all_objects
)


def object_exists(object_name: str) -> bool:
    """
    Перевіряє чи існує вже об'єкт у базі даних

    Args:
        object_name: Назва об'єкта українською

    Returns:
        True якщо об'єкт вже існує, False якщо ні
    """
    return db_object_exists(object_name)


def save_object_class(english_name: str, original_name: str, characteristics: dict) -> bool:
    """
    Зберігає новий об'єкт у базу даних

    Args:
        english_name: Англійська назва класу
        original_name: Оригінальна назва українською
        characteristics: Словник з характеристиками об'єкта

    Returns:
        True якщо збереження успішне, False якщо помилка
    """
    try:
        class_name = f"{english_name}Object"

        success = db_save_object(
            name=original_name,
            english_name=english_name,
            class_name=class_name,
            світ=characteristics.get('світ', 'невідомо'),
            абстракція=characteristics.get('абстракція', 'невідомо'),
            фізичний=characteristics.get('фізичний', 'невідомо'),
            characteristics=characteristics.get('characteristics', {})
        )

        if success:
            print(f"[OK] Об'єкт {class_name} успішно збережено в базу даних")

        return success

    except Exception as e:
        print(f"Помилка при збереженні об'єкта: {e}")
        return False


def get_object_info(object_name: str) -> dict:
    """
    Отримує інформацію про існуючий об'єкт з бази даних

    Args:
        object_name: Назва об'єкта українською

    Returns:
        Словник з інформацією про об'єкт або None якщо не знайдено
    """
    return db_get_object(object_name)


def list_all_objects() -> list:
    """
    Повертає список всіх збережених об'єктів

    Returns:
        Список назв об'єктів
    """
    try:
        objects = db_get_all_objects()
        return [obj['name'] for obj in objects]
    except Exception as e:
        print(f"Помилка при отриманні списку об'єктів: {e}")
        return []

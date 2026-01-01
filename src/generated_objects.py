"""
Цей файл динамічно завантажує об'єкти з бази даних SQLite.
Об'єкти зберігаються в базі даних та створюються при імпорті модуля.
"""

from dataclasses import dataclass, make_dataclass
from src.models import BaseObject
from src.database import get_all_objects


def _load_objects_from_db():
    """
    Завантажує всі об'єкти з бази даних та створює їх як глобальні змінні
    """
    objects = get_all_objects()

    for obj_data in objects:
        try:
            # Створюємо поля для dataclass
            fields = [
                (key, str, value)
                for key, value in obj_data['characteristics'].items()
            ]

            # Динамічно створюємо клас
            cls = make_dataclass(
                obj_data['class_name'],
                fields,
                bases=(BaseObject,),
                namespace={
                    '__doc__': f"Автоматично згенерований клас для '{obj_data['name']}'"
                }
            )

            # Створюємо екземпляр об'єкта
            instance = cls(
                name=obj_data['name'],
                світ=obj_data['світ'],
                абстракція=obj_data['абстракція'],
                фізичний=obj_data['фізичний'],
                **obj_data['characteristics']
            )

            # Додаємо клас та екземпляр в глобальний простір імен
            globals()[obj_data['class_name']] = cls
            globals()[obj_data['name']] = instance

        except Exception as e:
            print(f"Помилка при завантаженні об'єкта '{obj_data['name']}': {e}")


# Завантажуємо всі об'єкти при імпорті модуля
_load_objects_from_db()

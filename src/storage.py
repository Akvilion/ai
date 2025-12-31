import os
import importlib
import sys


# Використовуємо відносний шлях від поточного файлу
GENERATED_FILE = os.path.join(os.path.dirname(__file__), "generated_objects.py")


def object_exists(object_name: str) -> bool:
    """
    Перевіряє чи існує вже dataclass для цього об'єкта

    Args:
        object_name: Назва об'єкта українською

    Returns:
        True якщо об'єкт вже існує, False якщо ні
    """
    try:
        # Читаємо файл і шукаємо змінну з такою назвою
        if not os.path.exists(GENERATED_FILE):
            return False

        with open(GENERATED_FILE, 'r', encoding='utf-8') as f:
            content = f.read()

        # Шукаємо визначення змінної (наприклад: "яблуко = ")
        search_pattern = f"{object_name} = "
        return search_pattern in content

    except Exception as e:
        print(f"Помилка при перевірці існування об'єкта: {e}")
        return False


def save_object_class(english_name: str, original_name: str, class_code: str) -> bool:
    """
    Зберігає новий dataclass у файл generated_objects.py

    Args:
        english_name: Англійська назва класу
        original_name: Оригінальна назва українською
        class_code: Python код для додавання

    Returns:
        True якщо збереження успішне, False якщо помилка
    """
    try:
        # Додаємо код в кінець файлу
        with open(GENERATED_FILE, 'a', encoding='utf-8') as f:
            f.write(class_code)

        print(f"[OK] Клас {english_name}Object успішно збережено")
        return True

    except Exception as e:
        print(f"Помилка при збереженні класу: {e}")
        return False


def get_object_info(object_name: str) -> dict:
    """
    Отримує інформацію про існуючий об'єкт

    Args:
        object_name: Назва об'єкта українською

    Returns:
        Словник з інформацією про об'єкт або None якщо не знайдено
    """
    try:
        # Динамічний імпорт модуля
        spec = importlib.util.spec_from_file_location("generated_objects", GENERATED_FILE)
        module = importlib.util.module_from_spec(spec)
        sys.modules["generated_objects"] = module
        spec.loader.exec_module(module)

        # Отримуємо об'єкт
        if hasattr(module, object_name):
            obj = getattr(module, object_name)
            return {
                'name': obj.name,
                'світ': obj.світ,
                'абстракція': obj.абстракція,
                'фізичний': obj.фізичний,
                'class_name': obj.__class__.__name__
            }
        else:
            return None

    except Exception as e:
        print(f"Помилка при отриманні інформації про об'єкт: {e}")
        return None


def list_all_objects() -> list:
    """
    Повертає список всіх збережених об'єктів

    Returns:
        Список назв об'єктів
    """
    try:
        if not os.path.exists(GENERATED_FILE):
            return []

        with open(GENERATED_FILE, 'r', encoding='utf-8') as f:
            content = f.read()

        # Шукаємо всі визначення змінних (рядки що містять " = " і назву класу з Object)
        objects = []
        for line in content.split('\n'):
            if ' = ' in line and 'Object(' in line:
                # Витягуємо назву змінної
                var_name = line.split(' = ')[0].strip()
                if var_name and not var_name.startswith('#'):
                    objects.append(var_name)

        return objects

    except Exception as e:
        print(f"Помилка при отриманні списку об'єктів: {e}")
        return []

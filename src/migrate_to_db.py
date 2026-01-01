"""
Скрипт для міграції об'єктів з generated_objects.py в базу даних SQLite
"""

import sys
import os
import re

# Додаємо батьківську директорію до sys.path для імпортів
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import save_object


def parse_generated_file(file_path):
    """
    Парсить файл generated_objects.py та витягує всі об'єкти

    Returns:
        Список словників з інформацією про об'єкти
    """
    if not os.path.exists(file_path):
        print(f"Файл {file_path} не знайдено")
        return []

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    objects = []

    # Регулярний вираз для пошуку класів
    class_pattern = r'@dataclass\s+class\s+(\w+)\(BaseObject\):\s+"""Автоматично згенерований клас для \'(\w+)\'"""\s+((?:\s+\w+:\s+str\s+=\s+"[^"]+"\s*)+)'

    # Регулярний вираз для пошуку екземплярів
    instance_pattern = r'(\w+)\s+=\s+(\w+)\(\s+name="([^"]+)",\s+світ="([^"]+)",\s+абстракція="([^"]+)",\s+фізичний="([^"]+)"\s+\)'

    # Знаходимо всі класи
    classes = {}
    for match in re.finditer(class_pattern, content):
        class_name = match.group(1)
        original_name = match.group(2)
        fields_text = match.group(3)

        # Парсимо поля класу
        characteristics = {}
        field_pattern = r'(\w+):\s+str\s+=\s+"([^"]+)"'
        for field_match in re.finditer(field_pattern, fields_text):
            field_name = field_match.group(1)
            field_value = field_match.group(2)
            characteristics[field_name] = field_value

        # Визначаємо english_name з class_name (видаляємо "Object")
        english_name = class_name.replace('Object', '')

        classes[class_name] = {
            'class_name': class_name,
            'english_name': english_name,
            'original_name': original_name,
            'characteristics': characteristics
        }

    # Знаходимо всі екземпляри та додаємо базову інформацію
    for match in re.finditer(instance_pattern, content):
        var_name = match.group(1)
        class_name = match.group(2)
        name = match.group(3)
        світ = match.group(4)
        абстракція = match.group(5)
        фізичний = match.group(6)

        if class_name in classes:
            obj = classes[class_name].copy()
            obj.update({
                'name': name,
                'світ': світ,
                'абстракція': абстракція,
                'фізичний': фізичний
            })
            objects.append(obj)

    return objects


def migrate_objects():
    """
    Виконує міграцію об'єктів з файлу в базу даних
    """
    generated_file = os.path.join(os.path.dirname(__file__), "generated_objects.py")

    print(f"{'='*60}")
    print(f"МІГРАЦІЯ ОБ'ЄКТІВ З ФАЙЛУ В БАЗУ ДАНИХ")
    print(f"{'='*60}\n")

    print(f"[*] Читання файлу {generated_file}...")
    objects = parse_generated_file(generated_file)

    if not objects:
        print("[!] Не знайдено об'єктів для міграції")
        return

    print(f"[OK] Знайдено {len(objects)} об'єктів\n")

    success_count = 0
    error_count = 0

    for obj in objects:
        print(f"[*] Міграція '{obj['name']}'...")

        try:
            result = save_object(
                name=obj['name'],
                english_name=obj['english_name'],
                class_name=obj['class_name'],
                світ=obj['світ'],
                абстракція=obj['абстракція'],
                фізичний=obj['фізичний'],
                characteristics=obj['characteristics']
            )

            if result:
                print(f"[OK] '{obj['name']}' успішно мігровано")
                success_count += 1
            else:
                print(f"[ERROR] Не вдалося мігрувати '{obj['name']}' (можливо вже існує)")
                error_count += 1

        except Exception as e:
            print(f"[ERROR] Помилка при міграції '{obj['name']}': {e}")
            error_count += 1

        print()

    print(f"{'='*60}")
    print(f"ПІДСУМОК МІГРАЦІЇ")
    print(f"{'='*60}")
    print(f"  Успішно: {success_count}")
    print(f"  Помилок: {error_count}")
    print(f"  Всього: {len(objects)}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    migrate_objects()

import sys
import os

# Додаємо батьківську директорію до sys.path для імпортів
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generator import translate_to_english, generate_characteristics, create_class_code
from src.storage import object_exists, save_object_class, get_object_info, list_all_objects


def main():
    """Головна функція CLI утиліти"""

    # Перевірка аргументів
    if len(sys.argv) < 2:
        print("Використання: python src/main.py <назва_об'єкта>")
        print("\nПриклади:")
        print("  python src/main.py яблуко")
        print("  python src/main.py стіл")
        print("  python src/main.py любов")
        print("\nДля перегляду всіх збережених об'єктів:")
        print("  python src/main.py --list")
        return

    object_name = sys.argv[1]

    # Спеціальна команда для списку об'єктів
    if object_name == "--list":
        objects = list_all_objects()
        if objects:
            print(f"Знайдено {len(objects)} об'єктів:")
            for obj in objects:
                print(f"  - {obj}")
        else:
            print("Ще немає збережених об'єктів")
        return

    print(f"{'='*60}")
    print(f"Обробка об'єкта: '{object_name}'")
    print(f"{'='*60}\n")

    # Перевірка чи існує об'єкт
    print(f"[*] Перевірка чи існує об'єкт '{object_name}'...")

    if object_exists(object_name):
        print(f"[OK] Об'єкт '{object_name}' вже існує!\n")

        # Показуємо інформацію про об'єкт
        info = get_object_info(object_name)
        if info:
            print("Інформація про об'єкт:")
            print(f"  Назва: {info['name']}")
            print(f"  Клас: {info['class_name']}")
            print(f"  Світ: {info['світ']}")
            print(f"  Абстракція: {info['абстракція']}")
            print(f"  Фізичний: {info['фізичний']}")
        return

    print(f"[!] Об'єкт не знайдено\n")

    # Переклад на англійську
    print(f"[*] Переклад назви на англійську...")
    try:
        english_name = translate_to_english(object_name)
        print(f"[OK] Переклад: {object_name} -> {english_name}\n")
    except Exception as e:
        print(f"[ERROR] Помилка перекладу: {e}")
        return

    # Генерація характеристик через GPT
    print(f"[*] Генерація характеристик через GPT...")
    try:
        characteristics = generate_characteristics(object_name)
        print(f"[OK] Отримано характеристики:\n")

        print("  Базові категорії:")
        print(f"    - Світ: {characteristics.get('світ')}")
        print(f"    - Абстракція: {characteristics.get('абстракція')}")
        print(f"    - Фізичний: {characteristics.get('фізичний')}\n")

        print("  Додаткові характеристики:")
        for key, value in characteristics.get('characteristics', {}).items():
            print(f"    - {key}: {value}")
        print()

    except Exception as e:
        print(f"[ERROR] Помилка генерації: {e}")
        return

    # Створення коду класу
    print(f"[*] Створення dataclass...")
    try:
        class_code = create_class_code(english_name, object_name, characteristics)
        class_name = f"{english_name}Object"
        print(f"[OK] Створено клас: {class_name}\n")
    except Exception as e:
        print(f"[ERROR] Помилка створення класу: {e}")
        return

    # Збереження
    print(f"[*] Збереження у файл...")
    if save_object_class(english_name, object_name, class_code):
        print(f"\n{'='*60}")
        print(f"[SUCCESS] УСПІШНО!")
        print(f"  Об'єкт '{object_name}' збережено як {class_name}")
        print(f"  Файл: src/generated_objects.py")
        print(f"{'='*60}")
    else:
        print(f"[ERROR] Не вдалося зберегти об'єкт")


if __name__ == "__main__":
    main()

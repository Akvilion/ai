import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def translate_to_english(word: str) -> str:
    """
    Перекладає слово на англійську для назви класу

    Args:
        word: Слово для перекладу (українською)

    Returns:
        Переклад слова англійською у PascalCase
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Ти перекладач. Переклади слово на англійську. Відповідь має бути ТІЛЬКИ одне слово англійською, без пояснень."
                },
                {
                    "role": "user",
                    "content": word
                }
            ],
            temperature=0.3,
        )

        translation = response.choices[0].message.content.strip()
        # Конвертуємо у PascalCase
        return translation.capitalize()

    except Exception as e:
        print(f"Помилка при перекладі: {e}")
        # Якщо помилка - повертаємо оригінальне слово
        return word.capitalize()


def generate_characteristics(object_name: str) -> dict:
    """
    Генерує характеристики об'єкта через GPT

    Args:
        object_name: Назва об'єкта українською

    Returns:
        Словник з характеристиками:
        {
            'світ': 'значення',
            'абстракція': 'значення',
            'фізичний': 'значення',
            'characteristics': {
                'характеристика1': 'значення1',
                'характеристика2': 'значення2',
                ...
            }
        }
    """
    prompt = f"""Проаналізуй об'єкт "{object_name}" і надай наступну інформацію у форматі JSON:

1. Базові категорії (текстові значення):
   - світ: до якого світу належить (матеріальний/віртуальний/абстрактний)
   - абстракція: рівень абстракції (конкретний об'єкт/концепція/ідея)
   - фізичний: чи є фізичним (так/ні/частково)

2. Додаткові характеристики (3-5 штук):
   Додай 3-5 найважливіших характеристик цього об'єкта. Це можуть бути:
   - Фізичні властивості (колір, розмір, вага, форма, текстура)
   - Функціональні властивості (призначення, використання)
   - Семантичні властивості (значення, асоціації)

   Назви характеристик пиши УКРАЇНСЬКОЮ мовою.
   Значення мають бути короткими і описовими.

Формат відповіді (JSON):
{{
    "світ": "значення",
    "абстракція": "значення",
    "фізичний": "значення",
    "characteristics": {{
        "характеристика1": "значення1",
        "характеристика2": "значення2"
    }}
}}

Відповідай ТІЛЬКИ JSON без додаткового тексту."""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Ти експерт у визначенні характеристик об'єктів. Відповідай строго у форматі JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
        )

        content = response.choices[0].message.content.strip()

        # Видаляємо можливі markdown блоки коду
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        # Парсимо JSON
        data = json.loads(content)

        return data

    except json.JSONDecodeError as e:
        print(f"Помилка парсингу JSON: {e}")
        print(f"Отримана відповідь: {content}")
        raise
    except Exception as e:
        print(f"Помилка при генерації характеристик: {e}")
        raise


def create_class_code(english_name: str, original_name: str, characteristics: dict) -> str:
    """
    Створює Python код для нового dataclass'а

    Args:
        english_name: Англійська назва для класу
        original_name: Оригінальна назва (українською)
        characteristics: Словник характеристик з generate_characteristics()

    Returns:
        Python код для додавання у generated_objects.py
    """
    class_name = f"{english_name}Object"

    # Формуємо поля класу
    fields = []
    for char_name, char_value in characteristics.get('characteristics', {}).items():
        fields.append(f'    {char_name}: str = "{char_value}"')

    fields_str = '\n'.join(fields)

    # Формуємо код класу
    code = f'''

@dataclass
class {class_name}(BaseObject):
    """Автоматично згенерований клас для '{original_name}'"""
{fields_str}


# Екземпляр об'єкта
{original_name} = {class_name}(
    name="{original_name}",
    світ="{characteristics.get('світ', 'невідомо')}",
    абстракція="{characteristics.get('абстракція', 'невідомо')}",
    фізичний="{characteristics.get('фізичний', 'невідомо')}"
)
'''

    return code

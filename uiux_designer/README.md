# UI/UX Designer — каркас

Агент UI/UX дизайнера платформы Florica: цифровой брендбук, дизайн-токены,
библиотека компонентов и проверка доступности (WCAG AA).

## Модули
- `services/tokens.py` — палитра, типографика, сетка 4px.
- `services/accessibility.py` — контрастность + WCAG AA.
- `services/components.py` — каталог компонентов и ключевые экраны.
- `services/brandbook.py` — брендбук FlORiCa HoReCa.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| GET | `/brandbook` | брендбук |
| GET | `/tokens/colors` `/tokens/typography` `/tokens/spacing` | токены |
| GET | `/components` `/screens` | UI-кит и экраны |
| POST | `/accessibility/contrast` | WCAG AA |

## Палитра Minimalist Luxury
- ivory #F6F1E7 (фон), sage #8A9B7C (акцент), charcoal #33332E (текст), gold #BFA76A (декор).

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

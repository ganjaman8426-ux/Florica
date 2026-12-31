# Trust, Safety & Fraud Prevention — каркас

Агент безопасности и комплаенса: верификация контрагентов,
антифрод-скоринг, блокировка эскроу и комплаенс-контроль.

## Модули
- `services/verification.py` — проверка документов.
- `services/fraud.py` — риск-скоринг и блокировки.
- `services/escrow.py` — блокировка выплат без фотоотчётов.
- `services/compliance.py` — проверка на соответствие закону РМ.

## Endpoints
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/verify` | верификация контрагента |
| POST | `/fraud/risk` | антифрод-скоринг |
| POST | `/escrow/check` | блокировка выплаты |
| POST | `/compliance/check` | комплаенс договора |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

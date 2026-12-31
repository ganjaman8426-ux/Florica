# QA Agent — каркас

QA-агент (Quality Assurance & SLA Controller): гейткипер качества
перед эскроу-выплатами.

## Роль: Escrow Gate QC
Независимый «гейткипер эскроу»: разблокировка выплат 38/30/18/14 возможна
только после прохождения QC. Полная связка:
- **QC_PHOTO** — фотоотчёт флориста до выезда;
- **DELIVERY_INSTALL** — фотоотчёт доставки/монтажа (CONFIRMED_ACT_AND_PHOTO);
- **доверие** — подозрение на подмену фото/обход → ANTI_BYPASS_ALERT → trust_safety_agent (Жора);
- **эскроу-гейт** — escrow_gate_passed = true только при approved + delivery_confirmed.

## Модуль
- `services/qa.py` — скоринг, вердикт, эскалация, эскроу-гейт.

## Чек-лист
freshness · composition · packaging · safety · sla_timing · cold_chain.
Штраф: minor −5, major −15, critical −40.

## Endpoint
| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/check` | вердикт QA по чек-листу |

## Запуск
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

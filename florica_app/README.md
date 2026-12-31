# FLORiCa — мобильное приложение (Flutter, B2C)

Кроссплатформенное приложение для Android и iPhone (одна кодовая база).

## Стек
- Flutter / Dart 3
- `http` для REST API (florica_core)
- Палитра FlORiCa HoReCa: ivory `#F6F1E7`, sage `#8A9B7C`, charcoal `#33332E`, gold `#BFA76A`

## Экраны
- Авторизация/регистрация (JWT)
- Каталог букетов (GridView)
- Детали букета + «Заказать»
- Оформление заказа (предоплата/эскроу)
- Мои заказы + статусы
- Трекинг доставки (трек-номер → статус)
- Экран подрядчика-флориста (приём/отклонение заказов + QC-фотоотчёты)
- Панель координатора (заказы / флористы / назначения)

## Подключение к бэкенду
Базовый URL по умолчанию: `https://florica.md/api/v1` (меняется в
`lib/services/api_client.dart`). Эндпоинты: `POST /auth/login`,
`POST /auth/register`, `GET /bouquets`, `POST/GET /orders`,
`GET /shipments/track/{number}` (трекинг — Poșta-модуль),
`GET /assignments?florist_id=`, `POST /assignments/{id}/transition`,
`POST /assignments/{id}/qc` (флорист — florist_agent).

## Запуск
```bash
flutter pub get
flutter run            # Android / iOS
```

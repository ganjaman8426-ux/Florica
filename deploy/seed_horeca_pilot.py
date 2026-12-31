#!/usr/bin/env python3
"""seed_horeca_pilot.py — запуск пилота B2B HoReCa через API florica_core.

Только стандартная библиотека. Переменные окружения:
  FLORICA_API_URL      — базовый URL API (по умолчанию http://localhost:8000)
  FLORICA_ADMIN_TOKEN  — JWT администратора/координатора (не обязателен для регистрации)
  DRY_RUN              — "1" = только печатать запросы, не отправлять
"""
import json
import os
import sys
import urllib.error
import urllib.request

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

API_URL = os.environ.get("FLORICA_API_URL", "http://localhost:8000").rstrip("/")
DRY_RUN = os.environ.get("DRY_RUN", "0") == "1"

# 10 заведений HoReCa (роль client_b2b)
HORECA_CLIENTS = [
    ("Отель Gloria", "gloria.hotel@example.md", "+37360000001"),
    ("Randevu Hotel", "randevu.hotel@example.md", "+37360000002"),
    ("ECO Hotel Gagauz Sofrası", "eco.gagauzsofrasi@example.md", "+37360000003"),
    ("Tierra Restaurant", "tierra.restaurant@example.md", "+37360000004"),
    ("Storys", "storys@example.md", "+37360000005"),
    ("Gagauz Sofrası", "gagauz.sofrasi@example.md", "+37360000006"),
    ("Restaurant Select", "restaurant.select@example.md", "+37360000007"),
    ("Andy's Pizza", "andys.pizza@example.md", "+37360000008"),
    ("Loft Cafebar", "loft.cafebar@example.md", "+37360000009"),
    ("Muzeu", "muzeu@example.md", "+37360000010"),
]

# Флористы-подрядчики (роль contractor) — ЗАМЕНИТЕ на реальные контакты.
FLORISTS = [
    ("Мария Флорист", "maria.florist@example.md", "+37361000001", "florist"),
    ("Елена Декор", "elena.decor@example.md", "+37361000002", "decorator"),
]

PASSWORD = "ChangeMe!2026"


def post(path, payload, token=""):
    url = f"{API_URL}{path}"
    body = json.dumps(payload, ensure_ascii=False).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    if DRY_RUN:
        print(f"[DRY-RUN] POST {path} {json.dumps(payload, ensure_ascii=False)}")
        return {}
    try:
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print(f"  ! HTTP {e.code}: {e.read().decode()}")
        return {}


def register(full_name, email, phone, role_name):
    return post(
        "/api/v1/auth/register",
        {
            "email": email,
            "phone": phone,
            "password": PASSWORD,
            "full_name": full_name,
            "role_name": role_name,
        },
    )


def main():
    print(f"API: {API_URL} | DRY_RUN: {DRY_RUN}")

    # 1) Регистрируем HoReCa-клиентов + создаём B2B-абонемент
    print("\n=== HoReCa-клиенты ===")
    for name, email, phone in HORECA_CLIENTS:
        r = register(name, email, phone, "client_b2b")
        token = r.get("token", "")
        status = "dry-run" if DRY_RUN else ("ок" if token else "ошибка")
        print(f"  {name}: {status}")
        if token:
            post(
                "/api/v1/orders",
                {
                    "order_type": "b2b_horeca_subscription",
                    "total_amount_bani": 145000,  # 1450 MDL
                    "delivery_address": f"{name}, Чадыр-Лунга",
                },
                token,
            )

    # 2) Регистрируем флористов (contractor) + создаём профили подрядчиков
    print("\n=== Флористы ===")
    for name, email, phone, category in FLORISTS:
        r = register(name, email, phone, "contractor")
        token = r.get("token", "")
        status = "dry-run" if DRY_RUN else ("ок" if token else "ошибка")
        print(f"  {name} ({category}): {status}")
        if token:
            post(
                "/api/v1/contractors",
                {"category": category, "company_name": name, "bio": ""},
                token,
            )

    print("\nГотово.")


if __name__ == "__main__":
    main()

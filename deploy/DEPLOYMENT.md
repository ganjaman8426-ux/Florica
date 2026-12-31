# Пошаговая инструкция запуска FLORiCa на сервере

Цель: развернуть 22 backend-сервиса + инфраструктуру на Ubuntu 22.04 (Hetzner, IP 5.222.100.41).

## 0. Требования

- Ubuntu 22.04, доступ по SSH, права sudo.
- Домен `florica.md` (A-запись на 5.222.100.41).
- Сертификаты SSL (или certbot).

## 1. Установка Docker

```bash
sudo apt-get update
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# перелогиниться
docker --version && docker compose version
```

## 2. Подготовка файлов

```bash
cd /opt
git clone <репозиторий> florica   # или скопировать workspace
cd florica
bash deploy/setup_dockerfiles.sh   # разложить Dockerfile по сервисам
cp deploy/.env.example deploy/.env
nano deploy/.env                    # заменить пароли
```

## 3. Сертификаты

Положить `fullchain.pem` + `privkey.pem` в `deploy/nginx-certs/`,
**либо** настроить certbot:

```bash
sudo apt-get install -y certbot
sudo certbot certonly --standalone -d florica.md -d www.florica.md
sudo cp /etc/letsencrypt/live/florica.md/fullchain.pem deploy/nginx-certs/
sudo cp /etc/letsencrypt/live/florica.md/privkey.pem deploy/nginx-certs/
```

## 4. Запуск

```bash
cd /opt/florica/deploy
docker compose up -d --build
docker compose ps          # все контейнеры healthy/running
```

## 5. Проверка

```bash
# PostgreSQL: 14 таблиц схемы t488
docker exec florica-postgres-1 psql -U florica -d florica -c "\dt"

# Redis Streams
docker exec florica-redis-1 redis-cli ping              # PONG
docker exec florica-redis-1 redis-cli XADD test f v

# API
curl https://florica.md/api/v1/bouquets                 # каталог
curl https://florica.md/api/v1/streams                  # справочник потоков

# Grafana
curl -I https://florica.md/grafana/                     # 200 OK
```

## 6. Запуск пилота (B2B HoReCa)

Через API `florica_core`:
1. Завести 10 пилотных заведений (Отель Gloria, Randevu Hotel, ECO Hotel Gagauz Sofrası, Tierra Restaurant, Storys, Gagauz Sofrası, Отель «Юг», Кофейня БРИКА, Гастро-маркет Appetite, BRO ROLLS) — `POST /api/v1/auth/register` (role client_b2b).
2. Завести флористов — `POST /api/v1/auth/register` (role contractor) + `florist_agent /florists`.
3. Назначить флориста на заказ — `florist_agent POST /assignments`.

## 7. Остановка / обновление

```bash
docker compose down        # остановить (данные в volume сохраняются)
docker compose pull        # обновить образы
docker compose up -d --build
```

## 8. Что дальше (этапы после первого запуска)

- Миграция агентов с SQLite на PostgreSQL (tenant_id / отдельные БД).
- Подключение реального платёжного шлюза (maib / paynet) к вебхуку.
- Авто-продление сертификатов (certbot renew + cron).
- CI/CD (GitHub Actions): сборка образов + деплой.

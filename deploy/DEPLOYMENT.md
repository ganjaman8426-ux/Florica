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

```bash
# Засеять 10 заведений + флористов через API
FLORICA_API_URL="https://florica.md/api/v1" python3 deploy/seed_horeca_pilot.py
```

Заведения: Отель Gloria, Randevu Hotel, ECO Hotel Gagauz Sofrası, Tierra Restaurant,
Storys, Gagauz Sofrası, Restaurant Select, Andy's Pizza, Loft Cafebar, Muzeu.

## 7. Остановка / обновление / автозапуск

```bash
# Быстрый redeploy (git pull + Dockerfile + пересборка + перезапуск)
sudo bash deploy/redeploy.sh

# Вручную
docker compose down          # остановить (данные в volume сохраняются)
docker compose up -d --build # пересобрать и запустить

# Автозапуск при перезагрузке сервера (systemd)
sudo bash deploy/install_systemd.sh
systemctl status florica.service
```

## 8. Что дальше (этапы после первого запуска)

- Миграция агентов с SQLite на PostgreSQL (tenant_id / отдельные БД).
- Подключение реального платёжного шлюза (maib / paynet) к вебхуку.
- Авто-продление сертификатов (certbot renew + cron).
- CI/CD (GitHub Actions): сборка образов + деплой.

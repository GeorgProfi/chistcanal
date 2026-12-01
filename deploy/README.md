# Развёртывание на сервере

Статический сайт: достаточно nginx (или Docker с nginx). Backend не нужен.

**Текущий сервер:** `152.114.192.201`  
**Домен:** `chistcanal43.duckdns.org` (DuckDNS → A-запись на этот IP)

## Требования

- Linux VPS (Ubuntu 22.04+ / Debian 12+) или любой хост с Docker
- Домен **chistcanal43.duckdns.org** указывает на **152.114.192.201**
- Открытые порты **80** и **443** (для HTTPS)

## Вариант 1 — Docker (рекомендуется)

На сервере (`152.114.192.201`):

```bash
sudo apt update && sudo apt install -y git docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
# перелогиньтесь

git clone https://github.com/GeorgProfi/chistcanal.git /opt/chistcanal
cd /opt/chistcanal
docker compose up -d --build
```

Проверка по IP: `http://152.114.192.201:8080/ustranit-zasor/` (порт задаётся через `HTTP_PORT` в `.env` или в `docker-compose.yml`).

По домену (после DuckDNS и порта 80): `http://chistcanal43.duckdns.org/ustranit-zasor/`

Чтобы слушать порт 80 напрямую:

```bash
HTTP_PORT=80 docker compose up -d --build
```

Обновление после правок:

```bash
chmod +x deploy/pull-and-restart.sh
./deploy/pull-and-restart.sh
```

### HTTPS с Certbot (хостовой nginx + прокси на контейнер)

1. Поднимите контейнер на `127.0.0.1:8080`.
2. Установите nginx и certbot на хосте, проксируйте `proxy_pass http://127.0.0.1:8080;`, `server_name chistcanal43.duckdns.org;`.
3. `sudo certbot --nginx -d chistcanal43.duckdns.org`

Либо смонтируйте сертификаты в контейнер и раскомментируйте блок SSL в `deploy/nginx.conf`.

## Вариант 2 — только nginx (без Docker)

```bash
git clone https://github.com/GeorgProfi/chistcanal.git /var/www/chistcanal
sudo cp deploy/nginx-host.conf.example /etc/nginx/sites-available/chistcanal
sudo ln -s /etc/nginx/sites-available/chistcanal /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d chistcanal43.duckdns.org
```

## Структура URL

Корень редиректит на `/ustranit-zasor/`. Внутренние ссылки абсолютные от `/` — document root должен быть **корень репозитория**, не подпапка `ustranit-zasor`.

## SEO

- `robots.txt` и `sitemap.xml` в корне репозитория
- При выкладке на DuckDNS имеет смысл обновить canonical в HTML и URL в `sitemap.xml` на `https://chistcanal43.duckdns.org/...`

## Локальная проверка перед выкладкой

```bash
docker compose up --build
# или
python -m http.server 8080
```
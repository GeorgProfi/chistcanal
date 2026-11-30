# Развёртывание на сервере

Статический сайт: достаточно nginx (или Docker с nginx). Backend не нужен.

## Требования

- Linux VPS (Ubuntu 22.04+ / Debian 12+) или любой хост с Docker
- Домен **засор.рус** (punycode `xn--80anwid.xn--p1acf`) → A-запись на IP сервера
- Открытые порты **80** и **443** (для HTTPS)

## Вариант 1 — Docker (рекомендуется)

На сервере:

```bash
sudo apt update && sudo apt install -y git docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
# перелогиньтесь

git clone https://github.com/GeorgProfi/chistcanal.git /opt/chistcanal
cd /opt/chistcanal
docker compose up -d --build
```

Проверка: `http://IP:8080/ustranit-zasor/` (порт задаётся через `HTTP_PORT` в `.env` или в `docker-compose.yml`).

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
2. Установите nginx и certbot на хосте, проксируйте `proxy_pass http://127.0.0.1:8080;`.
3. `sudo certbot --nginx -d xn--80anwid.xn--p1acf -d засор.рус`

Либо смонтируйте сертификаты в контейнер и раскомментируйте блок SSL в `deploy/nginx.conf`.

## Вариант 2 — только nginx (без Docker)

```bash
git clone https://github.com/GeorgProfi/chistcanal.git /var/www/chistcanal
sudo cp deploy/nginx-host.conf.example /etc/nginx/sites-available/chistcanal
sudo ln -s /etc/nginx/sites-available/chistcanal /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d xn--80anwid.xn--p1acf
```

## Структура URL

Корень редиректит на `/ustranit-zasor/`. Внутренние ссылки абсолютные от `/` — document root должен быть **корень репозитория**, не подпапка `ustranit-zasor`.

## SEO

- `robots.txt` и `sitemap.xml` в корне репозитория
- Canonical URL в HTML уже указывают на `https://xn--80anwid.xn--p1acf/...`

## Локальная проверка перед выкладкой

```bash
docker compose up --build
# или
python -m http.server 8080
```
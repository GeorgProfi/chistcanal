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

### HTTPS (Let's Encrypt) — рекомендуется

Перед выпуском сертификата:

1. DuckDNS: **chistcanal43** → **152.114.192.201**
2. Открыты порты **80** и **443**: `sudo ufw allow 80,443/tcp` (если ufw включён)
3. По домену без `:8080` открывается сайт: `curl -sI http://chistcanal43.duckdns.org/ustranit-zasor/ | head -1` → **200** или **301**

#### Вариант A — Certbot на хосте + nginx-прокси (проще всего)

Контейнер не занимает публичные 80/443 — их использует nginx на VPS.

```bash
cd ~/chistcanal
cat > .env <<'EOF'
HTTP_BIND=127.0.0.1
HTTP_PORT=8080
EOF
docker compose up -d --build

sudo apt install -y nginx certbot python3-certbot-nginx
sudo cp deploy/nginx-host-proxy.conf.example /etc/nginx/sites-available/chistcanal
sudo ln -sf /etc/nginx/sites-available/chistcanal /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx

# Проверка HTTP по домену
curl -sI http://chistcanal43.duckdns.org/ustranit-zasor/ | head -3

sudo certbot --nginx -d chistcanal43.duckdns.org
```

Certbot спросит e-mail, согласие с ToS и (опционально) рассылку. После этого в конфиге появится **HTTPS** и редирект с HTTP.

Проверка: `https://chistcanal43.duckdns.org/ustranit-zasor/`

Продление (обычно уже в таймере systemd): `sudo certbot renew --dry-run`

#### Вариант B — SSL внутри Docker

Если **не** ставите nginx на хосте:

1. `HTTP_BIND=0.0.0.0` и `HTTP_PORT=80` в `.env`, перезапустите compose.
2. Освободите порт 80: `docker compose stop`
3. `sudo apt install -y certbot`
4. `sudo certbot certonly --standalone -d chistcanal43.duckdns.org`
5. В `docker-compose.yml` раскомментируйте проброс **443**, добавьте volume:
   `- /etc/letsencrypt:/etc/letsencrypt:ro`
6. В `deploy/nginx.conf` раскомментируйте блок `listen 443 ssl` и пути к сертификатам, пересоберите: `docker compose up -d --build`
7. Продление: остановить контейнер, `certbot renew`, снова поднять (или настроить hook).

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

- `robots.txt`, `sitemap.xml` и canonical в HTML указывают на `https://chistcanal43.duckdns.org/...`

## Локальная проверка перед выкладкой

```bash
docker compose up --build
# или
python -m http.server 8080
```
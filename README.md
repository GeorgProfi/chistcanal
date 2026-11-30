# Сайт «Чистка канализации» (Киров)

Статический сайт: устранение засоров и гидропромывка. Телефон **+7 (922) 919-49-45**, почта **chistcanal43@gmail.com**.

Репозиторий: https://github.com/GeorgProfi/chistcanal

---

## Развёртывание на сервере (VPS)

### Что нужно заранее

1. Сервер Linux (Ubuntu 22.04+ / Debian 12+) с **Docker** и **docker compose**.
2. Домен **засор.рус** (в DNS: punycode `xn--80anwid.xn--p1acf`) → **A-запись** на IP сервера.
3. Порты **80** (и **443** для HTTPS) открыты в файрволе.

### Первая установка

Подключитесь по SSH и выполните:

```bash
sudo apt update
sudo apt install -y git docker.io docker-compose-v2
sudo usermod -aG docker "$USER"
# выйдите из SSH и зайдите снова, чтобы группа docker применилась

git clone https://github.com/GeorgProfi/chistcanal.git /opt/chistcanal
cd /opt/chistcanal
HTTP_PORT=80 docker compose up -d --build
```

Проверка:

- `http://ВАШ_IP/ustranit-zasor/` — главная
- `http://ВАШ_IP/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/` — гидропромывка

После привязки домена откройте те же URL с **https://засор.рус/...**

**Важно:** в nginx document root должен быть **корень репозитория** (папки `ustranit-zasor/`, `site/`, `index.html` в корне). Не выкладывайте только подпапку `ustranit-zasor`.

### HTTPS (Let's Encrypt)

На хосте с установленным nginx:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d xn--80anwid.xn--p1acf -d засор.рус
```

Если сайт только в Docker на порту 80, типичная схема: **хостовой nginx** проксирует на `127.0.0.1:8080`, certbot настраивает SSL на хосте. Подробности и альтернативы — в [deploy/README.md](deploy/README.md).

### Обновление сайта после правок в GitHub

На сервере:

```bash
cd /opt/chistcanal
chmod +x deploy/pull-and-restart.sh   # один раз
./deploy/pull-and-restart.sh
```

Или вручную:

```bash
cd /opt/chistcanal
git pull --ff-only origin main
docker compose up -d --build
```

### Без Docker (только nginx)

```bash
git clone https://github.com/GeorgProfi/chistcanal.git /var/www/chistcanal
sudo cp deploy/nginx-host.conf.example /etc/nginx/sites-available/chistcanal
sudo ln -s /etc/nginx/sites-available/chistcanal /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

---

## Локальный запуск (Windows)

```powershell
cd c:\Users\Georg\PycharmProjects\zasor
python -m http.server 8080
```

- http://localhost:8080/ustranit-zasor/ — устранение засоров
- http://localhost:8080/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/ — гидропромывка
- http://localhost:8080/ — редирект на главную

Локально через Docker (если установлен Docker Desktop):

```powershell
cd c:\Users\Georg\PycharmProjects\zasor
docker compose up --build
```

Сайт: http://localhost:8080/ustranit-zasor/

---

## Структура проекта

| Путь | Описание |
|------|----------|
| `index.html` | Редирект на `/ustranit-zasor/` |
| `ustranit-zasor/index.html` | Главная, прайс `#zr-price` |
| `prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/` | Страница гидропромывки |
| `site/templates/assets/` | CSS, JS, изображения |
| `site/templates/fragments/` | Фрагменты (прайс, мессенджеры в шапке) |
| `tools/` | Скрипты правок HTML (после скачивания с оригинала) |
| `deploy/` | nginx, Docker, скрипт обновления на сервере |
| `robots.txt`, `sitemap.xml` | SEO |

### Правки контента

1. Меняйте страницы или фрагменты в `site/templates/fragments/`.
2. Для синхронизации прайса на обе страницы: `python tools/sync_price_board.py`.
3. Закоммитьте и запушьте в GitHub, на сервере — `git pull` и пересборка контейнера.

---

## Публикация изменений в GitHub

```powershell
cd c:\Users\Georg\PycharmProjects\zasor
git add -A
git status
git commit -m "описание изменений"
git push
```
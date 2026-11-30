# Локальная копия сайта — Чистка канализации (Киров)

## Запуск

```powershell
cd c:\Users\Georg\PycharmProjects\zasor
python -m http.server 8080
```

- http://localhost:8080/ustranit-zasor/ — устранение засоров
- http://localhost:8080/prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/ — гидропромывка
- http://localhost:8080/ — редирект на главную

## Содержимое

- `ustranit-zasor/index.html` — «Устранить засор» (прайс на странице, блок `#zr-price`)
- `prochistka-kanalizaczii/gidrodinamicheskaya-prochistka/index.html` — гидродинамическая прочистка
- `site/templates/assets/` — стили, скрипты, изображения
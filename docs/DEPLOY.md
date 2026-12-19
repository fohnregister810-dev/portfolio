# Деплой и проверка

## 1. Как устроен деплой

- Хостинг: GitHub Pages.
- Источник: ветка `main`, корень репозитория.
- Сборки нет: файлы отдаются как есть.
- `.nojekyll` отключает Jekyll.
- После push в `main` Pages пересобирается автоматически за 30–90 секунд.

## 2. Настройки Pages

1. Открыть https://github.com/fohnregister810-dev/portfolio/settings/pages
2. Source: **Deploy from a branch**
3. Branch: **main**, folder: **/ (root)**
4. Save.
5. Дождаться сборки.

## 3. Проверка

### Статус сборки

```bash
gh api repos/fohnregister810-dev/portfolio/pages/builds/latest --jq ".status"
```

Ожидаемо: `built`.

### Главная

```bash
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/
```

Ожидаемо: `200`.

### Страницы кейсов и EN

```bash
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/cases/takt.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/cases/zayavki.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/cases/uchet.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/cases/analitika.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/cases/evm.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/en/
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/en/cases/analitika.html
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/en/cases/evm.html
```

### Картинки, видео, PDF и SEO

```bash
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/screens/takt/05-dashboard-obshchaya-kartina.webp
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/screens/analitika/01-upravlencheskaya-svodka.webp
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/video/takt-obzor.mp4
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/video/takt-obzor-poster.webp
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/takt/demo-vedomost.html
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/portfolio-dmitry.pdf
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/assets/og-cover.png
curl.exe -s -I -o NUL -w "%{http_code} %{content_type}\n" https://fohnregister810-dev.github.io/portfolio/sitemap.xml
```

Ожидаемо: `200` с соответствующим `content_type` (`image/webp`, `video/mp4`, `application/pdf`, `application/xml`).

## 4. Кэш

- GitHub Pages/CDN может держать файлы 5–10 минут.
- Браузер — сильнее.
- Если заменили картинку с тем же именем: Ctrl+F5, `?v=2`, или новое имя файла.

## 5. Откат

Если сломали сайт:

```bash
git log --oneline -5
git revert <commit>
git push origin main
```

Или вернуть файл из предыдущего коммита:

```bash
git checkout <commit> -- index.html
git commit -m "Откат index.html"
git push origin main
```

## 6. Ошибки

| Симптом | Что проверить |
|---|---|
| 404 на главной | Pages включён? ветка main? `.nojekyll` на месте? |
| 404 на картинке | путь, регистр, имя файла |
| Старая версия | кэш, `?v=`, подождать |
| Build errored | сломанный HTML, битый файл, неверная кодировка |
| 403 при push | авторизация `gh`, права аккаунта |
| Долгая сборка | очередь GitHub, подождать 2–3 минуты |

## 7. Свой домен (позже)

1. Купить домен.
2. В Settings → Pages → Custom domain указать домен.
3. В DNS: CNAME на `fohnregister810-dev.github.io`.
4. Включить Enforce HTTPS.
5. Добавить `CNAME` в репозиторий.

## 8. Что не делать

- Не включать GitHub Actions для сборки: сайт статический.
- Не менять источник Pages на `/docs`.
- Не удалять `.nojekyll`.
- Не публиковать код и реальные данные.

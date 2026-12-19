# GitHub: доступ, публикация и маршрут для агента

> Публикация из облачной сессии Claude (основной проверенный маршрут) описана в `PASSPORT.md`, раздел 8.
> Этот файл — маршрут через компьютер владельца и веб-интерфейс GitHub.

## 1. Адреса

| Что | Адрес |
|---|---|
| Репозиторий | https://github.com/fohnregister810-dev/portfolio |
| Сайт | https://fohnregister810-dev.github.io/portfolio/ |
| Профиль | https://github.com/fohnregister810-dev |
| Ветка | `main` |

Репозиторий **публичный**: читать и клонировать можно без авторизации. Пуш — только под
аккаунтом `fohnregister810-dev`.

## 2. Маршрут для человека (через браузер)

1. Открыть https://github.com/fohnregister810-dev/portfolio
2. Войти в аккаунт `fohnregister810-dev` (логин/пароль — у владельца, в репозитории не хранятся).
3. Файлы: `index.html`, `cases/`, `assets/`.
4. Правки — через веб-редактор GitHub (карандаш) или локально.
5. Commit changes → ветка `main`.
6. Через 30–90 секунд проверить https://fohnregister810-dev.github.io/portfolio/

Настройки Pages:

- Repository → **Settings** → **Pages**
- Source: **Deploy from a branch**
- Branch: **main**, folder: **/ (root)**
- Custom domain: нет
- Enforce HTTPS: включено

## 3. Маршрут для агента (через CLI)

### Шаг 1. Проверить авторизацию

```bash
gh auth status
```

Ожидаемо:

```
github.com
  ✓ Logged in to github.com account fohnregister810-dev
  - Token scopes: 'gist', 'read:org', 'repo', 'workflow'
```

Если не авторизован — **не запрашивай пароль и токен**. Попроси человека выполнить:

```bash
gh auth login
```

И повтори проверку.

### Шаг 2. Клонировать

```bash
git clone https://github.com/fohnregister810-dev/portfolio.git
cd portfolio
```

### Шаг 3. Создать ветку (для крупных правок)

```bash
git checkout -b feature/название
```

Малые правки (текст, картинка) можно делать в `main`.

### Шаг 4. Проверить локально

```bash
python -m http.server 8765 --directory .
```

Открыть http://127.0.0.1:8765/

### Шаг 5. Закоммитить и запушить

```bash
git status --short
git add index.html cases/takt.html assets/screens/takt/05-dashboard-obshchaya-kartina.webp
git commit -m "Такт 2.1: обновил скриншот дашборда"
git push origin main
```

Если ветка новая:

```bash
git push -u origin feature/название
gh pr create --fill
```

### Шаг 6. Проверить Pages

```bash
gh api repos/fohnregister810-dev/portfolio/pages/builds/latest --jq ".status"
```

Ожидаемо `built`. Затем:

```bash
curl.exe -s -o NUL -w "%{http_code}\n" https://fohnregister810-dev.github.io/portfolio/
```

## 4. Как устроен деплой

- GitHub Pages собирает сайт из ветки `main`, корень репозитория.
- `.nojekyll` отключает Jekyll — все файлы отдаются как есть.
- Никакой сборки нет: что лежит в репозитории, то и на сайте.
- Кэш браузера и CDN GitHub может держать картинки 5–10 минут. При замене файла
  с тем же именем — обновить страницу с Ctrl+F5 или добавить `?v=2`.

## 5. Ошибки и решения

| Симптом | Причина | Решение |
|---|---|---|
| Сайт 404 после push | Pages ещё собирается | подождать 60 сек, проверить build status |
| Сайт 404 постоянно | Pages не включён или не та ветка | Settings → Pages → main / root |
| Картинка 404 | неверный путь или имя | проверить регистр, путь от корня |
| Старая картинка | кэш | Ctrl+F5, `?v=2`, подождать |
| `gh: not logged in` | токен истёк | человек выполняет `gh auth login` |
| `push rejected` | нет прав или другая ветка | проверить аккаунт, `git pull --rebase` |
| Build `errored` | сломанный HTML/битый файл | смотреть лог, откатить коммит |
| 403 при push | нет доступа к аккаунту | не менять remote, попросить владельца |

## 6. Безопасность

- Не печатать токен `gho_...` в чат и логи.
- Не добавлять `.env`, `*.key`, `*.pem`, пароли.
- Не делать `gh auth logout` без необходимости.
- Не менять remote на чужой репозиторий.
- Не публиковать код систем и реальные данные.
- Не добавлять телефон и email из резюме.

## 7. Полезные команды

```bash
gh repo view fohnregister810-dev/portfolio
gh repo list fohnregister810-dev --limit 20
gh api repos/fohnregister810-dev/portfolio/pages
gh api repos/fohnregister810-dev/portfolio/pages/builds/latest
git log --oneline -10
git remote -v
git status --short
```

## 8. Что не делать

- Не создавать новый репозиторий вместо `portfolio`.
- Не менять имя репозитория без обновления ссылок на сайте и в hh.
- Не включать GitHub Actions для сборки: сайт статический, сборка не нужна.
- Не добавлять `node_modules`, `package.json`, сборщики.

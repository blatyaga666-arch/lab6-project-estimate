# Смета небольшого проекта

Серверное приложение на FastAPI для расчёта сметы по работам и материалам. Пользователь передаёт название проекта и список позиций с количеством и ценой за единицу; API возвращает сумму каждой позиции и общий итог. Денежные значения считаются через `Decimal`, чтобы избежать ошибок двоичной арифметики.

## Методы API

- `GET /health` — проверка состояния.
- `POST /api/v1/estimates/calculate` — расчёт сметы.

Пример тела POST-запроса:

```json
{
  "project_name": "Ремонт комнаты",
  "items": [
    {"name": "Краска", "quantity": 2, "unit_price": "1250.50"},
    {"name": "Работа мастера", "quantity": 3, "unit_price": "800.00"}
  ]
}
```

Ответ содержит `line_total` для каждой позиции и `total` для всей сметы. Количество должно быть положительным целым числом, цена — неотрицательной и не более чем с двумя знаками после запятой. Данные не сохраняются между запросами.

## Локальный запуск

Требуются Python 3.10+ и Docker.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Swagger UI FastAPI будет доступен на `http://localhost:8000/docs`.

## Тесты

```bash
pip install -r requirements.txt
pytest -q
```

Тесты проверяют расчёт строк и итога, валидацию количества и цены, пустой список позиций, HTTP-методы и CORS для страницы документации.

## Docker

```bash
docker build -t project-estimate-api .
docker run -d --name project-estimate-api --restart unless-stopped -p 8001:8000 project-estimate-api
curl http://localhost:8001/health
```

Порт `8001` выбран, чтобы не конфликтовать с другими сервисами на Ubuntu-сервере. При конфликте выберите другой свободный порт и замените его в команде слева от `:8000`.

## OpenAPI и GitHub Pages

Файл `docs/openapi.yaml` описывает API, а `docs/index.html` публикует его через Swagger UI. Перед публикацией замените `servers[0].url` в `docs/openapi.yaml` на HTTPS-адрес Ubuntu-сервера, если Swagger UI должен отправлять запросы на сервер. GitHub Pages работает по HTTPS; браузер может блокировать вызовы к API по обычному HTTP.

В GitHub откройте **Settings → Pages → Build and deployment → Source** и выберите **GitHub Actions**. После публикации укажите URL страницы документации в поле **About → Website** репозитория.

## GitHub Actions и GHCR

`.github/workflows/ci-cd.yml` запускает тесты при Pull Request. При push в `main` после успешных тестов workflow публикует Swagger-документацию в GitHub Pages и Docker-образ в GHCR с тегами `latest` и коротким SHA коммита. После первого push образа измените видимость пакета GHCR на **Public**, чтобы его можно было скачать без авторизации.

Путь к образу будет иметь вид `ghcr.io/ИМЯ_ПОЛЬЗОВАТЕЛЯ/ИМЯ_РЕПОЗИТОРИЯ:latest`.

## Перенос на Ubuntu через FileZilla

Загрузи ZIP-архив на сервер, распакуй его в `~/lab6-project-estimate`, затем в терминале выполни:

```bash
cd ~/lab6-project-estimate
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -q
docker build -t project-estimate-api .
docker run -d --name project-estimate-api --restart unless-stopped -p 8001:8000 project-estimate-api
curl http://localhost:8001/health
```

Если имя контейнера уже занято, сначала проверь его командой `docker ps -a --filter name=project-estimate-api`. Удаляй существующий контейнер только если убедился, что это контейнер этой лабораторной.

## Создание репозитория

Создай пустой публичный репозиторий GitHub, затем выполни в каталоге проекта (подставив URL своего репозитория):

```bash
git init
git branch -M main
git add .
git commit -m "Lab 6: project estimate API and CI/CD"
git remote add origin <URL_РЕПОЗИТОРИЯ>
git push -u origin main
```

Не вводи пароль GitHub в терминале. При HTTPS push используй Personal Access Token как пароль и не отправляй его в чат.

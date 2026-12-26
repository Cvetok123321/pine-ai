# PINE AI (этап 1)
## Запуск
1. Токен бота: @BotFather. Ключ AI: https://aistudio.google.com/apikey (есть платные тарифы).
2. `cp .env.example .env`, заполнить.
3. `docker compose up -d --build`
4. Направить HTTPS-домен (Caddy или nginx) на порт 8000 и указать его в WEBAPP_URL. Без HTTPS Mini App не откроется.

Тесты: `pip install -r requirements.txt pytest && python -m pytest`

## GitHub Pages
GitHub Pages размещает только интерфейс. Для переводов и Telegram-бота отдельно нужен постоянно работающий HTTPS backend с переменными `BOT_TOKEN`, `GEMINI_API_KEY` и `WEBAPP_URL`.

После включения GitHub Pages через GitHub Actions добавьте в настройках репозитория Actions variable `PINE_API_BASE` со значением HTTPS-адреса backend и повторно запустите workflow `Deploy GitHub Pages`. В backend задайте `WEBAPP_URL` равным адресу Pages, например `https://<владелец>.github.io/pine-ai/`.

Не загружайте `.env` в GitHub. Для backend задавайте ключи только через секреты выбранного хостинга.

### Render
В репозитории есть `render.yaml` для Render Blueprint. Создайте Blueprint из этого репозитория, введите `BOT_TOKEN` и новый `GEMINI_API_KEY` только в форме Render и подтвердите тариф Starter (платный, постоянно работающий). После создания скопируйте HTTPS URL сервиса и добавьте его в GitHub: **Settings → Secrets and variables → Actions → Variables** как `PINE_API_BASE`. Повторно запустите `Deploy GitHub Pages`.

## Важно
- Премиум эмодзи работают, если у владельца бота есть Telegram Premium (или у бота купленный на Fragment username).
- Переводы инструктажа делает AI: ответственный сотрудник должен проверить их до использования. Исходные правила: rules.json.
- Аудио и фото сервер не сохраняет, но они отправляются в Google Gemini. Для GDPR нужны согласие и договор обработки данных.
- Озвучка зависит от голосов устройства.

## Дальше
PostgreSQL и роли, организации, админ-панель, свои фразы и история, документы, видео, AI-ассистент.

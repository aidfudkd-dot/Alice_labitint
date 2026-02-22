# Развертывание на Render

## Шаг 1: Создайте GitHub репозиторий

1. Инициализируйте git в проекте:
   ```bash
   git init
   git add .
   git commit -m "Initial commit: Alice Labyrinth Skill"
   ```

2. Создайте новый репозиторий на GitHub и загрузите код:
   ```bash
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/alice-labyrinth.git
   git push -u origin main
   ```

## Шаг 2: Создайте приложение на Render

1. Перейдите на [render.com](https://render.com)
2. Создайте новый аккаунт или авторизуйтесь
3. Нажмите **New +** → **Web Service**
4. Выберите **Deploy from a Git repository**
5. Подключите ваш GitHub репозиторий
6. Заполните параметры:
   - **Name**: `alice-labyrinth-skill`
   - **Environment**: `Python 3`
   - **Region**: выберите ближайший регион
   - **Branch**: `main`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app`

7. В разделе **Environment** добавьте переменные (опционально):
   - `PYTHON_VERSION`: `3.11`

8. Нажмите **Deploy Web Service**

## Шаг 3: Получите URL вашего приложения

После успешного развертывания Render предоставит вам URL вида:
```
https://alice-labyrinth-skill.onrender.com
```

## Шаг 4: Настройте Webhook в Яндекс Консоли

1. Перейдите в [Яндекс Developer Console](https://developer.yandex.ru/)
2. Откройте ваш навык → **Параметры навыка**
3. В разделе **Webhook** установите URL:
   ```
   https://alice-labyrinth-skill.onrender.com/alice
   ```
4. Сохраните изменения

## Совет: Холодный старт на Render

Бесплатный план Render может переводить приложение в "спящий режим" после 15 минут неактивности. Для производства:
- Используйте платный план **Standard**
- Или установите мониторинг через [uptimerobot.com](https://uptimerobot.com) для периодического пинга

## Проверка логов

В панели Render → ваш сервис → **Logs** можно смотреть логи в реальном времени.

## Тестирование

После развертывания можете протестировать endpoint:
```bash
curl -X POST https://alice-labyrinth-skill.onrender.com/alice \
  -H "Content-Type: application/json" \
  -d '{"session":{"session_id":"test123","message_id":0,"user_id":"user123"},"request":{"command":"Начать игру"},"version":"1.0"}'
```
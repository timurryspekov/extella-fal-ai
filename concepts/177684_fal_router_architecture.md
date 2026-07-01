# concept_id: 177684
# fal.ai Router — fal.extella.ai

Сервис генерации изображений и видео через fal.ai API. URL: https://fal.extella.ai. Сервер: 165.245.242.78 (Frankfurt, DO). Стек: FastAPI + nginx + Let's Encrypt.

Аутентификация: Authorization: Bearer <extella_token>. Токен валидируется через https://api.extella.ai/api/token/validate.

Биллинг: $1 = 1000 tokenCredits. Списание по x-fal-billable-units из headers ответа fal.ai. Формула: billable_units × price_per_unit × 1000 = tokens. Для неизвестных моделей цена парсится с fal.ai/models/{id}. Fallback: $0.05/unit.

Endpoints:
- GET /health — статус сервиса
- GET /models — список моделей с ценами
- GET /model-price/{model_id} — цена конкретной модели
- GET /balance — баланс пользователя
- POST /upload — загрузка файла → base64 data URI
- POST /run — синхронный запуск (изображения)
- POST /submit — async запуск → request_id (видео)
- GET /status/{model}/{request_id} — статус задачи
- GET /result/{model}/{request_id} — результат + списание токенов
- DELETE /cancel/{model}/{request_id} — отмена задачи

Upload workflow для image-to-image и image-to-video:
1. POST /upload multipart/form-data → получить url (base64 data URI)
2. Использовать url как image_url в /run или /submit
Форматы: JPEG PNG WebP GIF MP4 WebM до 10MB.

Зависимые сервисы:
- Token Management Service: https://service.extella.ai (LibreChat MongoDB)
- admin_secret: KV Store ключ token_service_admin_secret
- fal.ai API key: KV Store ключ fal_api_key

# concept_id: 177686
# fal.extella.ai — Эксперты для генерации изображений и видео

Все эксперты работают с fal.extella.ai router и принимают extella_token (токен пользователя).

## fal_generate_image
Генерация изображения из текста (text-to-image), синхронный.
fal_generate_image(prompt, model="fal-ai/flux/schnell", extella_token, image_size="square_hd", num_images=1, output_path)
Возвращает: image_urls, tokens_charged, billable_units, new_balance, saved_path

## fal_image_to_image
Трансформация изображения (image-to-image), синхронный. Автоматически загружает файл через /upload.
fal_image_to_image(prompt, input_image_path, model="fal-ai/flux/dev/image-to-image", extella_token, strength=0.75, output_path)
Алгоритм: читает файл → POST /upload → data URI → POST /run с image_url

## fal_generate_video
Генерация видео (text-to-video или image-to-video), асинхронный с polling.
fal_generate_video(prompt, model, extella_token, input_image_path, duration=5, poll_timeout=300, output_path)
Алгоритм: upload (i2v) → /submit → polling /status каждые 10с → /result
Для t2v: model="fal-ai/video/wan/v2.1/1.3b"
Для i2v: model="fal-ai/kling-video/v2.1/standard/image-to-video"

## fal_upload_media
Загрузка файла → base64 data URI. Форматы: jpg/png/webp/gif/mp4/webm до 10MB.
fal_upload_media(file_path, extella_token)
Возвращает: url, size_kb, content_type

## fal_check_job
Проверка статуса асинхронной задачи. Токены НЕ списываются.
fal_check_job(request_id, model, extella_token)
Возвращает: job_status (IN_QUEUE/IN_PROGRESS/COMPLETED/FAILED/CANCELLED)

## fal_get_job_result
Получение результата + списание токенов. Вызывать ТОЛЬКО после COMPLETED.
fal_get_job_result(request_id, model, extella_token, output_path)
Возвращает: video_url/image_urls, tokens_charged, new_balance

## fal_get_balance
Проверка баланса пользователя.
fal_get_balance(extella_token)
Возвращает: token_credits, dollars_equivalent, can_generate

## Сценарии
- Быстрое фото: fal_generate_image + flux/schnell (3 токена)
- Качественное фото: fal_generate_image + flux-pro/v1.1-ultra (60)
- Стилизация: fal_image_to_image (25)
- Видео: fal_generate_video + wan/v2.1 (15/сек)
- Видео из фото: fal_generate_video + kling-video/v2.1 (35/сек)

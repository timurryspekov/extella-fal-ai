# expert: fal_get_job_result
# description: Get result of completed async job and DEDUCT tokens. Call only after COMPLETED.
# params: request_id, model, extella_token, output_path

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])
include("from pathlib import Path", [])

def fal_get_job_result(
    request_id: str = "",
    model: str = "",
    extella_token: str = "",
    output_path: str = ""
) -> dict:
    import httpx
    from pathlib import Path

    if not request_id:
        return {"status": "error", "message": "request_id is required"}
    if not model:
        return {"status": "error", "message": "model is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    try:
        resp = httpx.get(
            f"https://fal.extella.ai/result/{model}/{request_id}",
            headers={"Authorization": f"Bearer {extella_token}"},
            timeout=30
        )
        if resp.status_code == 404:
            return {"status": "error", "message": "Result not found. Job may still be running."}
        if resp.status_code != 200:
            return {"status": "error", "message": resp.text, "http_status": resp.status_code}

        data = resp.json()
        result = data.get("result", {})

        video_url = None
        image_urls = []
        video = result.get("video", {})
        if isinstance(video, dict) and video.get("url"):
            video_url = video["url"]
        elif result.get("videos"):
            video_url = result["videos"][0].get("url")
        images = result.get("images", [])
        if images:
            image_urls = [img["url"] for img in images if isinstance(img, dict)]

        media_url = video_url or (image_urls[0] if image_urls else None)
        saved_path = None
        if output_path and media_url:
            media_data = httpx.get(media_url, timeout=60, follow_redirects=True).content
            out = Path(output_path).expanduser()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(media_data)
            saved_path = str(out)

        return {
            "status": "success", "request_id": request_id, "model": model,
            "video_url": video_url, "image_urls": image_urls,
            "tokens_charged": data.get("tokens_charged"),
            "billable_units": data.get("billable_units"),
            "price_per_unit_usd": data.get("price_per_unit_usd"),
            "new_balance": data.get("new_balance"), "saved_path": saved_path
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

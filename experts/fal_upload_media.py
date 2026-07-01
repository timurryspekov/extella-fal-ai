# expert: fal_upload_media
# description: Upload image/video file -> base64 data URI for use in image_url fields.
# params: file_path, extella_token

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])
include("from pathlib import Path", [])

def fal_upload_media(
    file_path: str = "",
    extella_token: str = ""
) -> dict:
    import httpx
    from pathlib import Path

    if not file_path:
        return {"status": "error", "message": "file_path is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    path = Path(file_path).expanduser()
    if not path.exists():
        return {"status": "error", "message": f"File not found: {file_path}"}

    suffix = path.suffix.lower()
    mime_map = {
        ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".png": "image/png", ".webp": "image/webp",
        ".gif": "image/gif", ".mp4": "video/mp4", ".webm": "video/webm"
    }
    content_type = mime_map.get(suffix)
    if not content_type:
        return {"status": "error", "message": f"Unsupported type: {suffix}"}

    file_bytes = path.read_bytes()
    if len(file_bytes) > 10 * 1024 * 1024:
        return {"status": "error", "message": "File too large (max 10MB)"}

    try:
        resp = httpx.post(
            "https://fal.extella.ai/upload",
            files={"file": (path.name, file_bytes, content_type)},
            headers={"Authorization": f"Bearer {extella_token}"},
            timeout=30
        )
        if resp.status_code != 200:
            return {"status": "error", "message": resp.text, "http_status": resp.status_code}

        data = resp.json()
        return {
            "status": "success", "url": data["url"],
            "filename": data.get("filename"), "content_type": data.get("content_type"),
            "size_kb": data.get("size_kb"),
            "note": "Use 'url' as image_url in fal_image_to_image or fal_generate_video"
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

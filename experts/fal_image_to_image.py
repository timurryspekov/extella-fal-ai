# expert: fal_image_to_image
# description: Transform existing image via fal.extella.ai image-to-image.
# params: prompt, input_image_path, model (default fal-ai/flux/dev/image-to-image), extella_token, strength, output_path

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])
include("from pathlib import Path", [])

def fal_image_to_image(
    prompt: str = "",
    input_image_path: str = "",
    model: str = "fal-ai/flux/dev/image-to-image",
    extella_token: str = "",
    strength: float = 0.75,
    output_path: str = ""
) -> dict:
    import httpx
    from pathlib import Path

    if not prompt:
        return {"status": "error", "message": "prompt is required"}
    if not input_image_path:
        return {"status": "error", "message": "input_image_path is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    FAL_ROUTER = "https://fal.extella.ai"
    headers = {"Authorization": f"Bearer {extella_token}"}

    try:
        img_path = Path(input_image_path).expanduser()
        if not img_path.exists():
            return {"status": "error", "message": f"File not found: {input_image_path}"}

        suffix = img_path.suffix.lower()
        mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
                    ".webp": "image/webp", ".gif": "image/gif"}
        content_type = mime_map.get(suffix, "image/jpeg")

        upload_resp = httpx.post(
            f"{FAL_ROUTER}/upload",
            files={"file": (img_path.name, img_path.read_bytes(), content_type)},
            headers=headers,
            timeout=30
        )
        if upload_resp.status_code != 200:
            return {"status": "error", "message": f"Upload failed: {upload_resp.text}"}

        image_url = upload_resp.json()["url"]
        upload_size_kb = upload_resp.json().get("size_kb")

        run_resp = httpx.post(
            f"{FAL_ROUTER}/run",
            json={"model": model, "input": {"prompt": prompt, "image_url": image_url, "strength": strength}},
            headers={**headers, "Content-Type": "application/json"},
            timeout=120
        )
        if run_resp.status_code != 200:
            return {"status": "error", "message": run_resp.text, "http_status": run_resp.status_code}

        data = run_resp.json()
        images = data.get("result", {}).get("images", [])
        urls = [img["url"] for img in images]

        saved_path = None
        if output_path and urls:
            img_data = httpx.get(urls[0], timeout=30, follow_redirects=True).content
            out = Path(output_path).expanduser()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(img_data)
            saved_path = str(out)

        return {
            "status": "success", "model": model, "prompt": prompt,
            "input_image": str(img_path), "upload_size_kb": upload_size_kb,
            "image_urls": urls, "tokens_charged": data.get("tokens_charged"),
            "billable_units": data.get("billable_units"),
            "new_balance": data.get("new_balance"), "saved_path": saved_path
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

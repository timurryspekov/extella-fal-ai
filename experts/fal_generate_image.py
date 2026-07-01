# expert: fal_generate_image
# description: Generate image via fal.extella.ai text-to-image synchronously.
# params: prompt, model (default fal-ai/flux/schnell), extella_token, image_size, num_images, output_path

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])
include("from pathlib import Path", [])

def fal_generate_image(
    prompt: str = "",
    model: str = "fal-ai/flux/schnell",
    extella_token: str = "",
    image_size: str = "square_hd",
    num_images: int = 1,
    output_path: str = ""
) -> dict:
    import httpx
    from pathlib import Path

    if not prompt:
        return {"status": "error", "message": "prompt is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    FAL_ROUTER = "https://fal.extella.ai"
    headers = {"Authorization": f"Bearer {extella_token}", "Content-Type": "application/json"}

    try:
        resp = httpx.post(
            f"{FAL_ROUTER}/run",
            json={
                "model": model,
                "input": {
                    "prompt": prompt,
                    "image_size": image_size,
                    "num_images": num_images
                }
            },
            headers=headers,
            timeout=120
        )
        if resp.status_code != 200:
            return {"status": "error", "message": resp.text, "http_status": resp.status_code}

        data = resp.json()
        images = data.get("result", {}).get("images", [])
        urls = [img["url"] for img in images]

        saved_path = None
        if output_path and urls:
            img_resp = httpx.get(urls[0], timeout=30, follow_redirects=True)
            out = Path(output_path).expanduser()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(img_resp.content)
            saved_path = str(out)

        return {
            "status": "success",
            "model": model,
            "prompt": prompt,
            "image_urls": urls,
            "tokens_charged": data.get("tokens_charged"),
            "billable_units": data.get("billable_units"),
            "new_balance": data.get("new_balance"),
            "saved_path": saved_path
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

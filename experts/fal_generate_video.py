# expert: fal_generate_video
# description: Generate video via fal.extella.ai (text-to-video or image-to-video), async with polling.
# params: prompt, model, extella_token, input_image_path, duration, poll_timeout, output_path

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])
include("import time", [])
include("from pathlib import Path", [])

def fal_generate_video(
    prompt: str = "",
    model: str = "fal-ai/video/wan/v2.1/1.3b",
    extella_token: str = "",
    input_image_path: str = "",
    duration: int = 5,
    poll_timeout: int = 300,
    output_path: str = ""
) -> dict:
    import httpx
    import time
    from pathlib import Path

    if not prompt:
        return {"status": "error", "message": "prompt is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    FAL_ROUTER = "https://fal.extella.ai"
    headers = {"Authorization": f"Bearer {extella_token}", "Content-Type": "application/json"}

    try:
        input_data = {"prompt": prompt, "duration": str(duration)}

        if input_image_path:
            img_path = Path(input_image_path).expanduser()
            if not img_path.exists():
                return {"status": "error", "message": f"Image file not found: {input_image_path}"}
            suffix = img_path.suffix.lower()
            mime_map = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
            content_type = mime_map.get(suffix, "image/jpeg")
            upload_resp = httpx.post(
                f"{FAL_ROUTER}/upload",
                files={"file": (img_path.name, img_path.read_bytes(), content_type)},
                headers={"Authorization": f"Bearer {extella_token}"},
                timeout=30
            )
            if upload_resp.status_code != 200:
                return {"status": "error", "message": f"Upload failed: {upload_resp.text}"}
            input_data["image_url"] = upload_resp.json()["url"]

        submit_resp = httpx.post(
            f"{FAL_ROUTER}/submit",
            json={"model": model, "input": input_data},
            headers=headers, timeout=30
        )
        if submit_resp.status_code != 200:
            return {"status": "error", "message": submit_resp.text, "http_status": submit_resp.status_code}

        request_id = submit_resp.json().get("request_id")
        if not request_id:
            return {"status": "error", "message": "No request_id returned"}

        start = time.time()
        job_status = ""
        while time.time() - start < poll_timeout:
            status_resp = httpx.get(f"{FAL_ROUTER}/status/{model}/{request_id}", headers=headers, timeout=15)
            job_status = status_resp.json().get("status", "")
            if job_status == "COMPLETED":
                break
            elif job_status in ("FAILED", "CANCELLED"):
                return {"status": "error", "message": f"Job {job_status}", "request_id": request_id}
            time.sleep(10)
        else:
            return {"status": "timeout", "message": f"Not completed in {poll_timeout}s", "request_id": request_id}

        result_resp = httpx.get(f"{FAL_ROUTER}/result/{model}/{request_id}", headers=headers, timeout=30)
        if result_resp.status_code != 200:
            return {"status": "error", "message": result_resp.text}

        result_data = result_resp.json()
        result = result_data.get("result", {})
        video = result.get("video", {}) or (result.get("videos", [{}])[0] if result.get("videos") else {})
        video_url = video.get("url", "") if isinstance(video, dict) else ""

        saved_path = None
        if output_path and video_url:
            vid_data = httpx.get(video_url, timeout=60, follow_redirects=True).content
            out = Path(output_path).expanduser()
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(vid_data)
            saved_path = str(out)

        return {
            "status": "success", "model": model, "prompt": prompt,
            "request_id": request_id, "video_url": video_url,
            "tokens_charged": result_data.get("tokens_charged"),
            "billable_units": result_data.get("billable_units"),
            "new_balance": result_data.get("new_balance"),
            "elapsed_sec": round(time.time() - start), "saved_path": saved_path
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

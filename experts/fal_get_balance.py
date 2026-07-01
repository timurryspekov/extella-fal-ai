# expert: fal_get_balance
# description: Get user token balance from fal.extella.ai.
# params: extella_token

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])

def fal_get_balance(
    extella_token: str = ""
) -> dict:
    import httpx

    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    try:
        resp = httpx.get(
            "https://fal.extella.ai/balance",
            headers={"Authorization": f"Bearer {extella_token}"},
            timeout=10
        )
        if resp.status_code == 401:
            return {"status": "error", "message": "Invalid token"}
        if resp.status_code != 200:
            return {"status": "error", "message": resp.text, "http_status": resp.status_code}

        data = resp.json()
        tokens = data.get("tokenCredits", 0)
        dollars = data.get("dollars_equivalent", round(tokens / 1000, 4))

        affordability = {
            "flux_schnell_images": int(tokens / 3),
            "flux_dev_images": int(tokens / 25),
            "gpt_image_2_images": int(tokens / 80),
            "kling_video_seconds": int(tokens / 35),
            "veo3_video_seconds": int(tokens / 500),
        }

        return {
            "status": "success",
            "token_credits": tokens,
            "dollars_equivalent": dollars,
            "auto_refill_enabled": data.get("autoRefillEnabled", False),
            "last_refill": data.get("lastRefill"),
            "can_generate": affordability
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

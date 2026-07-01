# expert: fal_check_job
# description: Check status of async fal.ai job. Tokens NOT deducted here.
# params: request_id, model, extella_token

$extens("include.py")
include("import httpx", ["extella-pip install httpx"])

def fal_check_job(
    request_id: str = "",
    model: str = "",
    extella_token: str = ""
) -> dict:
    import httpx

    if not request_id:
        return {"status": "error", "message": "request_id is required"}
    if not model:
        return {"status": "error", "message": "model is required"}
    if not extella_token:
        return {"status": "error", "message": "extella_token is required"}

    try:
        resp = httpx.get(
            f"https://fal.extella.ai/status/{model}/{request_id}",
            headers={"Authorization": f"Bearer {extella_token}"},
            timeout=15
        )
        if resp.status_code == 404:
            return {"status": "error", "message": "Job not found"}
        if resp.status_code != 200:
            return {"status": "error", "message": resp.text, "http_status": resp.status_code}

        data = resp.json()
        job_status = data.get("status", "UNKNOWN")
        hints = {
            "IN_QUEUE": "Job is queued. Check again in 10-30 seconds.",
            "IN_PROGRESS": "Job is running. Check again in 10-20 seconds.",
            "COMPLETED": "Done! Call fal_get_job_result to get result and deduct tokens.",
            "FAILED": "Job failed. No tokens charged.",
            "CANCELLED": "Job was cancelled."
        }
        return {
            "status": "success", "job_status": job_status,
            "request_id": request_id, "model": model,
            "hint": hints.get(job_status, "Unknown status"), "raw": data
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

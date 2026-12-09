"""One 16384-token request using a failed request's saved input."""
import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "runs/ucsd-deepseek-midterm-8192"
TASK = 32
ROLE = "test_engineer"
REQUEST_KEY = f"{TASK}:baseline:{ROLE}"
MODEL = "api-deepseek-4.1-flash"
ENDPOINT = "https://tritonai-api.ucsd.edu/v1"
NEW_LIMIT = 16384

OUTPUT = (
    ROOT / "runs/ucsd-deepseek-16384-once"
    / "task-032-baseline-test_engineer.json"
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(value):
    return hashlib.sha256(
        json.dumps(
            value, sort_keys=True, ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()


def update(record):
    temporary = OUTPUT.with_suffix(".json.tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(record, file, indent=2, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())
    temporary.replace(OUTPUT)


def main():
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is missing.")
    if os.environ.get("OPENAI_BASE_URL", "").rstrip("/") != ENDPOINT:
        raise SystemExit(f"Set OPENAI_BASE_URL to {ENDPOINT}.")
    if OUTPUT.exists():
        raise SystemExit(
            f"A record already exists: {OUTPUT}\n"
            "No request was made. Preserve and inspect that record."
        )

    journal = read(SOURCE / "api_journal.json")
    previous = journal[REQUEST_KEY][-1]
    old_response = previous.get("response") or {}
    old_usage = old_response.get("usage") or {}
    choices = old_response.get("choices") or []

    if (
        previous.get("status") != "returned"
        or previous.get("finish_reason") != "length"
        or old_usage.get("completion_tokens") != 8192
        or not choices
        or (choices[0]["message"].get("content") or "").strip()
    ):
        raise SystemExit(
            "The saved request does not match the expected "
            "empty 8192-token response. Nothing was sent."
        )

    folder = (
        SOURCE / f"task-{TASK:03d}" / "baseline"
        / f"task-{TASK:03d}" / "attempt-1"
    )
    input_path = folder / f"{ROLE}_input.json"
    saved = read(input_path)
    settings = saved["model_config"]

    if settings["model"] != MODEL or settings["max_token"] != 8192:
        raise SystemExit("Unexpected saved model settings.")

    messages = [
        {"role": "system", "content": text}
        for text in saved["system_messages"]
    ]
    messages.append({
        "role": "user",
        "content": json.dumps(saved["payload"]),
    })

    # Verify reconstructed messages and original parameters against the
    # request fingerprint recorded before the original API call.
    original_request = {
        "model": MODEL,
        "messages": messages,
        "temperature": settings["temperature"],
        "max_tokens": 8192,
        "stream": None,
    }

    matched = False
    for original_stream in (None, False):
        original_request["stream"] = original_stream
        if digest(original_request) == previous["request_sha256"]:
            matched = True
            break

    if not matched:
        raise SystemExit(
            "Reconstructed request does not match the original fingerprint. "
            "No API request was made."
        )

    record = {
        "schema_version": "ucsd-single-budget-probe/v1",
        "status": "started",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_study": str(SOURCE),
        "source_request_key": REQUEST_KEY,
        "source_request_sha256": previous["request_sha256"],
        "source_input_sha256": hashlib.sha256(
            input_path.read_bytes()
        ).hexdigest(),
        "original_max_tokens": 8192,
        "new_max_tokens": NEW_LIMIT,
        "requested_model": MODEL,
        "temperature": settings["temperature"],
        "messages": messages,
        "automatic_retries": 0,
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    # Exclusive creation prevents accidentally repeating this probe.
    with OUTPUT.open("x", encoding="utf-8") as file:
        json.dump(record, file, indent=2, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())

    print("Making ONE request:", REQUEST_KEY, flush=True)
    print("Output-token limit:", NEW_LIMIT, flush=True)

    started = time.perf_counter()
    try:
        with OpenAI(
            api_key=key,
            base_url=ENDPOINT,
            timeout=settings.get("timeout", 600),
            max_retries=0,
        ) as client:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=settings["temperature"],
                max_tokens=NEW_LIMIT,
                stream=False,
            )
    except BaseException as exc:
        record.update(
            status="uncertain",
            error_type=type(exc).__name__,
            http_status=getattr(exc, "status_code", None),
            request_seconds=round(time.perf_counter() - started, 6),
        )
        body = getattr(exc, "body", None)
        if body is not None:
            record["error_body"] = json.dumps(
                body, default=str
            ).replace(key, "[REDACTED]")
        update(record)
        raise SystemExit(
            f"Request stopped: {type(exc).__name__}. "
            f"Details saved to {OUTPUT}. Do not blindly repeat it."
        ) from None

    usage = response.usage.model_dump() if response.usage else None
    choice = response.choices[0] if response.choices else None
    content = choice.message.content if choice else None

    record.update(
        status="returned",
        request_seconds=round(time.perf_counter() - started, 6),
        response=response.model_dump(mode="json"),
        finish_reason=choice.finish_reason if choice else None,
        visible_content_chars=len(content or ""),
    )

    if usage:
        prompt = usage.get("prompt_tokens")
        completion = usage.get("completion_tokens")
        if prompt is not None and completion is not None:
            record["estimated_cost_usd"] = (
                prompt * 0.25 + completion * 0.75
            ) / 1_000_000

    update(record)

    if content:
        OUTPUT.with_suffix(".response.txt").write_text(
            content, encoding="utf-8"
        )

    print("\nFinish reason:", record["finish_reason"])
    print("Visible content characters:", record["visible_content_chars"])
    print("Request seconds:", record["request_seconds"])
    print("Usage:", json.dumps(usage, indent=2))
    if "estimated_cost_usd" in record:
        print(
            f"Estimated charge: ${record['estimated_cost_usd']:.8f}"
        )
    print("\nReturned text:")
    print((content or "[No content]")[:4000])
    print("\nSaved:", OUTPUT)
    print("Existing studies and reports were not changed.")


if __name__ == "__main__":
    main()
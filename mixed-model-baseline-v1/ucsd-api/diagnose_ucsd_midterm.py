"""Resume the existing study while recording sanitised API error details."""
import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from openai import APIError
from openai.resources.chat.completions import AsyncCompletions

import continue_ucsd_midterm_v2 as continuation

runner = continuation.runner


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument(
        "--output",
        type=Path,
        default=runner.ROOT / "runs/ucsd-deepseek-midterm",
    )
    known, _ = parser.parse_known_args()
    root = known.output.resolve()

    if not root.is_relative_to(runner.ROOT / "runs"):
        raise SystemExit("Output must be inside the project's runs/ folder.")

    original = AsyncCompletions.create

    async def capture_error(resource, *args, **kwargs):
        try:
            return await original(resource, *args, **kwargs)
        except APIError as exc:
            response = getattr(exc, "response", None)
            request_id = None
            if response is not None:
                request_id = (
                    response.headers.get("x-request-id")
                    or response.headers.get("request-id")
                )

            details = {
                "error_type": type(exc).__name__,
                "status_code": getattr(exc, "status_code", None),
                "request_id": request_id,
                "body": getattr(exc, "body", None),
                "requested_model": kwargs.get("model"),
                "max_tokens": kwargs.get("max_tokens"),
                "temperature": kwargs.get("temperature"),
                "messages_sha256": runner.digest(
                    kwargs.get("messages")
                ),
                "diagnostic_controller_sha256": runner.p.baseline.sha(
                    Path(__file__).resolve()
                ),
            }

            # Do not save request headers or credentials.
            text = json.dumps(details, indent=2, default=str)
            key = os.environ.get("OPENAI_API_KEY")
            if key:
                text = text.replace(key, "[REDACTED]")

            stamp = datetime.now(timezone.utc).strftime(
                "%Y%m%dT%H%M%S%fZ"
            )
            path = root / "diagnostics" / f"api-error-{stamp}.json"
            runner.save(path, json.loads(text))

            print("\nAPI ERROR DETAILS:", flush=True)
            print(text[:8000], flush=True)
            print("Saved:", path, flush=True)
            raise

    AsyncCompletions.create = capture_error

    runner.Requests = continuation.previous.Requests
    runner.make_report = continuation.make_report
    runner.execute = continuation.execute

    try:
        runner.main()
    finally:
        AsyncCompletions.create = original


if __name__ == "__main__":
    main()
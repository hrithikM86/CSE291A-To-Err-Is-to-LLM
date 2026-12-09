"""Provider-independent response journals; no SDK retries or secret persistence."""
import os
import time
from datetime import datetime, timezone

import lineage
from endsem.common import (ALIAS, GenerationFailure, InfrastructureFailure, digest, read, save)


def decode(response):
    from openai.types.chat import ChatCompletion
    return ChatCompletion.model_validate(response)


def cost(record):
    usage = (record.get("response") or {}).get("usage") or {}
    p, c = usage.get("prompt_tokens"), usage.get("completion_tokens")
    return None if p is None or c is None else (p * .25 + c * .75) / 1_000_000


def load_records(root):
    result = {}
    for path in (root / "requests").rglob("*.json"):
        value = read(path)
        result[value["key"]] = value["attempts"]
    return result


class Journal:
    def __init__(self, root, budget, retry=()):
        self.root, self.budget, self.retry = root, budget, set(retry)
        self.records = load_records(root)
        self.model = self.index = self.phase = None
        self.expected = {}
        self.seen = set()

    def persist(self, key):
        model, index, phase, role = key.split(":")
        save(self.root / "requests" / model / index / phase / (role + ".json"),
             dict(key=key, attempts=self.records[key]))

    def select(self, model, index, phase, expected):
        self.model, self.index, self.phase, self.expected = model, index, phase, expected
        self.seen = set()

    def entries(self, model=None, index=None, phase=None):
        result = []
        for key, attempts in self.records.items():
            m, i, p, role = key.split(":")
            if ((model is None or model == m) and (index is None or str(index) == i)
                    and (phase is None or phase == p)):
                result.extend(attempts)
        return result

    def spent(self):
        return sum(cost(r) or 0 for r in self.entries(model="deepseek"))

    def latest(self, role):
        return self.records[f"{self.model}:{self.index}:{self.phase}:{role}"][-1]

    def accept(self, response, key):
        choices = response.choices
        if not choices or not (choices[0].message.content or "").strip():
            raise GenerationFailure(key + ": no visible generated output")
        if choices[0].finish_reason not in ("stop", "length"):
            raise GenerationFailure(key + ": finish reason " + str(choices[0].finish_reason))
        return response

    async def invoke(self, original, resource, args, kwargs):
        role = lineage._current_role.get()
        if role not in self.expected or role in self.seen:
            raise InfrastructureFailure("Unexpected or repeated role request: " + str(role))
        self.seen.add(role)
        config = self.expected[role]
        if (kwargs.get("model") != config["model"] or kwargs.get("max_tokens") != config["max_token"]
                or kwargs.get("temperature") != config["temperature"] or kwargs.get("stream", False)):
            raise InfrastructureFailure("Actual request differs from the frozen model settings.")
        if str(resource._client.base_url).rstrip("/") != config["base_url"].rstrip("/"):
            raise InfrastructureFailure("Unexpected API endpoint.")
        key = f"{self.model}:{self.index}:{self.phase}:{role}"
        request = {k: kwargs.get(k) for k in ("model", "messages", "max_tokens", "temperature", "stream")}
        signature = digest(request)
        attempts = self.records.setdefault(key, [])
        if attempts:
            last = attempts[-1]
            if last["request_sha256"] != signature:
                raise InfrastructureFailure("Request changed during resume: " + key)
            if last["status"] == "returned":
                print("Reusing API response:", key, flush=True)
                return self.accept(decode(last["response"]), key)
            if key not in self.retry:
                raise InfrastructureFailure("Uncertain request: " + key + "; inspect it before --retry-uncertain.")
            self.retry.remove(key)
        if self.model == "deepseek" and self.spent() >= self.budget:
            raise InfrastructureFailure("Known API spending reached the configured budget stop. "
                                        "This is not a provider-enforced billing cap.")
        record = dict(status="started", request_sha256=signature, request=request,
                      created_utc=datetime.now(timezone.utc).isoformat(), retry_authorised=bool(attempts))
        attempts.append(record)
        self.persist(key)
        resource._client.max_retries = 0
        started = time.perf_counter()
        try:
            response = await original(resource, *args, **kwargs)
        except BaseException as exc:
            record.update(status="uncertain", error_type=type(exc).__name__,
                          http_status=getattr(exc, "status_code", None))
            body = str(getattr(exc, "body", ""))
            secret = os.environ.get("OPENAI_API_KEY")
            record["error_body"] = body.replace(secret, "[REDACTED]") if secret else body
            raise InfrastructureFailure("API error at " + key + ": " + type(exc).__name__) from None
        else:
            record.update(status="returned", response=response.model_dump(mode="json"))
        finally:
            record["request_seconds"] = time.perf_counter() - started
            self.persist(key)
        return self.accept(response, key)

    def __enter__(self):
        from openai.resources.chat.completions import AsyncCompletions
        self.original = AsyncCompletions.create
        original = self.original

        async def create(resource, *args, **kwargs):
            return await self.invoke(original, resource, args, kwargs)

        AsyncCompletions.create = create
        return self

    def __exit__(self, *exc):
        from openai.resources.chat.completions import AsyncCompletions
        AsyncCompletions.create = self.original

import json
import os
import time
from typing import Any, Dict, List, Optional

from openai import OpenAI
from openai import APIError, RateLimitError, APIConnectionError

from .base import BaseLLMAdapter


class VseLLMAdapter(BaseLLMAdapter):
    def __init__(
        self,
        base_url: str,
        api_key_env: str = "VSELLM_API_KEY",
        timeout: float = 60.0,
        retries: int = 2,
        backoff: float = 1.5,
        client: Optional[OpenAI] = None,
    ) -> None:
        api_key = os.getenv(api_key_env)
        if not api_key and client is None:
            raise RuntimeError(f"Missing API key in env {api_key_env}")
        self.base_url = base_url
        self.api_key_env = api_key_env
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        if client is not None:
            self.client = client
        else:
            http_client = _build_http_client(timeout)
            if http_client is not None:
                self.client = OpenAI(
                    api_key=api_key,
                    base_url=base_url,
                    timeout=timeout,
                    http_client=http_client,
                )
            else:
                self.client = OpenAI(api_key=api_key, base_url=base_url, timeout=timeout)

    def list_models(self) -> List[Dict[str, Any]]:
        models = self.client.models.list()
        data = []
        for m in getattr(models, "data", models):
            if hasattr(m, "model_dump"):
                data.append(m.model_dump())
            elif hasattr(m, "to_dict"):
                data.append(m.to_dict())
            else:
                data.append(dict(m))
        return data

    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        stream: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        attempt = 0
        while True:
            try:
                if stream:
                    return self._chat_stream(model, messages, **kwargs)
                resp = self.client.chat.completions.create(model=model, messages=messages, **kwargs)
                text = resp.choices[0].message.content if resp.choices else ""
                return {"text": text or "", "raw": resp}
            except (RateLimitError, APIError, APIConnectionError) as e:
                if attempt >= self.retries:
                    return {"text": "", "raw": None, "error": str(e)}
                time.sleep(self.backoff ** attempt)
                attempt += 1
            except Exception as e:
                status = getattr(e, "status_code", None)
                if status in (429,) or (isinstance(status, int) and status >= 500):
                    if attempt >= self.retries:
                        return {"text": "", "raw": None, "error": str(e)}
                    time.sleep(self.backoff ** attempt)
                    attempt += 1
                else:
                    return {"text": "", "raw": None, "error": str(e)}

    def _chat_stream(self, model: str, messages: List[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        attempt = 0
        while True:
            try:
                stream = self.client.chat.completions.create(model=model, messages=messages, stream=True, **kwargs)
                chunks: List[str] = []
                for part in stream:
                    delta = part.choices[0].delta
                    content = getattr(delta, "content", None)
                    if content:
                        chunks.append(content)
                return {"text": "".join(chunks), "raw": None}
            except (RateLimitError, APIError, APIConnectionError) as e:
                if attempt >= self.retries:
                    return {"text": "", "raw": None, "error": str(e)}
                time.sleep(self.backoff ** attempt)
                attempt += 1
            except Exception as e:
                status = getattr(e, "status_code", None)
                if status in (429,) or (isinstance(status, int) and status >= 500):
                    if attempt >= self.retries:
                        return {"text": "", "raw": None, "error": str(e)}
                    time.sleep(self.backoff ** attempt)
                    attempt += 1
                else:
                    return {"text": "", "raw": None, "error": str(e)}

    @staticmethod
    def dump_models_snapshot(models: List[Dict[str, Any]], path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(models, f, ensure_ascii=False, indent=2)


def _build_http_client(timeout: float) -> Optional[Any]:
    try:
        import httpx
    except Exception:
        return None
    try:
        return httpx.Client(timeout=timeout)
    except Exception:
        return None

from typing import Any, Dict, Iterable


def build_grid(config: Dict[str, Any]) -> Iterable[Dict[str, Any]]:
    models = config.get("models", [])
    prompts = config.get("prompts", [])
    for model in models:
        for prompt in prompts:
            yield {"model": model, "prompt": prompt}

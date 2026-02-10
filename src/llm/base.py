from typing import Any, Dict, List


class BaseLLMAdapter:
    def list_models(self) -> List[Dict[str, Any]]:
        raise NotImplementedError

    def chat(self, model: str, messages: List[Dict[str, str]], **kwargs: Any) -> Dict[str, Any]:
        raise NotImplementedError

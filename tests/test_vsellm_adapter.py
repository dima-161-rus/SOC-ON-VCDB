from llm.vsellm_adapter import VseLLMAdapter


class DummyModel:
    def __init__(self, name):
        self.id = name

    def model_dump(self):
        return {"id": self.id}


class DummyModels:
    def __init__(self):
        self.data = [DummyModel("m1")]


class DummyChoice:
    def __init__(self, content):
        self.message = type("msg", (), {"content": content})


class DummyResp:
    def __init__(self, content):
        self.choices = [DummyChoice(content)]


class DummyChat:
    def completions(self, *args, **kwargs):
        return self

    def create(self, **kwargs):
        return DummyResp("ok")


class DummyClient:
    def __init__(self):
        self.models = type("models", (), {"list": lambda self: DummyModels()})()
        self.chat = type("chat", (), {"completions": DummyChat()})()


def test_adapter_list_models():
    adapter = VseLLMAdapter(base_url="http://example", client=DummyClient())
    models = adapter.list_models()
    assert models[0]["id"] == "m1"


def test_adapter_chat():
    adapter = VseLLMAdapter(base_url="http://example", client=DummyClient())
    resp = adapter.chat(model="m1", messages=[{"role": "user", "content": "hi"}])
    assert resp["text"] == "ok"

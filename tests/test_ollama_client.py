def test_ollama_backend_uses_local_api_and_maps_response(monkeypatch):
    from src import groq_client

    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    monkeypatch.setenv("OLLAMA_NUM_PREDICT", "4096")
    captured = {}

    class Response:
        status_code = 200
        ok = True
        def json(self):
            return {"done": True, "message": {"content": '{"title":"गोवर्धन"}'}}

    def fake_post(url, headers, json, timeout):
        captured.update({"url": url, "payload": json, "timeout": timeout})
        return Response()

    monkeypatch.setattr(groq_client.requests, "post", fake_post)
    result = groq_client.groq_chat_completion(
        api_key="not-used", model="qwen2.5:7b",
        messages=[{"role": "user", "content": "Return JSON"}],
        temperature=0.1,
    )

    assert captured["url"] == "http://127.0.0.1:11434/api/chat"
    assert captured["payload"]["format"] == "json"
    assert captured["payload"]["options"]["num_predict"] == 4096
    assert captured["timeout"] == 900
    assert result["choices"][0]["message"]["content"] == '{"title":"गोवर्धन"}'

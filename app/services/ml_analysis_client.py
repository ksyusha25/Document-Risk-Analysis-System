import httpx

class OllamaClient:

    def __init__(self, base_url: str, model_name: str) -> None:
        self._url = base_url.rstrip("/") + "/api/chat"
        self._model_name = model_name

    def chat(self, prompt: str) -> dict:
        payload = {
            "model": self._model_name,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        }
        try:
            response = httpx.post(self._url, json=payload, timeout=None)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise ConnectionError(
                f"Ошибка HTTP от ML-модели: {exc.response.status_code}"
            ) from exc
        except httpx.RequestError as exc:
            raise ConnectionError(
                f"Сетевая ошибка при обращении к ML-модели: {exc}"
            ) from exc

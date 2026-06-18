import subprocess
import json
from datetime import datetime
from ollama import chat as ollama_chat


class OllamaManager:
    def __init__(self):
        self._models = []

    def get_models(self):
        try:
            result = subprocess.run(["ollama", "list"], capture_output=True, text=True, timeout=10)
            lines = result.stdout.strip().split("\n")
            models = []
            for line in lines[1:]:
                if line.strip():
                    parts = line.split()
                    if parts:
                        models.append(parts[0])
            self._models = models if models else []
        except:
            self._models = []
        return self._models

    def send_request(self, model, prompt):
        t0 = datetime.now()
        print(f"[{t0.strftime('%H:%M:%S.%f')}] Sending request to {model}...")
        result = ollama_chat(model=model, messages=[{"role": "user", "content": prompt}])
        t1 = datetime.now()
        elapsed = (t1 - t0).total_seconds()
        print(f"[{t1.strftime('%H:%M:%S.%f')}] Response received ({elapsed:.2f}s)")
        return result["message"]["content"].strip()

    def load_responses(self):
        try:
            with open("responses.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except:
            return []

    def save_response(self, description, response):
        responses = self.load_responses()
        new_id = max([r.get("id", 0) for r in responses], default=0) + 1
        responses.append({"id": new_id, "description": description, "response": response})
        with open("responses.json", "w", encoding="utf-8") as f:
            json.dump(responses, f, ensure_ascii=False, indent=4)
        return new_id

    def load_ideas(self):
        try:
            with open("ideas.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                max_id = 0
                for idea in data:
                    if "id" not in idea:
                        idea["id"] = max_id + 1
                    max_id = max(max_id, idea.get("id", 0))
                return data
            return []
        except:
            return []

    def save_ideas(self, ideas):
        with open("ideas.json", "w", encoding="utf-8") as f:
            json.dump(ideas, f, ensure_ascii=False, indent=4)

    def save_new_ideas(self, new_ideas):
        existing = self.load_ideas()
        max_id = 0
        for idea in existing:
            max_id = max(max_id, idea.get("id", 0))
        for idea in new_ideas:
            max_id += 1
            idea["id"] = max_id
        existing.extend(new_ideas)
        self.save_ideas(existing)

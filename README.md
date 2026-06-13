# Sentence Generator (Ollama)

Generates practice sentences in different languages using a local Ollama model.

## Requirements

- Python 3
- [Ollama](https://ollama.ai) installed and running
- A model pulled (e.g., `ollama pull llama3`)

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Usage

1. Make sure Ollama is running (`ollama serve` or the background service)
2. Run the app:
   ```bash
   python3 PhrasesGenerator.py
   ```

## Environment Variables

| Variable     | Default                 | Description              |
|--------------|-------------------------|--------------------------|
| `OLLAMA_URL` | `http://localhost:11434` | Ollama server base URL   |

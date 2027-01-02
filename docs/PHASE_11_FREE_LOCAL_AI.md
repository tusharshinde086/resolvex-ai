# Phase 11 — Free Local AI with Ollama

## Why the provider changed

OpenAI returned `429 credit_balance_exhausted`. Creating an API key does not grant free API credits. This phase removes the OpenAI dependency from the active chat and RAG code paths.

## Install Ollama on Windows

1. Download and install Ollama: https://ollama.com/download/windows
2. Open a new PowerShell window.
3. Download the chat model:

   ```powershell
   ollama pull qwen2.5:3b
   ```

4. Download the embedding model:

   ```powershell
   ollama pull nomic-embed-text
   ```

5. Check downloaded models:

   ```powershell
   ollama list
   ```

Ollama normally runs its local API at `http://127.0.0.1:11434`. The Windows application starts the service in the background.

## Configure Django

Copy `.env.example` to `.env` if you have not already created the file. Keep your existing Django secret key, MongoDB Atlas URI and database name. Add/update these values:

```dotenv
OLLAMA_HOST=http://127.0.0.1:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
CHROMA_PERSIST_DIRECTORY=./chroma_data
```

Remove `OPENAI_API_KEY`, `OPENAI_MODEL`, and `OPENAI_EMBEDDING_MODEL`; active Phase 11 services do not use them.

## Install Python dependencies

From the `backend` folder with the virtual environment activated:

```powershell
pip install -r requirements.txt
python manage.py check
python manage.py test apps.ai_assistant apps.knowledge_base apps.tickets --settings=config.test_settings
python manage.py runserver
```

Start the React app in a second terminal as usual.

## Test Ollama independently

```powershell
ollama run qwen2.5:3b
```

Enter a prompt and confirm the model responds. Type `/bye` to exit.

## Knowledge Base re-indexing

The old OpenAI embedding model and `nomic-embed-text` produce vectors with different dimensions. Phase 11 uses a separate ChromaDB collection namespace ending in `_nomic_v1` to prevent dimension conflicts. Existing documents must be re-uploaded through the Knowledge Base UI so their chunks are embedded locally.

Do not delete the old `chroma_data` directory until you have backed it up and confirmed the new knowledge-base documents are indexed.

## Cost and limitations

- Ollama local inference has no per-token API charge and does not require an API key.
- Model downloads require internet and local disk space.
- Chat speed and quality depend on available RAM/CPU/GPU.
- The service is available only while Ollama is running on the machine hosting Django.
- This local configuration is intended for development and demonstrations, not a multi-instance production deployment without a separately hosted model service.
- MongoDB Atlas remains a cloud service with its own plan limits; this phase does not change its configuration.

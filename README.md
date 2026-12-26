# OpenAI_Ollama_chatboat

Two small **Streamlit** Q&A chatbots built with **LangChain**:

| App | Backend | Needs internet / API key? | Path |
|-----|---------|---------------------------|------|
| OpenAI chatbot | OpenAI models (`gpt-4o`, `gpt-4-turbo`) | Yes – OpenAI API key | `src/openai_ollama_chatboat/openai_chatbot/app.py` |
| Ollama chatbot | Local open-source models (`mistral`, `llama3.2`) via [Ollama](https://ollama.com) | No – runs locally | `src/openai_ollama_chatboat/ollama_chatbot/app.py` |

Both apps also send traces to **LangSmith** for monitoring/debugging.

---

## Table of contents

1. [Features](#features)
2. [Project structure](#project-structure)
3. [Prerequisites](#prerequisites)
4. [Installation](#installation)
5. [Configuration (.env)](#configuration-env)
6. [Running the apps](#running-the-apps)
7. [How it works](#how-it-works)
8. [UI settings explained](#ui-settings-explained)
9. [Dependencies](#dependencies)
10. [Troubleshooting](#troubleshooting)
11. [Known issues / limitations](#known-issues--limitations)
12. [Security notes](#security-notes)

---

## Features

- Simple single-question Q&A interface (no chat history – each question is independent).
- Sidebar controls for model selection, **temperature** and **max tokens**.
- OpenAI app: API key entered at runtime in the sidebar (password field, never written to disk).
- Ollama app: fully local inference, no API key required.
- LangChain LCEL pipeline: `prompt | llm | output_parser`.
- LangSmith tracing enabled for both apps.

## Project structure

```
OpenAI_Ollama_chatboat/
├── .env                    # Local secrets (LANGCHAIN_API_KEY). Git-ignored.
├── .gitignore              # Ignores .venv and .env
├── .python-version         # Python version pin for uv/pyenv (3.13)
├── pyproject.toml          # Project metadata + dependencies (uv / PEP 621)
├── requirements.txt        # Flat dependency list (pip alternative to uv)
├── uv.lock                 # Locked dependency versions (uv)
├── README.md               # This file
└── src/
    └── openai_ollama_chatboat/
        ├── __init__.py             # Placeholder `main()` that prints a greeting
        ├── openai_chatbot/
        │   └── app.py              # Streamlit app using OpenAI
        └── ollama_chatbot/
            └── app.py              # Streamlit app using local Ollama models
```

### File-by-file

| File | Purpose |
|------|---------|
| `.env` | Holds `LANGCHAIN_API_KEY` for LangSmith. Loaded by `python-dotenv`. |
| `.gitignore` | Keeps `.venv` and `.env` out of git. |
| `.python-version` | Tells `uv`/`pyenv` to use Python 3.13. |
| `pyproject.toml` | Package name `openai-ollama-chatboat` v0.1.0, requires Python ≥ 3.13, uses `uv_build` as build backend, defines a CLI script entry and dev dependency group. |
| `requirements.txt` | Unpinned package list for `pip install -r`. |
| `uv.lock` | Exact resolved versions for reproducible `uv sync`. |
| `src/.../__init__.py` | Contains `main()` which only prints `Hello from openai-ollama-chatboat!` (template from `uv init`). |
| `src/.../openai_chatbot/app.py` | OpenAI-powered chatbot UI + logic. |
| `src/.../ollama_chatbot/app.py` | Ollama-powered chatbot UI + logic. |

## Prerequisites

- **Python 3.13+**
- **[uv](https://docs.astral.sh/uv/)** (recommended) or `pip`
- **LangSmith API key** – free at <https://smith.langchain.com> (required by both apps as written, see [Known issues](#known-issues--limitations))
- For the OpenAI app: an **OpenAI API key** – <https://platform.openai.com/api-keys>
- For the Ollama app: **Ollama installed and running** – <https://ollama.com/download>

## Installation

```bash
git clone <your-repo-url>
cd OpenAI_Ollama_chatboat
```

### Option A – uv (recommended)

```bash
uv sync --group dev      # creates .venv and installs everything, incl. streamlit/langchain
```

> A plain `uv sync` installs only `openai`; the Streamlit/LangChain packages live in the `dev` group, so include `--group dev`.

### Option B – pip

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Pull the Ollama models (Ollama app only)

```bash
ollama pull mistral
ollama pull llama3.2
ollama serve        # skip if the Ollama desktop app is already running
```

Ollama listens on `http://localhost:11434` by default.

## Configuration (.env)

Create a `.env` file in the project root:

```env
LANGCHAIN_API_KEY=your_langsmith_api_key_here
```

| Variable | Used by | Description |
|----------|---------|-------------|
| `LANGCHAIN_API_KEY` | both apps | LangSmith API key for tracing. |

Set automatically in code (no need to add them to `.env`):

| Variable | Value |
|----------|-------|
| `LANGCHAIN_TRACING_V2` | `true` |
| `LANGCHAIN_PROJECT` | `Q&A Chatbot With OPENAI` / `Q&A Chatbot With Ollama` |
| `OPENAI_API_KEY` | Set at runtime from the sidebar input (OpenAI app) |

> Run commands from the project root so `load_dotenv()` finds `.env`.

## Running the apps

From the project root (with the virtual env active, or prefix with `uv run`):

```bash
# OpenAI chatbot
streamlit run src/openai_ollama_chatboat/openai_chatbot/app.py

# Ollama chatbot
streamlit run src/openai_ollama_chatboat/ollama_chatbot/app.py
```

With uv:

```bash
uv run streamlit run src/openai_ollama_chatboat/openai_chatbot/app.py
```

Streamlit opens <http://localhost:8501>. To run both at once, give one a different port: `--server.port 8502`.

### Using the OpenAI app
1. Paste your OpenAI API key in the sidebar.
2. Pick a model, temperature and max tokens.
3. Type a question and press Enter.

### Using the Ollama app
1. Make sure Ollama is running and the model is pulled.
2. Pick a model, temperature and max tokens in the sidebar.
3. Type a question and press Enter.

## How it works

Both apps follow the same flow:

1. `load_dotenv()` reads `.env`.
2. LangSmith env vars are set (`LANGCHAIN_API_KEY`, `LANGCHAIN_TRACING_V2`, `LANGCHAIN_PROJECT`).
3. A `ChatPromptTemplate` defines a system message ("helpful assistant") and a user message `Question : {question}`.
4. `generate_response()` builds the LLM with the sidebar settings and runs the chain:
   ```
   prompt  →  LLM (ChatOpenAI / OllamaLLM)  →  StrOutputParser  →  string answer
   ```
5. Streamlit renders the answer with `st.write`.

Streamlit re-runs the whole script on every interaction, so the model is re-instantiated for each question.

### OpenAI app specifics
- Uses `langchain_openai.ChatOpenAI`.
- API key is taken from the sidebar and stored in `os.environ["OPENAI_API_KEY"]` for the process.
- If a question is entered without an API key, a warning is shown.

### Ollama app specifics
- Uses `langchain_ollama.OllamaLLM` against the local Ollama server.
- No API key needed.

## UI settings explained

| Setting | Range | Default | Meaning |
|---------|-------|---------|---------|
| Model | OpenAI: `gpt-4o`, `gpt-4-turbo` · Ollama: `mistral`, `llama3.2` | first in list | Which model answers. |
| Temperature | 0.0 – 1.0 | 0.7 | Lower = focused/deterministic, higher = more creative/random. |
| Max Tokens | 50 – 300 | 150 | Upper limit on response length. Low values can cut answers off mid-sentence. |

To add more models, edit the list passed to `st.sidebar.selectbox(...)` in the relevant `app.py`.

## Dependencies

| Package | Why |
|---------|-----|
| `streamlit` | Web UI |
| `langchain`, `langchain-core` | Prompts, chains, output parsers |
| `langchain-openai` | `ChatOpenAI` integration |
| `langchain-ollama` | `OllamaLLM` integration |
| `langchain-community` | Legacy community integrations (imported in the Ollama app but unused) |
| `openai` | OpenAI SDK |
| `dotenv` | Loads `.env` (see note below) |

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `TypeError: str expected, not NoneType` on startup | `LANGCHAIN_API_KEY` is missing from `.env`, or you ran from a different directory. |
| `ModuleNotFoundError: streamlit` / `langchain` | You ran `uv sync` without `--group dev`, or the venv isn't active. |
| `Connection refused` on the Ollama app | Ollama isn't running – start it with `ollama serve` or open the desktop app. |
| `model "mistral" not found` | Run `ollama pull mistral` (or `llama3.2`). |
| OpenAI `401 Incorrect API key` | Re-check the key pasted in the sidebar. |
| OpenAI `model not found` / no access | Your account may not have access to the chosen model. |
| Answers cut off | Increase **Max Tokens** (max 300 in the UI). |
| Port already in use | `streamlit run ... --server.port 8502` |

## Known issues / limitations

- **LangSmith key is mandatory in code**: `os.environ["LANGCHAIN_API_KEY"] = os.getenv(...)` crashes if the variable is absent. Make it optional if you don't use LangSmith.
- **No conversation memory**: each question is answered in isolation.
- **Ollama `max_tokens`**: `OllamaLLM` may ignore `max_tokens` (Ollama's native option is `num_predict`), so the slider may have no effect there.
- **Unused imports**: `openai` (OpenAI app) and `langchain_community.llms.ollama` (Ollama app) are imported but not used.
- **Packaging mismatch**: `pyproject.toml` lists only `openai` as a runtime dependency; the rest are in the `dev` group. The CLI script `openai-ollama-chatboat` just prints a greeting and does not launch an app.
- The `dotenv` PyPI package is not the same as `python-dotenv`; `from dotenv import load_dotenv` is normally provided by **`python-dotenv`**. If you hit import issues, run `pip install python-dotenv` / `uv add python-dotenv`.
- `pyproject.toml` still has the placeholder description ("Add your description here").
- Some UI text has typos (e.g. "helpfull", "sider bar") and the Ollama title contains stray names.

## Security notes

- Never commit `.env` – it's already in `.gitignore`.
- The OpenAI key is entered in a password field and held only in the running process's environment; it is not saved to disk.
- If a key was ever committed or shared, rotate it.

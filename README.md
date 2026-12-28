# Python AI Cohort

A Python version of the class code from [spring-ai-cohort](https://github.com/dhruvsinghal09/spring-ai-cohort/tree/main). Each folder is its own project with the same endpoints as the Spring Boot original.

| Class | Folder | What it does |
| --- | --- | --- |
| Class 01 - Generative AI & LLM Fundamentals | [llm-fundamentals](llm-fundamentals) | A FastAPI app that calls an LLM over plain HTTP, without an AI framework |
| Class 02 - Chat Models | [class02](class02) | The same chat API with LangChain: OpenAI and Groq chat models, prompt templates and streaming |

## Concepts implemented

### Class 01: calling an LLM directly

| Concept | What it means | Where |
| --- | --- | --- |
| Chat completions API | An LLM call is an HTTP POST with a model name and a list of messages | [service.py](llm-fundamentals/app/service.py) |
| Message roles | `system` sets how the model behaves, `user` carries the question | [service.py](llm-fundamentals/app/service.py) |
| Bearer token authentication | The API key goes in the `Authorization` header | [service.py](llm-fundamentals/app/service.py) |
| Raw LLM response | The endpoint returns the provider's full JSON: choices, finish reason and token usage | [controller.py](llm-fundamentals/app/controller.py) |
| Shared HTTP client | One `httpx.AsyncClient` is created at startup and reused, with a timeout long enough for LLM answers | [main.py](llm-fundamentals/app/main.py) |

### Class 02: using a framework

| Concept | What it means | Where |
| --- | --- | --- |
| Chat model abstraction | The service depends on LangChain's `BaseChatModel`, not on one provider | [service.py](class02/app/service.py) |
| Multiple providers | OpenAI and Groq are both configured. Groq's API is OpenAI compatible, so only the base URL, key and model change | [config.py](class02/app/config.py) |
| Model options | Temperature is set for Groq, the number of retries for OpenAI | [config.py](class02/app/config.py) |
| Message types | `SystemMessage`, `HumanMessage` and `AIMessage` replace hand-written JSON | [service.py](class02/app/service.py) |
| Prompt template | The system prompt lives in a text file, and `{user}` is filled in for each request | [system-prompt.txt](class02/app/prompts/system-prompt.txt) |
| Response metadata | `/api/v1/ai` returns the whole `AIMessage`, including token usage and model name | [controller.py](class02/app/controller.py) |
| Streaming | `/api/v1/ai/stream` sends text as it is generated, using Server-Sent Events | [controller.py](class02/app/controller.py) |

### Used in both

- **Layers:** the controller handles HTTP, the service talks to the LLM, and config holds the settings.
- **Dependency injection:** FastAPI's `Depends` passes the service to the endpoints, so tests can replace it.
- **Secrets outside the code:** keys come from environment variables or `.env`, and the app won't start if one is missing.
- **Testing without an LLM:** tests use a fake HTTP transport (Class 01) and a fake chat model (Class 02), so they need no API key.

## Spring to Python

| Spring | Python |
| --- | --- |
| Spring Boot, `@RestController` | FastAPI, `APIRouter` |
| `RestClient` | `httpx.AsyncClient` |
| Spring AI `ChatModel` / `ChatClient` | LangChain `BaseChatModel` / `ChatOpenAI` |
| `SystemPromptTemplate` | `SystemMessagePromptTemplate` |
| `Flux<String>` | Async generator |
| `application.yaml`, `@Value` | `pydantic-settings` |
| `@Bean`, `@Qualifier` | Objects created in `lifespan`, passed with `Depends` |
| Maven, `pom.xml` | uv, `pyproject.toml` |

## Requirements

- [uv](https://docs.astral.sh/uv/) (it installs Python 3.11+ and the dependencies)
- A [Groq](https://console.groq.com/keys) API key
- Class 02 also needs an [OpenAI](https://platform.openai.com/api-keys) API key

## Run Class 01

```bash
cd llm-fundamentals
cp .env.example .env    # then add your key and model
uv run fastapi dev app/main.py --port 8080
```

| Name | Value |
| --- | --- |
| `API_KEY` | Your Groq API key |
| `LLM_MODEL` | A model name from your Groq account |

```bash
curl -G localhost:8080/api/v1/chat --data-urlencode "query=Explain HashMap in Java with an example"
```

## Run Class 02

```bash
cd class02
cp .env.example .env    # then add your keys
uv run fastapi dev app/main.py --port 8080
```

| Name | Value |
| --- | --- |
| `OPENAI_API_KEY` | Your OpenAI API key |
| `GROQ_API_KEY` | Your Groq API key |
| `OPENAI_MODEL` | Optional, defaults to `gpt-5-mini` |

```bash
curl -G localhost:8080/api/v1/ai --data-urlencode "query=Explain HashMap in Java with an example"
curl -N -G localhost:8080/api/v1/ai/stream --data-urlencode "query=Explain HashMap in Java with an example"
```

Add `-d user=Dhruv` to either call to send the system prompt template with that name. Without it, only your question is sent.

Both endpoints use OpenAI. To use Groq, change `_openai_model` to `_groq_model` in `ChatService`.

Interactive API docs are at `http://localhost:8080/docs` while either app is running.

## Run from IntelliJ IDEA

The `.run` folder adds four entries to the Run menu: `Class 01` (port 8080), `Class 02` (port 8081), and the tests for each. They use uv in a terminal, so they work without the Python plugin. Create the `.env` files first, as described above.

For code completion and debugging, install the Python plugin and choose `class02/.venv/bin/python` as the interpreter. It has the packages both classes need.

## Run the tests

Inside either project folder:

```bash
uv run pytest
```

Never commit your API key. `.env` is already in `.gitignore`.

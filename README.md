<div align="center">

<h1>Multi-Agent Content Studio</h1>

<p><strong>Research → write → review — orchestrated by a supervisor that never writes a word itself.</strong></p>

<p>
A compact, production-minded reference implementation of the <em>supervisor pattern</em>.<br/>
A <strong>Supervisor</strong> routes every request, a <strong>Researcher</strong> gathers live web evidence into a typed report,<br/>
and a <strong>Copywriter</strong> turns that report into reviewed, source-backed content.
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/LangGraph-1.2.24-1C3C3C?logo=langchain&logoColor=white" alt="LangGraph 1.2.24">
  <img src="https://img.shields.io/badge/LangChain-1.5.2-1C3C3C?logo=langchain&logoColor=white" alt="LangChain 1.5.2">
  <img src="https://img.shields.io/badge/Groq-gpt--oss--120b%20%7C%2020b-F55036" alt="Groq models">
  <img src="https://img.shields.io/badge/Tavily-search%20%2B%20extract-2E7D32" alt="Tavily">
  <img src="https://img.shields.io/badge/LangSmith-tracing-1C3C3C" alt="LangSmith">
  <img src="https://img.shields.io/badge/uv-lockfile-6E56CF" alt="uv">
</p>

<p>
  <img src="https://img.shields.io/github/last-commit/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat&label=last%20commit" alt="Last commit">
  <img src="https://img.shields.io/github/languages/top/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat" alt="Top language">
  <img src="https://img.shields.io/github/repo-size/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat&label=repo%20size" alt="Repo size">
</p>

<p>
  <a href="#-overview">Overview</a> ·
  <a href="#-how-a-request-flows">Request flow</a> ·
  <a href="#-architecture">Architecture</a> ·
  <a href="#-the-agents">Agents</a> ·
  <a href="#-tools-and-guardrails">Tools</a> ·
  <a href="#-quick-start">Quick start</a> ·
  <a href="#-configuration">Configuration</a> ·
  <a href="#-testing">Testing</a> ·
  <a href="#-extending-the-system">Extending</a> ·
  <a href="#-known-limitations">Limitations</a>
</p>

</div>

---

> [!TIP]
> **TL;DR** — `uv sync` → `cp .env.example .env` (add your keys) → `uv run python -m supervisor_multi_agent.main`.
> Then ask for research, an article, or both.

---

## 📖 Overview

**Multi-Agent Content Studio** turns a one-line request such as *"research agentic AI in software engineering and write an article"* into a researched, reviewed, source-cited piece of content.

<table>
<tr>
<td>🧠 <b>Supervisor</b><br/>Routes every request and answers the user. Never writes content itself.<br/><code>StateGraph</code> + one handoff tool</td>
<td>🔬 <b>Researcher</b><br/>Searches the web, extracts pages, returns a typed report.<br/><code>create_agent</code> + guardrail middleware</td>
<td>✍️ <b>Copywriter</b><br/>Drafts from the report, then reviews and revises its own work.<br/><code>StateGraph</code> + conditional edges</td>
</tr>
</table>

### At a glance

| | 🧠 Supervisor | 🔬 Researcher | ✍️ Copywriter |
| :--- | :--- | :--- | :--- |
| **Model** | `gpt-oss-120b` | `gpt-oss-120b` | `gpt-oss-20b` |
| **Tools** | `handoff_to_subagent` | `search_web`, `extract_webpages` | — |
| **Output** | Assistant reply | `ResearchReport` | `final_content` |

### Paths at a glance

| Path | Flow |
| :--- | :--- |
| 💬 **Chat** | 👤 → 🧠 → 💬 |
| 🔬 **Research only** | 👤 → 🧠 → 🔬 → 🧠 → 💬 |
| ✍️ **Writing** | 👤 → 🧠 → 🔬 → 🧠 → ✍️ → 📄 |
| ❓ **Ambiguous** | 👤 → 🧠 → ❓ *(asks before delegating)* |

### What makes it more than a prompt chain

<table>
<tr>
<td>🔀 <b>Typed handoffs</b><br/>One tool returns a LangGraph <code>Command</code>, so state update and graph jump happen atomically.</td>
<td>🛡️ <b>Guardrails as middleware</b><br/>Retries, per-tool caps, a total tool cap and a model-call cap — declarative, not buried in prompts.</td>
</tr>
<tr>
<td>📐 <b>Structured contracts</b><br/>A Pydantic <code>ResearchReport</code> from the researcher; a strict JSON-schema <code>ReviewFeedback</code> from the reviewer.</td>
<td>🧵 <b>Conversation memory</b><br/>An <code>InMemorySaver</code> checkpointer keeps one thread alive for the whole session.</td>
</tr>
<tr>
<td>🔁 <b>Self-review loop</b><br/>Every draft is scored against the research before it ships; one revision is allowed.</td>
<td>🎛️ <b>Per-agent models</b><br/>Model IDs and temperatures are environment-driven and cached per agent.</td>
</tr>
<tr>
<td>📏 <b>Bounded context</b><br/>Subagents get a task brief, not the transcript; tool payloads are truncated.</td>
<td>🔭 <b>Observable</b><br/>LangSmith tracing variables ship in <code>.env.example</code>.</td>
</tr>
</table>

> [!NOTE]
> Badge versions reflect the resolved versions in `uv.lock`. The dynamic badges (last commit, language, size) are read live from GitHub.

---

## 🧭 How a request flows

*The supervisor classifies each turn into one of three paths — rules from `prompts/supervisor.py`.*

| The user asks for… | Supervisor behaviour | Subagents |
| :--- | :--- | :--- |
| Greetings, small talk, identity questions, simple questions | Answers directly — no tools | — |
| Research, investigation, an evidence-based answer | Hands off to the Researcher, then answers from the report | 🔬 Researcher |
| An article, blog post, report or other substantial content | Hands off to the Researcher **first**, then to the Copywriter | 🔬 Researcher → ✍️ Copywriter |
| Something vague ("write something for an important occasion") | Asks for clarification before delegating | — |

### A writing request, end to end

```mermaid
sequenceDiagram
    actor U as 👤 User (CLI)
    participant S as 🧠 Supervisor
    participant R as 🔬 Researcher
    participant C as ✍️ Copywriter
    U->>S: "research X, then write an article"
    S->>R: handoff_to_subagent(researcher)
    Note over R: search_web ×≤2 · extract_webpages ×≤2
    R-->>S: ResearchReport
    S->>C: handoff_to_subagent(copywriter)
    Note over C: generate → review → ≤1 revision → finalize
    C-->>U: final_content (run ends)
```

### Step by step

1. `supervisor` sends the system prompt plus the full message history to the tool-bound LLM.
2. `tools` runs `handoff_to_subagent`, which writes `task_description` and jumps to the target node. A **researcher** handoff also clears `research_report` and `final_content`, so stale results can never leak into a new topic.
3. `call_researcher` invokes the Researcher with the task description as its only message and stores `structured_response` in `research_report`.
4. Control returns to the supervisor, which decides whether writing is still required.
5. `call_copywriter` invokes the copywriter graph with `research_report`, `instructions=task_description` and `revision_count=0`.
6. The copywriter drafts, reviews, and revises at most once before `finalize_content` returns the draft.
7. `call_copywriter` stores `final_content` and ends the run — the CLI prints that final message.

<details>
<summary><b>Message trace of a writing turn</b></summary>

```text
HumanMessage                 ← user request
AIMessage                    ← supervisor calls handoff_to_subagent("researcher", task_description)
ToolMessage                  ← "Successfully handed off task to researcher."
AIMessage(name="researcher") ← report JSON + reminder to hand off if writing was requested
AIMessage                    ← supervisor calls handoff_to_subagent("copywriter", task_description)
ToolMessage                  ← "Successfully handed off task to copywriter."
AIMessage(name="copywriter") ← final content
```

</details>

---

## 🧱 Architecture

<p align="center">
  <img src="src/supervisor_graph.png" alt="Compiled supervisor graph rendered by LangGraph" width="900">
</p>

<p align="center"><em><code>src/supervisor_graph.png</code> — the compiled graph exactly as LangGraph renders it, including the Researcher's middleware nodes and the copywriter subgraph.</em></p>

### Top-level graph

```mermaid
flowchart TD
    CLI["👤 CLI · main.py"]:::io
    START(["START"]):::io
    S["🧠 supervisor"]:::sup
    T["🧰 tools · handoff_to_subagent"]:::tool
    R["🔬 call_researcher"]:::res
    C["✍️ call_copywriter"]:::cw
    END(["END"]):::io

    CLI --> START --> S
    S -->|no tool call| END
    S -->|tool call| T
    T -->|agent_name = researcher| R
    T -->|agent_name = copywriter| C
    R --> S
    C --> END

    classDef sup fill:#1C3C3C,color:#FFFFFF,stroke-width:2px
    classDef tool fill:#334155,color:#FFFFFF,stroke-width:2px
    classDef res fill:#1D4ED8,color:#FFFFFF,stroke-width:2px
    classDef cw fill:#7C3AED,color:#FFFFFF,stroke-width:2px
    classDef io fill:#0F766E,color:#FFFFFF,stroke-width:2px
```

`tools` is a `ToolNode` registered with `destinations=("call_researcher", "call_copywriter")`, which turns the tool's `Command(goto=…)` into real graph edges. The CLI node is shown for context; it is not part of the graph.

### Researcher loop *(simplified)*

```mermaid
flowchart LR
    M["🧠 model<br/>default gpt-oss-120b · t=0"]:::res
    T["🧰 tools<br/>search_web · extract_webpages"]:::tool
    O(["structured_response<br/>ResearchReport"]):::io
    G["🛡️ middleware<br/>retries · call limits"]:::sup

    M -->|tool calls| T
    T --> M
    M -->|ToolStrategy| O
    G -. wraps every model turn .-> M

    classDef sup fill:#1C3C3C,color:#FFFFFF,stroke-width:2px
    classDef tool fill:#334155,color:#FFFFFF,stroke-width:2px
    classDef res fill:#1D4ED8,color:#FFFFFF,stroke-width:2px
    classDef io fill:#0F766E,color:#FFFFFF,stroke-width:2px
```

The real graph contains one `ModelCallLimitMiddleware` node and three `ToolCallLimitMiddleware` nodes around the model.

### Copywriter subgraph

```mermaid
flowchart TD
    START(["START"]):::io
    G["✍️ generate_content"]:::cw
    V["🔍 review_content"]:::sup
    F["✅ finalize_content"]:::io
    END(["END"]):::io

    START --> G --> V
    V -->|approved| F
    V -->|not approved · revision budget left| G
    V -->|not approved · budget exhausted| F
    F --> END

    classDef sup fill:#1C3C3C,color:#FFFFFF,stroke-width:2px
    classDef cw fill:#7C3AED,color:#FFFFFF,stroke-width:2px
    classDef io fill:#0F766E,color:#FFFFFF,stroke-width:2px
```

### Shared state

`SupervisorState` *(extends `MessagesState`)*:

| Field | Type | Written by | Purpose |
| :--- | :--- | :--- | :--- |
| `messages` | `Annotated[list[AnyMessage], add_messages]` | every node | Conversation history |
| `task_description` | `NotRequired[str]` | `handoff_to_subagent` | Self-contained brief handed to the subagent |
| `research_report` | `NotRequired[ResearchReport \| None]` | handoff *(clears)* · `call_researcher` *(sets)* | Structured research output |
| `final_content` | `NotRequired[str \| None]` | handoff *(clears)* · `call_copywriter` *(sets)* | The copywriter's finished draft |

`ResearchReport` — the contract between research and writing:

| Field | Type | Description |
| :--- | :--- | :--- |
| `topic` | `str` | The main topic or research question |
| `summary` | `str` | Concise summary of the research |
| `findings` | `list[ResearchFindings]` | Distinct, evidence-based findings (`finding: str`) |
| `sources` | `list[str]` | Exact URLs used during the research |

<details>
<summary><b>Copywriter subgraph state</b> (internal)</summary>

| Field | Type | Source |
| :--- | :--- | :--- |
| `research_report` | `ResearchReport` | input from the parent graph |
| `instructions` | `NotRequired[str]` | input from the parent graph (`task_description`) |
| `draft_content` | `NotRequired[str]` | `generate_content` |
| `review_feedback` | `NotRequired[str]` | `review_content` |
| `approved` | `NotRequired[bool]` | `review_content` |
| `revision_count` | `NotRequired[int]` | `generate_content` *(incremented on a revision)* |
| `final_content` | `NotRequired[str]` | `finalize_content` |

</details>

---

## 🔬 The agents

### 🧠 Supervisor — `agents/supervisor.py`

- **Model** — `get_supervisor_llm()` → `ChatGroq(model=SUPERVISOR_MODEL, temperature=0)` with `handoff_to_subagent` bound.
- **Handoff tool** — `handoff_to_subagent(agent_name: Literal["researcher", "copywriter"], task_description: str)`. Its docstring *is* the routing contract the model reads; it returns `Command(goto=f"call_{agent_name}", update={...})`.
- **Research node** — invokes the Researcher, reads `structured_response`, and raises `ValueError("Researcher did not return a valid ResearchReport.")` if it is missing.
- **Copywriter node** — raises `ValueError("Cannot call copywriter without a research report.")` when `research_report` is `None`; otherwise runs the copywriter graph and stores `final_content`.
- **Memory** — compiled with `InMemorySaver(serde=JsonPlusSerializer(allowed_msgpack_modules=[ResearchReport, ResearchFindings]))`, so Pydantic models round-trip safely through checkpoints. Callers set `recursion_limit: 50`.
- **Policy** — never write content itself · never skip the Researcher for a writing request · research completion is *not* task completion · reply in the user's language.

### 🔬 Researcher — `agents/researcher.py`

Created with:

```python
create_agent(
    name="Researcher",
    system_prompt=RESEARCHER_SYSTEM_PROMPT,
    model=get_researcher_llm(),
    tools=research_tools,
    response_format=ToolStrategy(schema=ResearchReport, handle_errors=False),
    middleware=[...],  # retries and call limits
)
```

The prompt requires at most **two** `search_web` calls per task, a preference for primary and official sources, no invented facts or URLs, URLs only in `sources`, and no article writing.

### ✍️ Copywriter — `agents/copywriter.py`

| Node | What it does |
| :--- | :--- |
| `generate_content` | Drafts from `research_report.model_dump_json()` + instructions. On a revision it also receives the previous draft and the review feedback, and increments `revision_count`. |
| `review_content` | Calls `get_copywriter_llm().with_structured_output(schema=ReviewFeedback, method="json_schema", strict=True)` and scores the draft on factual accuracy, research alignment, source integrity, completeness, and structure/readability. |
| `finalize_content` | Publishes the latest draft as `final_content`. |
| `route_after_review` | Approved → finalize · rejected and `revision_count < MAX_REVISIONS` → regenerate · otherwise finalize. |

`MAX_REVISIONS = 1`, so a run produces **at most two drafts and two reviews**. The writing prompt treats the report as the *only* source of factual information, requires a dedicated sources section built from the report's URLs, and forbids fabricated statistics, examples or placeholders.

<details>
<summary><b>Prompt contracts at a glance</b></summary>

| Prompt | File | Key rules |
| :--- | :--- | :--- |
| `SUPERVISOR_SYSTEM_PROMPT` | `prompts/supervisor.py` | Answer directly for chat · delegate research · writing = Researcher then Copywriter, never skip · never write the content yourself · research completion ≠ task completion · reply in the user's language |
| `RESEARCHER_SYSTEM_PROMPT` | `prompts/researcher.py` | ≤ 2 `search_web` calls · prefer official, primary and academic sources · never invent facts, statistics or URLs · keep URLs in `sources` only · do not write the article |
| `COPYWRITER_SYSTEM_PROMPT` | `prompts/copywriter.py` | The report is the only source of facts · every claim must be backed by findings · sources section from the report's URLs · return only the content · address reviewer feedback on revision |
| `CONTENT_REVIEW_PROMPT` | `prompts/copywriter.py` | Score factual accuracy, research alignment, source integrity, completeness, structure · approve unless there are meaningful issues · do not rewrite the content |

</details>

---

## 🧰 Tools and guardrails

<p align="center">
  <img src="https://img.shields.io/badge/search_web-%E2%89%A4%202%20per%20run-1D4ED8" alt="search_web at most 2 per run">
  <img src="https://img.shields.io/badge/extract_webpages-%E2%89%A4%202%20per%20run-1D4ED8" alt="extract_webpages at most 2 per run">
  <img src="https://img.shields.io/badge/tool%20calls-%E2%89%A4%205-334155" alt="tool calls at most 5">
  <img src="https://img.shields.io/badge/model%20calls-%E2%89%A4%2012-334155" alt="model calls at most 12">
  <img src="https://img.shields.io/badge/revisions-%E2%89%A4%201-7C3AED" alt="revisions at most 1">
  <img src="https://img.shields.io/badge/recursion%20limit-50-0F766E" alt="recursion limit 50">
</p>

### Research tools — `tools/research_tools.py`

| Tool | Input constraints | Backend | Returns |
| :--- | :--- | :--- | :--- |
| `search_web` | `query`: 3–500 chars | `TavilySearch(max_results=3, topic="general", search_depth="basic")` | `query`, `total_results`, and per result `title`, `url`, `content` *(first 1000 chars)*, `score` |
| `extract_webpages` | `urls`: 1–3 URLs | `TavilyExtract(extract_depth="basic", format="markdown")` | `total_extracted`, per URL `content` *(first 2000 chars)* + `content_truncated`, and `failed_results` |

`TAVILY_API_KEY` is exported into `os.environ` when the module is imported.

### Researcher middleware

| Middleware | Configuration | Effect |
| :--- | :--- | :--- |
| `ModelRetryMiddleware` | `max_retries=3` | Retries failed model calls |
| `ToolRetryMiddleware` | `max_retries=3`, custom `on_failure` | Retries failed tool calls; on final failure returns a message telling the model to try a different query or continue with the available sources |
| `ToolCallLimitMiddleware` | `tool_name="search_web"`, `run_limit=2`, `exit_behavior="continue"` | Caps searches per run; further searches are blocked while the run continues |
| `ToolCallLimitMiddleware` | `tool_name="extract_webpages"`, `run_limit=2`, `exit_behavior="continue"` | Caps extractions per run in the same way |
| `ToolCallLimitMiddleware` | `run_limit=5`, `exit_behavior="end"` | Hard stop after 5 tool calls of any kind |
| `ModelCallLimitMiddleware` | `run_limit=12`, `exit_behavior="end"` | Hard stop after 12 model calls |

> [!NOTE]
> Limits are **per run** — one `invoke()` of the Researcher. The `recursion_limit: 50` is set by the callers (`main.py` and the tests), not by the graph itself.

---

## 📁 Project structure

```text
multi-agent-content-studio/
├── .env.example                         # Keys, model IDs and LangSmith settings
├── .gitignore
├── .python-version                      # Pins CPython 3.12 for uv
├── pyproject.toml                       # Metadata, dependencies, console script, uv_build backend
├── uv.lock                              # Fully resolved dependency graph
├── README.md
├── src/
│   ├── supervisor_graph.png             # Rendered diagram of the compiled supervisor
│   └── supervisor_multi_agent/
│       ├── __init__.py                  # Package entry point (placeholder main)
│       ├── main.py                      # Interactive terminal CLI
│       ├── agents/
│       │   ├── supervisor.py            # Graph, handoff tool, subagent nodes, state, checkpointer
│       │   ├── researcher.py            # Researcher agent, ResearchReport schema, middleware
│       │   └── copywriter.py            # Copywriter graph, ReviewFeedback schema, revision routing
│       ├── config/
│       │   ├── settings.py              # pydantic-settings Settings + cached get_settings()
│       │   └── llm.py                   # Cached ChatGroq factories, one per agent
│       ├── prompts/
│       │   ├── supervisor.py            # SUPERVISOR_SYSTEM_PROMPT
│       │   ├── researcher.py            # RESEARCHER_SYSTEM_PROMPT
│       │   └── copywriter.py            # COPYWRITER_SYSTEM_PROMPT, CONTENT_REVIEW_PROMPT
│       └── tools/
│           └── research_tools.py        # search_web, extract_webpages, input schemas
└── tests/
    ├── test_supervisor.py               # End-to-end writing request (script)
    ├── supervisor_conversation_test.py  # Six multi-turn scenarios on one thread (script)
    ├── research_agent_test.py           # Report structure + tool-limit assertions
    └── copywriter_test.py               # Review/revision loop with a mocked reviewer
```

---

## 🚀 Quick start

### Prerequisites

- **Python 3.12+** — `.python-version` pins 3.12 and `requires-python = ">=3.12"`
- **[uv](https://docs.astral.sh/uv/)**
- A **Groq** API key and a **Tavily** API key *(LangSmith is optional)*

### 1 · Install

```bash
git clone https://github.com/Zeyad-Ahmed-Mostaga/multi-agent-content-studio.git
cd multi-agent-content-studio

uv sync              # creates .venv from uv.lock
# or: uv sync --frozen   # fail instead of re-resolving the lockfile
```

### 2 · Configure

```bash
cp .env.example .env
```

Then fill in `GROQ_API_KEY` and `TAVILY_API_KEY`.

> [!IMPORTANT]
> **Keys are validated at import time.** `Settings` is instantiated as soon as the agents are imported, so a missing key fails immediately with a Pydantic `ValidationError` rather than at the first LLM call.

### 3 · Run

```bash
uv run python -m supervisor_multi_agent.main
```

| Command | What it does |
| :--- | :--- |
| `uv run python -m supervisor_multi_agent.main` | Starts the chat CLI *(recommended)* |
| `uv run python src/supervisor_multi_agent/main.py` | Same CLI, executed as a file |
| `uv run supervisor-multi-agent` | ⚠️ Prints `Hello from supervisor-multi-agent!` |

> [!WARNING]
> The console script `supervisor-multi-agent` points at the placeholder `main()` in `__init__.py`, not at the CLI. Use `python -m supervisor_multi_agent.main` until the entry point is fixed.

### The CLI

```text
============================================================
SUPERVISOR MULTI-AGENT SYSTEM
============================================================
Type 'exit' or 'quit' to end the conversation.

You: Research the impact of Agentic AI on modern software engineering, then write a well-structured article based on your research.
Assistant:
<final content produced by the Copywriter>

You: exit

Goodbye!
```

*(The banner, prompt and exit text are exact; the assistant's wording comes from the models.)*

| Behaviour | Detail |
| :--- | :--- |
| 🧵 **Session memory** | One thread (`thread_id="thread_test_001"`) is reused for the whole session, so follow-ups can build on earlier research |
| 🚪 **Exit** | `exit` or `quit` ends the session; empty input is ignored |
| 🛟 **Error handling** | Exceptions are caught per turn and printed as `Error: <Type>: <message>`, so a failed turn does not kill the session |
| ⏳ **No streaming** | Each turn is a single blocking `invoke()`; only the last message is printed |

---

## 🔧 Configuration

*Everything is environment-driven via `pydantic-settings` (`config/settings.py`). Extra variables are ignored, and both API keys are `SecretStr`.*

| Variable | Required | Default | Used by |
| :--- | :---: | :--- | :--- |
| `GROQ_API_KEY` | ✅ | — | All three LLM factories |
| `TAVILY_API_KEY` | ✅ | — | `search_web` / `extract_webpages` |
| `SUPERVISOR_MODEL` | — | `openai/gpt-oss-120b` | Supervisor |
| `RESEARCHER_MODEL` | — | `openai/gpt-oss-120b` | Researcher |
| `COPYWRITER_MODEL` | — | `openai/gpt-oss-20b` | Copywriter **and** reviewer |
| `LANGSMITH_TRACING` | — | — | Enables LangSmith tracing (`true`) |
| `LANGSMITH_API_KEY` | — | — | LangSmith authentication |
| `LANGSMITH_PROJECT` | — | — | LangSmith project name |

### Models and temperatures

| Role | Factory | Default model | Temperature |
| :--- | :--- | :--- | :---: |
| Supervisor | `get_supervisor_llm()` | `openai/gpt-oss-120b` | `0.0` |
| Researcher | `get_researcher_llm()` | `openai/gpt-oss-120b` | `0.0` |
| Copywriter *(drafting)* | `get_copywriter_llm()` | `openai/gpt-oss-20b` | `0.3` |
| Copywriter *(reviewer)* | `get_copywriter_llm()` + `with_structured_output` | `openai/gpt-oss-20b` | `0.3` |

All factories are `lru_cache`d, so each agent gets exactly one client per process. Models must support tool calling; the reviewer additionally needs strict JSON-schema structured output.

---

## 🧪 Testing

*The `tests/` directory contains four runnable scripts. **None of them are offline** — they call the live Groq and Tavily APIs.*

| Script | What it checks | How to run |
| :--- | :--- | :--- |
| `tests/research_agent_test.py` | Invokes the Researcher on an agentic-AI topic, asserts the `ResearchReport` shape and that `search_web` ≤ 2 and `extract_webpages` ≤ 2 calls were made | `uv run python tests/research_agent_test.py` |
| `tests/copywriter_test.py` | Drives the revision loop with a mocked reviewer: first review rejects, second approves; asserts 2 review calls, `revision_count == 1`, `approved is True`, non-empty `final_content` | `uv run python tests/copywriter_test.py` |
| `tests/test_supervisor.py` | One end-to-end writing request through the full graph; prints the report topic, findings count, final content and last message | `uv run python tests/test_supervisor.py` |
| `tests/supervisor_conversation_test.py` | Six scenarios on a single thread, 30 s apart: research-only, general conversation, writing from previous research, writing that needs new research, clarification handling, topic switching. Prints `PASSED`/`FAILED` per check | `uv run python tests/supervisor_conversation_test.py` |

> [!NOTE]
> `pytest` is **not** a declared dependency. `uv run --with pytest pytest` collects exactly two tests — `tests/copywriter_test.py::test_copywriter_revision` and `tests/research_agent_test.py::test_researcher`. The other two files are `__main__` scripts with nothing to collect.

> [!WARNING]
> The copywriter test patches `get_copywriter_llm`, which only affects the **reviewer**. Draft generation uses the module-level `generate_llm` bound at import time, so it still calls Groq.

The conversation suite validates routing behaviour — who was called, in what order, and whether state was replaced — rather than model wording.

---

## 🧩 Extending the system

| Goal | Where to change |
| :--- | :--- |
| 🎛️ Swap models | `SUPERVISOR_MODEL` / `RESEARCHER_MODEL` / `COPYWRITER_MODEL` in `.env` |
| 🌡️ Change creativity | `temperature` in `config/llm.py` |
| 🛡️ Tune research limits / retries | The `middleware=[...]` list in `build_researcher_agent()` |
| 📏 Change tool bounds | `SearchInput` / `ExtractInput` and the truncation slices in `tools/research_tools.py` |
| 🧰 Add a research tool | Append it to `research_tools`; add a matching `ToolCallLimitMiddleware` if it needs a cap |
| 🔁 Allow more revisions | `MAX_REVISIONS` in `agents/copywriter.py` |
| 🤖 Add a subagent | Extend the `Literal` in `handoff_to_subagent`, add a `call_<agent>` node, list it in `ToolNode(destinations=...)`, add its edge, and describe it in `SUPERVISOR_SYSTEM_PROMPT` |
| 💾 Persist memory across sessions | Replace `InMemorySaver` with a durable checkpointer and keep every custom state type in `allowed_msgpack_modules` |
| 🖼️ Re-render the diagram | `from langchain_core.runnables.graph_mermaid import MermaidDrawMethod`, then `build_supervisor_agent().get_graph().draw_mermaid_png(output_file_path="src/supervisor_graph.png", draw_method=MermaidDrawMethod.PYPPETEER)` |

> [!TIP]
> `pyppeteer` is already a dependency, so the diagram can be regenerated locally. The first render downloads a Chromium build.

---

## 🎯 Design decisions

| Decision | Why it matters |
| :--- | :--- |
| **One handoff tool, not one per agent** | A single `handoff_to_subagent` with a `Literal` target keeps the tool surface small and puts the routing rules in one docstring the model reads |
| **`Command(goto=…, update=…)` for handoffs** | Routing and state mutation are one atomic operation, and `ToolNode(destinations=…)` makes the jump visible in the graph |
| **Fresh research wipes old results** | Handing off to the Researcher clears `research_report` and `final_content`, so a topic switch cannot leave a stale report behind for the copywriter |
| **Subagents get a brief, not a transcript** | `task_description` is self-contained, which keeps subagent context small and predictable |
| **Research returns to the supervisor; writing ends the run** | The supervisor must decide whether writing is required after research, while the finished content is the natural terminal output |
| **Typed outputs everywhere** | `ToolStrategy` for the report and strict JSON schema for the review remove brittle text parsing and make the research → writing contract explicit |
| **`handle_errors=False` on `ToolStrategy`** | A malformed structured response fails loudly in `call_researcher` instead of silently degrading |
| **Guardrails as middleware** | Limits and retries stay declarative and testable, and they show up as nodes in the rendered graph |
| **Deterministic where it matters** | Temperature `0.0` for orchestration and research, `0.3` only for prose |
| **Allowlisted serializer** | `JsonPlusSerializer(allowed_msgpack_modules=[ResearchReport, ResearchFindings])` lets Pydantic objects be checkpointed without opening the door to arbitrary deserialization |

---

## 📌 Known limitations

*Verified gaps in the current repository — useful if you plan to build on it.*

| Gap | What the code does today |
| :--- | :--- |
| 📄 **No `LICENSE` file** | No license is declared, so the project is not explicitly open source |
| 📝 **Placeholder project metadata** | `pyproject.toml` still has `description = "Add your description here"` |
| 🔌 **Broken console script** | `supervisor-multi-agent` resolves to `supervisor_multi_agent:main`, the hello-world stub in `__init__.py`; the real CLI is `supervisor_multi_agent.main:main` |
| 🧠 **In-process memory only** | `InMemorySaver` loses history on restart, and `main.py` hard-codes `thread_id="thread_test_001"`, so every session starts from the same empty thread |
| ✅ **Approval is advisory** | `finalize_content` returns the latest draft even when the reviewer never approved it (the approval check is commented out), and `MAX_REVISIONS = 1` caps the loop at a single revision |
| 🔚 **The supervisor never sees the final content** | `call_copywriter` goes straight to `END`; the edge back to `supervisor` is commented out |
| 🧭 **The research → copywriter order is prompt-enforced** | The only hard guard is "the copywriter requires a research report" |
| ⏳ **No streaming or progress feedback** | Each turn is one blocking `invoke()`; intermediate tool activity is only visible through LangSmith |
| 🧹 **No CI, lint, type-check or formatting config** | No dev/test dependencies are declared either |
| 🧪 **No offline tests** | Every test hits live APIs; the copywriter test still performs real draft generation |
| 🧽 **Minor code hygiene** | Unused imports (`AnyMessage` in `agents/supervisor.py`, `pprint` in `agents/researcher.py`, `AIMessage` in `agents/copywriter.py`) and a commented-out debug variant of `call_researcher` remain in the source |
| 📦 **`pyppeteer` is a runtime dependency** | It is used only to render the graph image and would fit better as an optional/dev dependency |

---

## 📦 Tech stack

| Layer | Package | Version in `uv.lock` |
| :--- | :--- | :--- |
| Orchestration | `langgraph` | 1.2.24 |
| Agent framework | `langchain` | 1.5.2 |
| LLM provider | `langchain-groq` | 1.2.1 |
| Web research | `langchain-tavily` | 0.2.18 |
| Tracing | `langsmith` | 0.16.3 |
| Settings | `pydantic-settings` | 2.16.3 |
| Env loading | `python-dotenv` | 1.2.4 |
| Graph rendering | `pyppeteer` | 0.0.25 |
| Build backend | `uv_build` | `>=0.13.10,<0.14.0` |

<sub>Key transitive versions: `langchain-core` 1.8.5 · `langgraph-checkpoint` 4.3.2 · `langgraph-prebuilt` 1.1.3 · `pydantic` 2.14.4.</sub>

---

<div align="center">

**Built by [Zeyad Ahmed](https://github.com/Zeyad-Ahmed-Mostaga)**

Powered by [LangChain](https://www.langchain.com/) · [LangGraph](https://www.langchain.com/langgraph) · [Groq](https://groq.com/) · [Tavily](https://tavily.com/) · [LangSmith](https://www.langchain.com/langsmith) · [Pydantic](https://docs.pydantic.dev/) · [uv](https://docs.astral.sh/uv/)

<sub><a href="#-overview">↑ Back to top</a></sub>

</div>

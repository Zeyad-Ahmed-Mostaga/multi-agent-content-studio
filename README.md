<div align="center">

<p>
<img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="40" alt="">
<img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="20" alt="">
<img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="40" alt="">
<img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="20" alt="">
<img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="40" alt="">
</p>

<h1>Multi-Agent Content Studio</h1>

<p><strong>Research → write → review — orchestrated by a supervisor that never writes a word itself.</strong></p>

<p>
A compact, production-minded reference implementation of the <em>supervisor pattern</em>.<br/>
A <strong>Supervisor</strong> routes every request, a <strong>Researcher</strong> gathers live web evidence into a typed report,<br/>
and a <strong>Copywriter</strong> turns that report into reviewed, source-backed content.
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3B82F6?style=flat-square&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/LangGraph-1.2.24-8B5CF6?style=flat-square&logo=langchain&logoColor=white" alt="LangGraph 1.2.24">
  <img src="https://img.shields.io/badge/LangChain-1.5.2-EC4899?style=flat-square&logo=langchain&logoColor=white" alt="LangChain 1.5.2">
  <img src="https://img.shields.io/badge/Groq-gpt--oss--120b%20%7C%2020b-D97706?style=flat-square" alt="Groq models">
  <img src="https://img.shields.io/badge/Tavily-search%20%2B%20extract-0891B2?style=flat-square" alt="Tavily">
  <img src="https://img.shields.io/badge/LangSmith-tracing-059669?style=flat-square" alt="LangSmith">
  <img src="https://img.shields.io/badge/uv-lockfile-64748B?style=flat-square" alt="uv">
</p>

<p>
  <img src="https://img.shields.io/badge/version-0.1.0-64748B?style=flat-square" alt="Version 0.1.0">
  <img src="https://img.shields.io/github/last-commit/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat-square&label=last%20commit&color=64748B" alt="Last commit">
  <img src="https://img.shields.io/github/languages/top/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat-square&color=64748B" alt="Top language">
  <img src="https://img.shields.io/github/repo-size/Zeyad-Ahmed-Mostaga/multi-agent-content-studio?style=flat-square&label=repo%20size&color=64748B" alt="Repo size">
</p>

<p>
  <a href="#overview">Overview</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#project-structure">Structure</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#testing">Testing</a> ·
  <a href="#extending-the-system">Extending</a> ·
  <a href="#design-decisions">Design</a> ·
  <a href="#known-limitations">Limitations</a> ·
  <a href="#tech-stack">Stack</a> ·
  <a href="#contact">Contact</a>
</p>

</div>

---

> [!TIP]
> **TL;DR** — `uv sync` → `cp .env.example .env` (add your keys) → `uv run python -m supervisor_multi_agent.main`.
> Then ask for research, an article, or both.

---

## <img src="https://api.iconify.design/mdi/book-open-variant.svg?color=%238B5CF6" width="24" alt=""> Overview

**Multi-Agent Content Studio** turns a one-line request such as *"research agentic AI in software engineering and write an article"* into a researched, reviewed, source-cited piece of content.

<table>
<tr>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="40" alt=""><br/>
  <b>Supervisor</b><br/>
  Routes every request and answers the user. Never writes content itself.<br/>
  <code>StateGraph</code> + one handoff tool
</td>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="40" alt=""><br/>
  <b>Researcher</b><br/>
  Searches the web, extracts pages, returns a typed report.<br/>
  <code>create_agent</code> + guardrail middleware
</td>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="40" alt=""><br/>
  <b>Copywriter</b><br/>
  Drafts from the report, then reviews and revises its own work.<br/>
  <code>StateGraph</code> + conditional edges
</td>
</tr>
</table>

### What makes it more than a prompt chain

<table>
<tr>
<td><img src="https://api.iconify.design/mdi/swap-horizontal.svg?color=%238B5CF6" width="24" alt=""> <b>Typed handoffs</b><br/>One tool returns a LangGraph <code>Command</code>, so state update and graph jump happen atomically.</td>
<td><img src="https://api.iconify.design/mdi/shield-check-outline.svg?color=%230891B2" width="24" alt=""> <b>Guardrails as middleware</b><br/>Retries, per-tool caps, a total tool cap and a model-call cap — declarative, not buried in prompts.</td>
</tr>
<tr>
<td><img src="https://api.iconify.design/mdi/code-braces.svg?color=%233B82F6" width="24" alt=""> <b>Structured contracts</b><br/>A Pydantic <code>ResearchReport</code> from the researcher; a strict JSON-schema <code>ReviewFeedback</code> from the reviewer.</td>
<td><img src="https://api.iconify.design/mdi/memory.svg?color=%23059669" width="24" alt=""> <b>Conversation memory</b><br/>An <code>InMemorySaver</code> checkpointer keeps one thread alive for the whole session.</td>
</tr>
<tr>
<td><img src="https://api.iconify.design/mdi/refresh-auto.svg?color=%23EC4899" width="24" alt=""> <b>Self-review loop</b><br/>Every draft is scored against the research before it ships; one revision is allowed.</td>
<td><img src="https://api.iconify.design/mdi/tune-variant.svg?color=%23D97706" width="24" alt=""> <b>Per-agent models</b><br/>Model IDs and temperatures are environment-driven and cached per agent.</td>
</tr>
<tr>
<td><img src="https://api.iconify.design/mdi/contain.svg?color=%2364748B" width="24" alt=""> <b>Bounded context</b><br/>Subagents get a task brief, not the transcript; tool payloads are truncated.</td>
<td><img src="https://api.iconify.design/mdi/eye-outline.svg?color=%238B5CF6" width="24" alt=""> <b>Observable</b><br/>LangSmith tracing variables ship in <code>.env.example</code>.</td>
</tr>
</table>

### What you can ask

*Prompts below are taken verbatim from the test suite, so they exercise the intended routing path.*

| Goal | Example prompt |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="18" alt=""> Research only | "Research the impact of Agentic AI on modern software engineering. Give me a concise summary of the key findings. Do not write an article." |
| <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="18" alt=""> Research, then write | "Research the impact of Agentic AI on modern software engineering, then write a well-structured article based on your research." |
| <img src="https://api.iconify.design/mdi/refresh-auto.svg?color=%23EC4899" width="18" alt=""> Write from earlier research | "Using the research you already completed about Agentic AI in modern software engineering, write a well-structured article. Do not perform new research unless necessary." |
| <img src="https://api.iconify.design/mdi/comment-outline.svg?color=%2364748B" width="18" alt=""> Just chat | "Can you explain the difference between an AI agent and a traditional chatbot?" |
| <img src="https://api.iconify.design/mdi/swap-horizontal.svg?color=%238B5CF6" width="18" alt=""> Switch topic | "Now research the impact of AI agents on cybersecurity. Focus on practical applications, security risks, and current challenges. Give me the research findings only." |
| <img src="https://api.iconify.design/mdi/help-circle-outline.svg?color=%23D97706" width="18" alt=""> Vague request | "I need you to write something for an important occasion. Can you help me?" |

<details>
<summary><b>Glossary</b> — the vocabulary used below</summary>

| Term | Meaning |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="18" alt=""> **Supervisor** | The top-level graph. It routes every turn and answers the user, and never writes content itself |
| <img src="https://api.iconify.design/mdi/robot-outline.svg?color=%23EC4899" width="18" alt=""> **Subagent** | A specialist the supervisor delegates to: the Researcher or the Copywriter |
| <img src="https://api.iconify.design/mdi/swap-horizontal.svg?color=%238B5CF6" width="18" alt=""> **Handoff** | The supervisor's `handoff_to_subagent` call, which writes `task_description` and jumps to the target node |
| <img src="https://api.iconify.design/mdi/code-braces.svg?color=%233B82F6" width="18" alt=""> **State** | The typed dictionary every node reads and writes (`SupervisorState`) |
| <img src="https://api.iconify.design/mdi/memory.svg?color=%23059669" width="18" alt=""> **Checkpointer** | `InMemorySaver`, which keeps the conversation between turns |
| <img src="https://api.iconify.design/mdi/database-outline.svg?color=%2364748B" width="18" alt=""> **Thread** | The conversation identity (`thread_id`) the checkpointer stores state under |
| <img src="https://api.iconify.design/mdi/shield-check-outline.svg?color=%230891B2" width="18" alt=""> **Middleware** | Declarative wrappers around the Researcher's model and tool calls: retries and call limits |
| <img src="https://api.iconify.design/mdi/file-code-outline.svg?color=%2364748B" width="18" alt=""> **Structured output** | A typed model response — `ResearchReport` or `ReviewFeedback` — instead of free text |
| <img src="https://api.iconify.design/mdi/timer-off-outline.svg?color=%23D97706" width="18" alt=""> **Recursion limit** | The maximum number of graph steps in one turn (`50`) |

</details>

---

## <img src="https://api.iconify.design/mdi/rocket-launch-outline.svg?color=%23059669" width="24" alt=""> Quick start

### Prerequisites

- <img src="https://api.iconify.design/mdi/file-code-outline.svg?color=%2364748B" width="18" alt=""> **Python 3.12+** — `.python-version` pins 3.12 and `requires-python = ">=3.12"`
- <img src="https://api.iconify.design/mdi/package-variant.svg?color=%2364748B" width="18" alt=""> **[uv](https://docs.astral.sh/uv/)**
- <img src="https://api.iconify.design/mdi/key-outline.svg?color=%23D97706" width="18" alt=""> A **Groq** API key and a **Tavily** API key *(LangSmith is optional)*

### <img src="https://api.iconify.design/mdi/download-outline.svg?color=%23059669" width="20" alt=""> 1 · Install

```bash
git clone https://github.com/Zeyad-Ahmed-Mostaga/multi-agent-content-studio.git
cd multi-agent-content-studio

uv sync              # creates .venv from uv.lock
# or: uv sync --frozen   # fail instead of re-resolving the lockfile
```

### <img src="https://api.iconify.design/mdi/content-copy.svg?color=%23059669" width="20" alt=""> 2 · Configure

```bash
cp .env.example .env
```

Then fill in `GROQ_API_KEY` and `TAVILY_API_KEY`.

> [!IMPORTANT]
> **Keys are validated at import time.** `Settings` is instantiated as soon as the agents are imported, so a missing key fails immediately with a Pydantic `ValidationError` rather than at the first LLM call.

### <img src="https://api.iconify.design/mdi/play-circle-outline.svg?color=%23059669" width="20" alt=""> 3 · Run

```bash
uv run python -m supervisor_multi_agent.main
```

| Command | What it does |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/console.svg?color=%23059669" width="18" alt=""> `uv run python -m supervisor_multi_agent.main` | Starts the chat CLI *(recommended)* |
| <img src="https://api.iconify.design/mdi/file-code-outline.svg?color=%2364748B" width="18" alt=""> `uv run python src/supervisor_multi_agent/main.py` | Same CLI, executed as a file |
| <img src="https://api.iconify.design/mdi/power-plug-off-outline.svg?color=%23EF4444" width="18" alt=""> `uv run supervisor-multi-agent` | Prints `Hello from supervisor-multi-agent!` |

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
| <img src="https://api.iconify.design/mdi/memory.svg?color=%23059669" width="18" alt=""> **Session memory** | One thread (`thread_id="thread_test_001"`) is reused for the whole session, so follow-ups can build on earlier research |
| <img src="https://api.iconify.design/mdi/exit-to-app.svg?color=%2364748B" width="18" alt=""> **Exit** | `exit` or `quit` ends the session; empty input is ignored |
| <img src="https://api.iconify.design/mdi/lifebuoy.svg?color=%23059669" width="18" alt=""> **Error handling** | Exceptions are caught per turn and printed as `Error: <Type>: <message>`, so a failed turn does not kill the session |
| <img src="https://api.iconify.design/mdi/timer-off-outline.svg?color=%23D97706" width="18" alt=""> **No streaming** | Each turn is a single blocking `invoke()`; only the last message is printed |

---

## <img src="https://api.iconify.design/mdi/folder-outline.svg?color=%2364748B" width="24" alt=""> Project structure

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

## <img src="https://api.iconify.design/mdi/transit-connection-variant.svg?color=%233B82F6" width="24" alt=""> How it works

*Three layers: a routing layer that decides who works, an agent layer that does the work, and a guardrail layer that keeps every run bounded.*

### <img src="https://api.iconify.design/mdi/swap-horizontal.svg?color=%238B5CF6" width="20" alt=""> Request routing

The supervisor classifies each turn into one of three paths — rules from `prompts/supervisor.py`.

| The user asks for… | Supervisor behaviour | Subagents |
| :--- | :--- | :--- |
| Greetings, small talk, identity questions, simple questions | Answers directly — no tools | — |
| Research, investigation, an evidence-based answer | Hands off to the Researcher, then answers from the report | <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="16" alt=""> Researcher |
| An article, blog post, report or other substantial content | Hands off to the Researcher **first**, then to the Copywriter | <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="16" alt=""> Researcher → <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="16" alt=""> Copywriter |
| Something vague ("write something for an important occasion") | Asks for clarification before delegating | — |

#### Paths at a glance

| Path | Flow |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/comment-outline.svg?color=%2364748B" width="18" alt=""> **Chat** | <img src="https://api.iconify.design/mdi/account.svg?color=%2364748B" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/comment-outline.svg?color=%2364748B" width="20" alt=""> |
| <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="18" alt=""> **Research only** | <img src="https://api.iconify.design/mdi/account.svg?color=%2364748B" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/comment-outline.svg?color=%2364748B" width="20" alt=""> |
| <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="18" alt=""> **Writing** | <img src="https://api.iconify.design/mdi/account.svg?color=%2364748B" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/file-document-outline.svg?color=%2364748B" width="20" alt=""> |
| <img src="https://api.iconify.design/mdi/help-circle-outline.svg?color=%23D97706" width="18" alt=""> **Ambiguous** | <img src="https://api.iconify.design/mdi/account.svg?color=%2364748B" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt=""> <img src="https://api.iconify.design/mdi/help-circle-outline.svg?color=%23D97706" width="20" alt=""> |

*Legend: user → supervisor → researcher → copywriter → reply or document. A question mark means the supervisor asks for clarification.*

#### A writing request, end to end

```mermaid
sequenceDiagram
    actor U as User (CLI)
    participant S as Supervisor
    participant R as Researcher
    participant C as Copywriter
    U->>S: "research X, then write an article"
    S->>R: handoff_to_subagent(researcher)
    Note over R: search_web ≤ 2 · extract_webpages ≤ 2
    R-->>S: ResearchReport
    S->>C: handoff_to_subagent(copywriter)
    Note over C: generate → review → ≤1 revision → finalize
    C-->>U: final_content (run ends)
```

#### Step by step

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

### <img src="https://api.iconify.design/mdi/sitemap-outline.svg?color=%238B5CF6" width="20" alt=""> Architecture

<p align="center">
  <img src="src/supervisor_graph.png" alt="Compiled supervisor graph rendered by LangGraph" width="900">
</p>

<p align="center"><em><code>src/supervisor_graph.png</code> — the compiled graph exactly as LangGraph renders it, including the Researcher's middleware nodes and the copywriter subgraph.</em></p>

#### Top-level graph

```mermaid
flowchart TD
    CLI["main.py"]:::io
    START(["START"]):::io
    S["supervisor"]:::sup
    T["tools<br/>handoff_to_subagent"]:::tool
    R["call_researcher"]:::res
    C["call_copywriter"]:::cw
    END(["END"]):::io

    CLI --> START --> S
    S -->|no tool call| END
    S -->|tool call| T
    T -->|researcher| R
    T -->|copywriter| C
    R --> S
    C --> END

    classDef sup fill:#7C3AED,color:#FFFFFF,stroke-width:2px
    classDef tool fill:#0E7490,color:#FFFFFF,stroke-width:2px
    classDef res fill:#2563EB,color:#FFFFFF,stroke-width:2px
    classDef cw fill:#DB2777,color:#FFFFFF,stroke-width:2px
    classDef io fill:#047857,color:#FFFFFF,stroke-width:2px
```

`tools` is a `ToolNode` registered with `destinations=("call_researcher", "call_copywriter")`, which turns the tool's `Command(goto=…)` into real graph edges; the two labels on those edges are the values of `agent_name`. The CLI node is shown for context — it is not part of the graph.

#### Researcher loop *(simplified)*

```mermaid
flowchart LR
    M["model<br/>gpt-oss-120b · t=0"]:::res
    T["tools<br/>search_web<br/>extract_webpages"]:::tool
    O(["structured_response<br/>ResearchReport"]):::io
    G["middleware<br/>retries · call limits"]:::sup

    M -->|tool calls| T
    T --> M
    M -->|ToolStrategy| O
    G -. wraps .-> M

    classDef sup fill:#7C3AED,color:#FFFFFF,stroke-width:2px
    classDef tool fill:#0E7490,color:#FFFFFF,stroke-width:2px
    classDef res fill:#2563EB,color:#FFFFFF,stroke-width:2px
    classDef io fill:#047857,color:#FFFFFF,stroke-width:2px
```

The model defaults to `openai/gpt-oss-120b` at temperature `0`. The real graph contains one `ModelCallLimitMiddleware` node and three `ToolCallLimitMiddleware` nodes around the model; the dotted edge means the middleware wraps every model turn.

#### Copywriter subgraph

```mermaid
flowchart TD
    START(["START"]):::io
    G["generate_content"]:::cw
    V["review_content"]:::sup
    F["finalize_content"]:::io
    END(["END"]):::io

    START --> G --> V
    V -->|approved| F
    V -->|revise| G
    V -->|budget exhausted| F
    F --> END

    classDef sup fill:#7C3AED,color:#FFFFFF,stroke-width:2px
    classDef cw fill:#DB2777,color:#FFFFFF,stroke-width:2px
    classDef io fill:#047857,color:#FFFFFF,stroke-width:2px
```

**revise** means the draft was rejected and `revision_count < MAX_REVISIONS`; **budget exhausted** means it was rejected with no revisions left, so the latest draft is finalized anyway.

#### Shared state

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

### <img src="https://api.iconify.design/mdi/robot-outline.svg?color=%23EC4899" width="20" alt=""> The agents

| | <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="16" alt=""> Supervisor | <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="16" alt=""> Researcher | <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="16" alt=""> Copywriter |
| :--- | :--- | :--- | :--- |
| **Model** | `gpt-oss-120b` | `gpt-oss-120b` | `gpt-oss-20b` |
| **Temperature** | `0.0` | `0.0` | `0.3` |
| **Tools** | `handoff_to_subagent` | `search_web`, `extract_webpages` | — |
| **Output** | Assistant reply | `ResearchReport` | `final_content` |

#### <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="20" alt=""> Supervisor — `agents/supervisor.py`

- **Model** — `get_supervisor_llm()` → `ChatGroq(model=SUPERVISOR_MODEL, temperature=0)` with `handoff_to_subagent` bound.
- **Handoff tool** — `handoff_to_subagent(agent_name: Literal["researcher", "copywriter"], task_description: str)`. Its docstring *is* the routing contract the model reads; it returns `Command(goto=f"call_{agent_name}", update={...})`.
- **Research node** — invokes the Researcher, reads `structured_response`, and raises `ValueError("Researcher did not return a valid ResearchReport.")` if it is missing.
- **Copywriter node** — raises `ValueError("Cannot call copywriter without a research report.")` when `research_report` is `None`; otherwise runs the copywriter graph and stores `final_content`.
- **Memory** — compiled with `InMemorySaver(serde=JsonPlusSerializer(allowed_msgpack_modules=[ResearchReport, ResearchFindings]))`, so Pydantic models round-trip safely through checkpoints. Callers set `recursion_limit: 50`.
- **Policy** — never write content itself · never skip the Researcher for a writing request · research completion is *not* task completion · reply in the user's language.

#### <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="20" alt=""> Researcher — `agents/researcher.py`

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

The prompt requires at most **two** `search_web` calls per task, a preference for primary and official sources, no invented facts or URLs, URLs only in `sources`, and no article writing. `extract_webpages` has no prompt limit — it is bounded only by the middleware cap below.

#### <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="20" alt=""> Copywriter — `agents/copywriter.py`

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

### <img src="https://api.iconify.design/mdi/toolbox-outline.svg?color=%230891B2" width="20" alt=""> Tools and guardrails

<p align="center">
  <img src="https://img.shields.io/badge/search_web-%E2%89%A4%202%20per%20run-3B82F6?style=flat-square" alt="search_web at most 2 per run">
  <img src="https://img.shields.io/badge/extract_webpages-%E2%89%A4%202%20per%20run-3B82F6?style=flat-square" alt="extract_webpages at most 2 per run">
  <img src="https://img.shields.io/badge/tool%20calls-%E2%89%A4%205-0891B2?style=flat-square" alt="tool calls at most 5">
  <img src="https://img.shields.io/badge/model%20calls-%E2%89%A4%2012-0891B2?style=flat-square" alt="model calls at most 12">
  <img src="https://img.shields.io/badge/revisions-%E2%89%A4%201-EC4899?style=flat-square" alt="revisions at most 1">
  <img src="https://img.shields.io/badge/recursion%20limit-50-059669?style=flat-square" alt="recursion limit 50">
</p>

#### Research tools — `tools/research_tools.py`

| Tool | Input constraints | Backend | Returns |
| :--- | :--- | :--- | :--- |
| <img src="https://api.iconify.design/mdi/magnify.svg?color=%233B82F6" width="18" alt=""> `search_web` | `query`: 3–500 chars | [`TavilySearch`](https://docs.tavily.com/documentation/api-reference/endpoint/search) `max_results=3, topic="general", search_depth="basic"` | `query`, `total_results`, and per result `title`, `url`, `content` *(first 1000 chars)*, `score` |
| <img src="https://api.iconify.design/mdi/file-download-outline.svg?color=%233B82F6" width="18" alt=""> `extract_webpages` | `urls`: 1–3 URLs | [`TavilyExtract`](https://docs.tavily.com/documentation/api-reference/endpoint/extract) `extract_depth="basic", format="markdown"` | `total_extracted`, per URL `content` *(first 2000 chars)* + `content_truncated`, and `failed_results` |

`TAVILY_API_KEY` is exported into `os.environ` when the module is imported.

#### Researcher middleware

| Middleware | Configuration | Effect |
| :--- | :--- | :--- |
| <img src="https://api.iconify.design/mdi/refresh.svg?color=%230891B2" width="18" alt=""> `ModelRetryMiddleware` | `max_retries=3` | Retries failed model calls |
| <img src="https://api.iconify.design/mdi/refresh.svg?color=%230891B2" width="18" alt=""> `ToolRetryMiddleware` | `max_retries=3`, custom `on_failure` | Retries failed tool calls; on final failure returns a message telling the model to try a different query or continue with the available sources |
| <img src="https://api.iconify.design/mdi/counter.svg?color=%230891B2" width="18" alt=""> `ToolCallLimitMiddleware` | `tool_name="search_web"`, `run_limit=2`, `exit_behavior="continue"` | Caps searches per run; further searches are blocked while the run continues |
| <img src="https://api.iconify.design/mdi/counter.svg?color=%230891B2" width="18" alt=""> `ToolCallLimitMiddleware` | `tool_name="extract_webpages"`, `run_limit=2`, `exit_behavior="continue"` | Caps extractions per run in the same way |
| <img src="https://api.iconify.design/mdi/stop-circle-outline.svg?color=%23EF4444" width="18" alt=""> `ToolCallLimitMiddleware` | `run_limit=5`, `exit_behavior="end"` | Hard stop after 5 tool calls of any kind |
| <img src="https://api.iconify.design/mdi/stop-circle-outline.svg?color=%23EF4444" width="18" alt=""> `ModelCallLimitMiddleware` | `run_limit=12`, `exit_behavior="end"` | Hard stop after 12 model calls |

> [!NOTE]
> Limits are **per run** — one `invoke()` of the Researcher. The `recursion_limit: 50` is set by the callers (`main.py` and the tests), not by the graph itself.

---

## <img src="https://api.iconify.design/mdi/cog-outline.svg?color=%2364748B" width="24" alt=""> Configuration

*Everything is environment-driven via `pydantic-settings` (`config/settings.py`). Extra variables are ignored, and both API keys are `SecretStr`.*

| Variable | Required | Default | Used by |
| :--- | :---: | :--- | :--- |
| `GROQ_API_KEY` | <img src="https://api.iconify.design/mdi/check-circle.svg?color=%23059669" width="16" alt=""> Yes | — | All three LLM factories |
| `TAVILY_API_KEY` | <img src="https://api.iconify.design/mdi/check-circle.svg?color=%23059669" width="16" alt=""> Yes | — | `search_web` / `extract_webpages` |
| `SUPERVISOR_MODEL` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | `openai/gpt-oss-120b` | Supervisor |
| `RESEARCHER_MODEL` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | `openai/gpt-oss-120b` | Researcher |
| `COPYWRITER_MODEL` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | `openai/gpt-oss-20b` | Copywriter **and** reviewer |
| `LANGSMITH_TRACING` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | — | Enables LangSmith tracing (`true`) |
| `LANGSMITH_API_KEY` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | — | LangSmith authentication |
| `LANGSMITH_PROJECT` | <img src="https://api.iconify.design/mdi/minus-circle-outline.svg?color=%2364748B" width="16" alt=""> No | — | LangSmith project name |

```dotenv
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key

# Optional — these are the defaults
SUPERVISOR_MODEL=openai/gpt-oss-120b
RESEARCHER_MODEL=openai/gpt-oss-120b
COPYWRITER_MODEL=openai/gpt-oss-20b

# Optional — LangSmith tracing
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key
LANGSMITH_PROJECT=supervisor-multi-agent
```

### Models and temperatures

| Role | Factory | Default model | Temperature |
| :--- | :--- | :--- | :---: |
| <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="16" alt=""> Supervisor | `get_supervisor_llm()` | `openai/gpt-oss-120b` | `0.0` |
| <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="16" alt=""> Researcher | `get_researcher_llm()` | `openai/gpt-oss-120b` | `0.0` |
| <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="16" alt=""> Copywriter *(drafting)* | `get_copywriter_llm()` | `openai/gpt-oss-20b` | `0.3` |
| <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="16" alt=""> Copywriter *(reviewer)* | `get_copywriter_llm()` + `with_structured_output` | `openai/gpt-oss-20b` | `0.3` |

All factories are `lru_cache`d, so each agent gets exactly one client per process. Models must support tool calling; the reviewer additionally needs strict JSON-schema structured output.

### <img src="https://api.iconify.design/mdi/eye-outline.svg?color=%238B5CF6" width="20" alt=""> Observability

Set the three `LANGSMITH_*` variables in `.env` to trace runs. The Researcher is created with `name="Researcher"`, so it is labelled as its own agent, and the copywriter graph contributes the `generate_content`, `review_content` and `finalize_content` steps.

### <img src="https://api.iconify.design/mdi/lifebuoy.svg?color=%23059669" width="20" alt=""> Troubleshooting

| Symptom | Cause | Fix |
| :--- | :--- | :--- |
| `ValidationError: GROQ_API_KEY Field required` at startup | Settings are validated as soon as the agents are imported | Put both keys in `.env` before running |
| `Hello from supervisor-multi-agent!` | The console script points at the stub in `__init__.py` | Run `uv run python -m supervisor_multi_agent.main` |
| `ValueError: Researcher did not return a valid ResearchReport.` | The model did not emit the structured report, and `handle_errors=False` makes that fatal | Retry the turn; the Researcher is capped at 12 model calls per run |
| `ValueError: Cannot call copywriter without a research report.` | The supervisor handed off to the copywriter before any research existed | Ask for research first — the state guard is doing its job |
| Tests fail with `401` or `429` | The tests call live Groq and Tavily APIs, and the copywriter test still generates drafts for real | Check keys and quotas; the conversation suite waits 30 s between scenarios |
| Nothing appears until the turn finishes | The CLI prints only the last message | Watch the run in LangSmith |

---

## <img src="https://api.iconify.design/mdi/flask-outline.svg?color=%23059669" width="24" alt=""> Testing

*The `tests/` directory contains four runnable scripts. **None of them are offline** — they call the live Groq and Tavily APIs.*

| Script | What it checks | How to run |
| :--- | :--- | :--- |
| <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="18" alt=""> `tests/research_agent_test.py` | Invokes the Researcher on an agentic-AI topic, asserts the `ResearchReport` shape and that `search_web` ≤ 2 and `extract_webpages` ≤ 2 calls were made | `uv run python tests/research_agent_test.py` |
| <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="18" alt=""> `tests/copywriter_test.py` | Drives the revision loop with a mocked reviewer: first review rejects, second approves; asserts 2 review calls, `revision_count == 1`, `approved is True`, non-empty `final_content` | `uv run python tests/copywriter_test.py` |
| <img src="https://api.iconify.design/mdi/sitemap-outline.svg?color=%238B5CF6" width="18" alt=""> `tests/test_supervisor.py` | One end-to-end writing request through the full graph; prints the report topic, findings count, final content and last message | `uv run python tests/test_supervisor.py` |
| <img src="https://api.iconify.design/mdi/comment-outline.svg?color=%2364748B" width="18" alt=""> `tests/supervisor_conversation_test.py` | Six scenarios on a single thread, 30 s apart: research-only, general conversation, writing from previous research, writing that needs new research, clarification handling, topic switching. Prints `PASSED`/`FAILED` per check | `uv run python tests/supervisor_conversation_test.py` |

> [!NOTE]
> `pytest` is **not** a declared dependency. `uv run --with pytest pytest` collects exactly two tests — `tests/copywriter_test.py::test_copywriter_revision` and `tests/research_agent_test.py::test_researcher`. The other two files are `__main__` scripts, so pytest collects nothing from them.

> [!WARNING]
> The copywriter test patches `get_copywriter_llm`, which only affects the **reviewer**. Draft generation uses the module-level `generate_llm` bound at import time, so it still calls Groq.

The conversation suite validates routing behaviour — who was called, in what order, and whether state was replaced — rather than model wording.

---

## <img src="https://api.iconify.design/mdi/puzzle-outline.svg?color=%23EC4899" width="24" alt=""> Extending the system

| Goal | Where to change |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/tune-variant.svg?color=%23D97706" width="18" alt=""> Swap models | `SUPERVISOR_MODEL` / `RESEARCHER_MODEL` / `COPYWRITER_MODEL` in `.env` |
| <img src="https://api.iconify.design/mdi/thermometer.svg?color=%23D97706" width="18" alt=""> Change creativity | `temperature` in `config/llm.py` |
| <img src="https://api.iconify.design/mdi/shield-check-outline.svg?color=%230891B2" width="18" alt=""> Tune research limits / retries | The `middleware=[...]` list in `build_researcher_agent()` |
| <img src="https://api.iconify.design/mdi/ruler.svg?color=%2364748B" width="18" alt=""> Change tool bounds | `SearchInput` / `ExtractInput` and the truncation slices in `tools/research_tools.py` |
| <img src="https://api.iconify.design/mdi/toolbox-outline.svg?color=%230891B2" width="18" alt=""> Add a research tool | Append it to `research_tools`; add a matching `ToolCallLimitMiddleware` if it needs a cap |
| <img src="https://api.iconify.design/mdi/refresh-auto.svg?color=%23EC4899" width="18" alt=""> Allow more revisions | `MAX_REVISIONS` in `agents/copywriter.py` |
| <img src="https://api.iconify.design/mdi/robot-outline.svg?color=%23EC4899" width="18" alt=""> Add a subagent | Extend the `Literal` in `handoff_to_subagent`, add a `call_<agent>` node, list it in `ToolNode(destinations=...)`, add its edge, and describe it in `SUPERVISOR_SYSTEM_PROMPT` |
| <img src="https://api.iconify.design/mdi/database-outline.svg?color=%2364748B" width="18" alt=""> Persist memory across sessions | Replace `InMemorySaver` with a durable checkpointer and keep every custom state type in `allowed_msgpack_modules` |
| <img src="https://api.iconify.design/mdi/image-outline.svg?color=%2364748B" width="18" alt=""> Re-render the diagram | `from langchain_core.runnables.graph_mermaid import MermaidDrawMethod`, then `build_supervisor_agent().get_graph().draw_mermaid_png(output_file_path="src/supervisor_graph.png", draw_method=MermaidDrawMethod.PYPPETEER)` |

> [!TIP]
> `pyppeteer` is already a dependency, so the diagram can be regenerated locally. The first render downloads a Chromium build.

---

## <img src="https://api.iconify.design/mdi/target.svg?color=%23D97706" width="24" alt=""> Design decisions

| Decision | Why it matters |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/swap-horizontal.svg?color=%238B5CF6" width="18" alt=""> **One handoff tool, not one per agent** | A single `handoff_to_subagent` with a `Literal` target keeps the tool surface small and puts the routing rules in one docstring the model reads |
| <img src="https://api.iconify.design/mdi/source-branch.svg?color=%238B5CF6" width="18" alt=""> **`Command(goto=…, update=…)` for handoffs** | Routing and state mutation are one atomic operation, and `ToolNode(destinations=…)` makes the jump visible in the graph |
| <img src="https://api.iconify.design/mdi/eraser.svg?color=%233B82F6" width="18" alt=""> **Fresh research wipes old results** | Handing off to the Researcher clears `research_report` and `final_content`, so a topic switch cannot leave a stale report behind for the copywriter |
| <img src="https://api.iconify.design/mdi/file-document-outline.svg?color=%2364748B" width="18" alt=""> **Subagents get a brief, not a transcript** | `task_description` is self-contained, which keeps subagent context small and predictable |
| <img src="https://api.iconify.design/mdi/arrow-u-left-top.svg?color=%238B5CF6" width="18" alt=""> **Research returns to the supervisor; writing ends the run** | The supervisor must decide whether writing is required after research, while the finished content is the natural terminal output |
| <img src="https://api.iconify.design/mdi/code-braces.svg?color=%233B82F6" width="18" alt=""> **Typed outputs everywhere** | `ToolStrategy` for the report and strict JSON schema for the review remove brittle text parsing and make the research → writing contract explicit |
| <img src="https://api.iconify.design/mdi/alert-outline.svg?color=%23D97706" width="18" alt=""> **`handle_errors=False` on `ToolStrategy`** | A malformed structured response fails loudly in `call_researcher` instead of silently degrading |
| <img src="https://api.iconify.design/mdi/shield-check-outline.svg?color=%230891B2" width="18" alt=""> **Guardrails as middleware** | Limits and retries stay declarative and testable, and they show up as nodes in the rendered graph |
| <img src="https://api.iconify.design/mdi/tune-variant.svg?color=%23D97706" width="18" alt=""> **Deterministic where it matters** | Temperature `0.0` for orchestration and research, `0.3` only for prose |
| <img src="https://api.iconify.design/mdi/lock-outline.svg?color=%2364748B" width="18" alt=""> **Allowlisted serializer** | `JsonPlusSerializer(allowed_msgpack_modules=[ResearchReport, ResearchFindings])` lets Pydantic objects be checkpointed without opening the door to arbitrary deserialization |

---

## <img src="https://api.iconify.design/mdi/alert-outline.svg?color=%23D97706" width="24" alt=""> Known limitations

*Verified gaps in the current repository — useful if you plan to build on it.*

| Gap | What the code does today |
| :--- | :--- |
| <img src="https://api.iconify.design/mdi/scale-balance.svg?color=%23D97706" width="18" alt=""> **No `LICENSE` file** | No license is declared, so the project is not explicitly open source |
| <img src="https://api.iconify.design/mdi/file-document-edit-outline.svg?color=%23D97706" width="18" alt=""> **Placeholder project metadata** | `pyproject.toml` still has `description = "Add your description here"` |
| <img src="https://api.iconify.design/mdi/power-plug-off-outline.svg?color=%23EF4444" width="18" alt=""> **Broken console script** | `supervisor-multi-agent` resolves to `supervisor_multi_agent:main`, the hello-world stub in `__init__.py`; the real CLI is `supervisor_multi_agent.main:main` |
| <img src="https://api.iconify.design/mdi/memory.svg?color=%23D97706" width="18" alt=""> **In-process memory only** | `InMemorySaver` loses history on restart, and `main.py` hard-codes `thread_id="thread_test_001"`, so every session starts from the same empty thread |
| <img src="https://api.iconify.design/mdi/check-circle-outline.svg?color=%23D97706" width="18" alt=""> **Approval is advisory** | `finalize_content` returns the latest draft even when the reviewer never approved it (the approval check is commented out), and `MAX_REVISIONS = 1` caps the loop at a single revision |
| <img src="https://api.iconify.design/mdi/eye-off-outline.svg?color=%23D97706" width="18" alt=""> **The supervisor never sees the final content** | `call_copywriter` goes straight to `END`; the edge back to `supervisor` is commented out |
| <img src="https://api.iconify.design/mdi/compass-outline.svg?color=%23D97706" width="18" alt=""> **The research → copywriter order is prompt-enforced** | The only hard guard is "the copywriter requires a research report" |
| <img src="https://api.iconify.design/mdi/timer-off-outline.svg?color=%23D97706" width="18" alt=""> **No streaming or progress feedback** | Each turn is one blocking `invoke()`; intermediate tool activity is only visible through LangSmith |
| <img src="https://api.iconify.design/mdi/broom.svg?color=%23D97706" width="18" alt=""> **No CI, lint, type-check or formatting config** | No dev/test dependencies are declared either |
| <img src="https://api.iconify.design/mdi/flask-outline.svg?color=%23D97706" width="18" alt=""> **No offline tests** | Every test hits live APIs; the copywriter test still performs real draft generation |
| <img src="https://api.iconify.design/mdi/code-tags.svg?color=%2364748B" width="18" alt=""> **Minor code hygiene** | Unused imports (`AnyMessage` in `agents/supervisor.py`, `pprint` in `agents/researcher.py`, `AIMessage` in `agents/copywriter.py`) and a commented-out debug variant of `call_researcher` remain in the source |
| <img src="https://api.iconify.design/mdi/package-variant.svg?color=%2364748B" width="18" alt=""> **`pyppeteer` is a runtime dependency** | It is used only to render the graph image and would fit better as an optional/dev dependency |

---

## <img src="https://api.iconify.design/mdi/package-variant.svg?color=%2364748B" width="24" alt=""> Tech stack

| Layer | Package | Version in `uv.lock` |
| :--- | :--- | :--- |
| <img src="https://api.iconify.design/mdi/sitemap-outline.svg?color=%238B5CF6" width="18" alt=""> Orchestration | `langgraph` | 1.2.24 |
| <img src="https://api.iconify.design/mdi/robot-outline.svg?color=%23EC4899" width="18" alt=""> Agent framework | `langchain` | 1.5.2 |
| <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="18" alt=""> LLM provider | `langchain-groq` | 1.2.1 |
| <img src="https://api.iconify.design/mdi/web.svg?color=%230891B2" width="18" alt=""> Web research | `langchain-tavily` | 0.2.18 |
| <img src="https://api.iconify.design/mdi/chart-timeline-variant.svg?color=%23059669" width="18" alt=""> Tracing | `langsmith` | 0.16.3 |
| <img src="https://api.iconify.design/mdi/cog-outline.svg?color=%2364748B" width="18" alt=""> Settings | `pydantic-settings` | 2.16.3 |
| <img src="https://api.iconify.design/mdi/file-key-outline.svg?color=%2364748B" width="18" alt=""> Env loading | `python-dotenv` | 1.2.4 |
| <img src="https://api.iconify.design/mdi/image-outline.svg?color=%2364748B" width="18" alt=""> Graph rendering | `pyppeteer` | 0.0.25 |
| <img src="https://api.iconify.design/mdi/package-variant.svg?color=%2364748B" width="18" alt=""> Build backend | `uv_build` | `>=0.13.10,<0.14.0` *(build requirement in `pyproject.toml`)* |

<sub>Key transitive versions: `langchain-core` 1.8.5 · `langgraph-checkpoint` 4.3.2 · `langgraph-prebuilt` 1.1.3 · `pydantic` 2.14.4.</sub>

---

## <img src="https://api.iconify.design/mdi/account.svg?color=%2364748B" width="24" alt=""> Contact

<table>
<tr>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/email-outline.svg?color=%2364748B" width="28" alt=""><br/>
  <b>Email</b><br/>
  <a href="mailto:ziada00700@gmail.com">ziada00700@gmail.com</a>
</td>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/phone.svg?color=%2364748B" width="28" alt=""><br/>
  <b>Phone</b><br/>
  +20 120 024 9877
</td>
<td align="center" width="33%">
  <img src="https://api.iconify.design/mdi/map-marker-outline.svg?color=%2364748B" width="28" alt=""><br/>
  <b>Location</b><br/>
  Cairo, Egypt
</td>
</tr>
</table>

<p align="center">
  <a href="https://www.linkedin.com/in/zeyad-ahmed-ab9595250"><img src="https://img.shields.io/badge/LinkedIn-Zeyad%20Ahmed-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="https://github.com/Zeyad-Ahmed-Mostaga"><img src="https://img.shields.io/badge/GitHub-Zeyad--Ahmed--Mostaga-24292F?style=flat-square&logo=github&logoColor=white" alt="GitHub"></a>
</p>

---

<div align="center">

<p>
  <img src="https://api.iconify.design/mdi/brain.svg?color=%238B5CF6" width="24" alt="">
  <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt="">
  <img src="https://api.iconify.design/mdi/microscope.svg?color=%233B82F6" width="24" alt="">
  <img src="https://api.iconify.design/mdi/arrow-right.svg?color=%2364748B" width="16" alt="">
  <img src="https://api.iconify.design/mdi/pen.svg?color=%23EC4899" width="24" alt="">
</p>

**Built by [Zeyad Ahmed](https://github.com/Zeyad-Ahmed-Mostaga)**

Powered by [LangChain](https://www.langchain.com/) · [LangGraph](https://www.langchain.com/langgraph) · [Groq](https://groq.com/) · [Tavily](https://tavily.com/) · [LangSmith](https://www.langchain.com/langsmith) · [Pydantic](https://docs.pydantic.dev/) · [uv](https://docs.astral.sh/uv/)

<sub><a href="#overview">↑ Back to top</a></sub>

</div>

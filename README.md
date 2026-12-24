<div align="center">

# Deep Research Agent

**Give it a topic. It assembles a team of AI analysts, waits for your approval, interviews a web-grounded expert from each analyst's angle in parallel, and writes one cited report.**

[![Python 3.15+](https://img.shields.io/badge/python-3.15+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Built with LangGraph](https://img.shields.io/badge/built%20with-LangGraph-1C3C3C)](https://github.com/langchain-ai/langgraph)
[![Search by Tavily](https://img.shields.io/badge/search-Tavily-5B5BD6)](https://tavily.com/)
[![Managed with uv](https://img.shields.io/badge/managed%20with-uv-DE5FE9)](https://github.com/astral-sh/uv)

[Quickstart](#quickstart) · [How it works](#how-it-works) · [Usage](#usage) · [Customization](#customization) · [Reference](#reference)

</div>

---

## Contents

- [Why this agent](#why-this-agent)
- [Quickstart](#quickstart)
- [How it works](#how-it-works)
  - [System overview](#system-overview)
  - [The research graph](#the-research-graph)
  - [The interview graph](#the-interview-graph)
  - [Pausing for your approval](#pausing-for-your-approval)
  - [How interviews reach the report](#how-interviews-reach-the-report)
  - [How the report is assembled](#how-the-report-is-assembled)
- [Usage](#usage)
  - [Studio](#studio) · [Python](#python) · [HTTP](#http) · [Running one part](#running-one-part)
- [Cost and performance](#cost-and-performance)
- [Configuration](#configuration)
- [Customization](#customization)
- [Tracing](#tracing)
- [Reference](#reference)
  - [Graphs](#graphs) · [Nodes](#nodes) · [State](#state) · [Structured outputs](#structured-outputs)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)

## Why this agent

A single prompt tends to give you one perspective on a topic. This agent splits the topic into themes, assigns an analyst persona to each, and has every analyst question an expert who is told to answer only from live search results.

- **Several perspectives.** Each analyst has its own role, affiliation and concerns, so the interviews pull in different directions.
- **You approve the team first.** The run pauses before any interview starts. Ask for changes in plain language as many times as you like.
- **Follow-up questions.** Each analyst reads the expert's first answer and digs further, instead of running one search and stopping.
- **Parallel research.** Every approved analyst gets its own interview, and all interviews run at the same time.
- **Cited output.** Source links are carried from the search results through to the final report.
- **Recoverable runs.** If a step fails, the run can continue from that step without repeating the finished ones.
- **Usable in parts.** Analyst creation and interviewing are also exposed as standalone graphs.

## Quickstart

### Requirements

| You need | For |
| --- | --- |
| Python 3.15 or later | Running the agent |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | Installing dependencies |
| [OpenAI API key](https://platform.openai.com/api-keys) | All model calls |
| [Tavily API key](https://app.tavily.com/) | Web search |
| [LangSmith account](https://smith.langchain.com/) | Optional: the Studio interface and tracing |

### Set up and run

**1. Install.** From the root of your copy of the repository:

```bash
uv sync
```

This creates a virtual environment in `.venv` and installs the agent and its dependencies there.

**2. Add your keys** to a `.env` file in the project root. Git already ignores it.

```dotenv
OPENAI_API_KEY=your-openai-key
TAVILY_API_KEY=your-tavily-key
```

**3. Start the server.**

```bash
uv run langgraph dev
```

It listens on `http://127.0.0.1:2024` and opens Studio in your browser.

**4. Run your first report.** In Studio, choose `research_agent` and enter:

| Field | Example |
| --- | --- |
| `topic` | `Solid-state batteries for electric cars` |
| `max_analysts` | `3` |

When the run pauses, reply `continue` to approve the analysts, or describe what to change. The finished report is in `final_report`.

No LangSmith account? Use the agent from [Python](#python) or over [HTTP](#http) instead.

## How it works

### System overview

The agent is three [LangGraph](https://github.com/langchain-ai/langgraph) graphs in one Python package. You can call them through the LangGraph server or import them directly.

```mermaid
flowchart LR
    studio[Studio] --> server[LangGraph server]
    http[HTTP client] --> server
    server --> graphs
    python[Your Python code] --> graphs

    subgraph graphs [deep_research_agent]
        research[research_agent]
        analysts[create_analysts]
        interview[interview_analyst]
        research -->|runs one per analyst| interview
    end

    graphs --> openai[(OpenAI<br/>model calls)]
    graphs --> tavily[(Tavily<br/>web search)]
    graphs -.->|optional| langsmith[(LangSmith<br/>traces)]

    classDef client fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef graphNode fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef external fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    class studio,http,python,server client
    class research,analysts,interview graphNode
    class openai,tavily,langsmith external
```

### The research graph

`research_agent` runs the whole process, from topic to report.

```mermaid
flowchart TD
    start([Topic and number of analysts]) --> create[create_analysts]
    create --> review{{human_feedback<br/>run pauses here}}
    review -->|changes requested| create
    review -->|approved| i1[conduct_interview<br/>analyst 1]
    review -->|approved| i2[conduct_interview<br/>analyst 2]
    review -->|approved| i3[conduct_interview<br/>analyst N]
    i1 --> sections[(sections)]
    i2 --> sections
    i3 --> sections
    sections --> intro[write_introduction]
    sections --> body[write_report]
    sections --> concl[write_conclusion]
    intro --> final[finalize_report]
    body --> final
    concl --> final
    final --> done([Cited Markdown report])

    classDef llm fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef human fill:#fef3c7,stroke:#d97706,color:#0f172a
    classDef sub fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef plain fill:#f1f5f9,stroke:#64748b,color:#0f172a
    class create,intro,body,concl llm
    class review human
    class i1,i2,i3 sub
    class start,sections,final,done plain
```

Blue steps call the model, amber waits for you, and green steps are interviews.

1. **Create analysts.** The model picks the strongest themes in the topic and writes one analyst persona for each.
2. **Ask for approval.** The run pauses with the proposed team. Changes loop back to step 1.
3. **Interview in parallel.** Each approved analyst starts its own copy of the interview graph.
4. **Write in parallel.** Once every interview has finished, the introduction, body and conclusion are written at the same time from the same set of sections.
5. **Assemble.** When all three parts are ready, plain Python code joins them into the final report.

### The interview graph

Each `conduct_interview` step is a complete run of this graph.

```mermaid
flowchart TD
    start([Analyst persona and topic]) --> question[generate_question<br/>analyst asks]
    question --> s1[search_web_1]
    question --> s2[search_web_2]
    s1 --> context[(context)]
    s2 --> context
    context --> answer[generate_answer<br/>expert replies from context]
    answer --> turns{Turn limit reached?}
    turns -->|no| question
    turns -->|yes| save[save_interview]
    save --> section[write_section]
    section --> done([One cited report section])

    classDef llm fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef search fill:#ede9fe,stroke:#7c3aed,color:#0f172a
    classDef plain fill:#f1f5f9,stroke:#64748b,color:#0f172a
    class question,answer,section llm
    class s1,s2 search
    class start,context,turns,save,done plain
```

In each turn:

1. **The analyst asks a question**, in character and with the conversation so far in view.
2. **Two searches run in parallel.** Each asks the model to turn the latest question into a search query, then fetches up to three Tavily results.
3. **The expert answers** from everything found so far, including results from earlier turns, and cites sources by number.

After the last turn (two by default), the transcript and all search results are used to write a section of up to about 400 words with its own source list.

### Pausing for your approval

The run stops at `human_feedback` and is saved on its thread. You can resume it whenever you like, for as long as that saved state exists.

```mermaid
sequenceDiagram
    actor You
    participant Agent as research_agent
    participant Model as OpenAI
    participant Search as Tavily

    You->>Agent: topic, max_analysts
    Agent->>Model: Propose analysts
    Model-->>Agent: Analyst personas
    Agent-->>You: Pause: are these analysts ok?

    loop Until you approve
        You->>Agent: "Focus on safety and supply chains"
        Agent->>Model: Approve or revise?
        Model-->>Agent: revise
        Agent->>Model: Propose new analysts
        Model-->>Agent: Analyst personas
        Agent-->>You: Pause: are these analysts ok?
    end

    You->>Agent: "continue"
    par For each analyst
        Agent->>Search: Search the web
        Search-->>Agent: Results
        Agent->>Model: Interview and write section
        Model-->>Agent: Section
    end
    Agent->>Model: Write introduction, body, conclusion
    Model-->>Agent: Report parts
    Agent-->>You: final_report
```

You don't need special commands, because the model decides whether your reply asks for a change:

| Your reply | What happens |
| --- | --- |
| Empty | Approved immediately, without a model call |
| `continue`, `looks good`, `thanks` | Read as approval; interviews start |
| `Focus on safety and supply chains instead` | Read as a change; a new team is proposed and the run pauses again |

> [!TIP]
> Each change creates a completely new team from the topic and your **latest reply only**. The model doesn't see the previous team or your earlier replies. Describe the whole team you want, for example "A battery chemist, a car maker's supply chain lead and a safety regulator".

### How interviews reach the report

Each interview has its own private state. When it ends, LangGraph copies back only the keys that the parent graph also defines. The parent's `sections` key uses an `add` reducer, so parallel results are joined instead of overwriting each other.

```mermaid
flowchart LR
    subgraph interview [InterviewState: one per analyst]
        private[analyst, context,<br/>interview, max_turns]
        shared[sections, messages]
    end
    subgraph research [ResearchGraphState]
        merged[sections, messages<br/>merged from all interviews]
        report[introduction, content,<br/>conclusion, final_report]
    end
    shared -->|merged by reducers| merged
    merged --> report

    classDef keep fill:#f1f5f9,stroke:#64748b,color:#0f172a
    classDef pass fill:#dcfce7,stroke:#16a34a,color:#0f172a
    class private,report keep
    class shared,merged pass
```

`messages` is shared too, so the parent thread also ends up with every interview's transcript.

### How the report is assembled

`finalize_report` doesn't call the model. It drops the body's `## Insights` heading, moves the source list to the end, and joins the parts with dividers:

```markdown
# <title>
## Introduction
...
---
<insights drawn from every interview, with [1] style citations>
---
## Conclusion
...
## Sources
[1] <link>
[2] <link>
```

## Usage

### Studio

Studio is the easiest way to explore the agent: you can watch each step run, inspect the state after it, and answer the approval question in the interface. Start it with `uv run langgraph dev`.

### Python

Run scripts with `uv run python your_script.py`. Pausing needs a checkpointer to hold the saved state. The server provides one, but in your own code you compile the graph with one.

This example asks for approval in the terminal and saves the report:

```python
from pathlib import Path

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from deep_research_agent.graphs.research import builder

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "batteries"}}

state = graph.invoke({"topic": "Solid-state batteries", "max_analysts": 3}, config)

# The graph pauses until the analysts are approved
while "__interrupt__" in state:
    for analyst in state["analysts"]:
        print(analyst.persona, end="\n\n")
    reply = input("Press Enter to approve, or describe a change: ")
    state = graph.invoke(Command(resume=reply), config)

Path("report.md").write_text(state["final_report"])
```

Use a new `thread_id` for each report. `InMemorySaver` loses its state when the process ends; to resume after a restart, use one of LangGraph's database checkpointers.

**Show progress.** Stream updates to see each step as it finishes, including the steps inside interviews:

```python
config = {"configurable": {"thread_id": "batteries-streamed"}}
graph.invoke({"topic": "Solid-state batteries", "max_analysts": 3}, config)

updates = graph.stream(Command(resume="continue"), config, stream_mode="updates", subgraphs=True)
for namespace, update in updates:
    for step in update:
        print("interview:" if namespace else "report:", step)

report = graph.get_state(config).values["final_report"]
```

**Continue after a failure.** If a step raises an error, such as a rate limit or a dropped connection, call the graph again with `None` and the same `config`. Finished steps are not repeated:

```python
state = graph.invoke(None, config)
```

### HTTP

With `uv run langgraph dev` running:

```bash
# Create a thread and copy its thread_id
curl -s -X POST http://127.0.0.1:2024/threads \
  -H "Content-Type: application/json" -d '{}'

THREAD_ID=paste-thread-id-here

# Start the run; this returns when it pauses for review
curl -s -X POST "http://127.0.0.1:2024/threads/$THREAD_ID/runs/wait" \
  -H "Content-Type: application/json" \
  -d '{"assistant_id": "research_agent", "input": {"topic": "Solid-state batteries", "max_analysts": 3}}'

# Approve the analysts; this returns the finished state
curl -s -X POST "http://127.0.0.1:2024/threads/$THREAD_ID/runs/wait" \
  -H "Content-Type: application/json" \
  -d '{"assistant_id": "research_agent", "command": {"resume": "continue"}}'
```

To follow progress, send the last request to `/runs/stream` instead of `/runs/wait`:

```bash
curl -N -X POST "http://127.0.0.1:2024/threads/$THREAD_ID/runs/stream" \
  -H "Content-Type: application/json" \
  -d '{"assistant_id": "research_agent", "command": {"resume": "continue"}, "stream_mode": ["updates"], "stream_subgraphs": true}'
```

To read a thread's saved state at any time:

```bash
curl -s "http://127.0.0.1:2024/threads/$THREAD_ID/state"
```

Interactive API docs are at `http://127.0.0.1:2024/docs`.

### Running one part

Run a single interview when you already know whose perspective you want. It never pauses, so it needs no checkpointer:

```python
from langchain_core.messages import HumanMessage

from deep_research_agent.graphs.interview import question_answer_graph
from deep_research_agent.schemas import Analyst

analyst = Analyst(
    name="Dr. Maya Chen",
    affiliation="Independent battery lab",
    role="Materials scientist",
    description="Focuses on why solid electrolytes fail and what limits mass production",
)

result = question_answer_graph.invoke({
    "analyst": analyst,
    "messages": [HumanMessage("So you said you were writing an article on solid-state batteries")],
    "max_turns": 3,
})
print(result["sections"][0])
```

`create_analysts` runs only the first half of the process, up to an approved team. Use it like `research_agent`, importing `builder` from `deep_research_agent.graphs.analysts`.

## Cost and performance

For *N* analysts and *T* interview turns, a run makes:

- **N × (4T + 1) + 5** model calls
- **N × 2T** Tavily searches

| Analysts | Turns | Model calls | Searches |
| :-: | :-: | :-: | :-: |
| 1 | 2 | 14 | 4 |
| 3 | 2 | 32 | 12 |
| 5 | 2 | 50 | 20 |
| 3 | 3 | 44 | 18 |

This assumes you approve the first team with a text reply. An empty reply saves one call, and each round of changes adds two.

- **Analysts mostly add cost, not time.** Interviews run in parallel, so the wait depends on the slowest one, unless your OpenAI or Tavily rate limits get in the way.
- **Turns add both.** They run one after another, and each later answer reads all the search results so far.

## Configuration

### Environment variables

Set these in `.env`. Restart the server after changing them.

| Variable | Required | Purpose |
| --- | :-: | --- |
| `OPENAI_API_KEY` | Yes | Model calls |
| `TAVILY_API_KEY` | Yes | Web search |
| `LANGSMITH_TRACING` | No | Set to `true` to record runs in LangSmith |
| `LANGSMITH_API_KEY` | For tracing | LangSmith key |
| `LANGSMITH_PROJECT` | No | LangSmith project that receives the traces |
| `LANGSMITH_ENDPOINT` | No | Set this if your LangSmith account is outside the US region |

### Settings in code

| To change | Edit | Default |
| --- | --- | --- |
| Model and temperature | [`llm.py`](src/deep_research_agent/llm.py) | `gpt-5.6-terra`, `0` |
| Interview turns | `initiate_all_interviews` in [`routing.py`](src/deep_research_agent/routing.py) | `2` |
| Results per search | `search_web_1` and `search_web_2` in [`nodes/interview.py`](src/deep_research_agent/nodes/interview.py) | `3` |
| Tone, length and structure | [`prompts/`](src/deep_research_agent/prompts/) | |

## Customization

### Use another model

Every step shares the one model in `llm.py`. Any LangChain chat model that supports structured output will work. Install its provider package, then change the model string:

```python
from langchain.chat_models import init_chat_model

model = init_chat_model("openai:gpt-5.6-terra", temperature=0)
```

### Run longer interviews

Pass `max_turns` to each interview in `initiate_all_interviews`:

```python
Send("conduct_interview", {
    "analyst": analyst,
    "messages": [HumanMessage(content=f"so you said you were writing an article on {topic}")],
    "max_turns": 3,
})
```

### Make the two searches different

By default both searches use the same instructions and settings, so their results often overlap. Give one a different focus in `nodes/interview.py`:

```python
web_search = TavilySearch(max_results=3, topic="news")
web_search = TavilySearch(max_results=3, include_domains=["arxiv.org", "nature.com"])
```

### Add your own source

Any node that returns `context` can feed the expert. Write the search in `nodes/interview.py`, where `retriever` is any LangChain retriever:

```python
def search_docs(state: InterviewState):
    question = state["messages"][-1].content
    documents = "\n\n---\n\n".join(
        f'<Document href="{doc.metadata["source"]}" />\n{doc.page_content}\n</Document>'
        for doc in retriever.invoke(question)
    )
    return {"context": [documents]}
```

Then connect it in `graphs/interview.py`, alongside the web searches:

```python
interview_builder.add_node("search_docs", search_docs)
interview_builder.add_edge("generate_question", "search_docs")
interview_builder.add_edge("search_docs", "generate_answer")
```

Keep the `<Document href="..." />` line, because the expert takes its citations from it.

## Tracing

[LangSmith](https://smith.langchain.com/) records every step, prompt, search and model response, with timing and token use. To turn it on, add this to `.env` and restart:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-key
LANGSMITH_PROJECT=deep-research-agent
```

The project appears in LangSmith after its first trace arrives.

> [!IMPORTANT]
> With tracing on, your topics, prompts, search results and reports are sent to LangSmith.

## Reference

### Graphs

[`langgraph.json`](langgraph.json) registers these with the server:

| Graph | What it does | Input | Main output | Pauses |
| --- | --- | --- | --- | :-: |
| `research_agent` | Full process, topic to report | `topic`, `max_analysts` | `final_report` | Yes |
| `create_analysts` | Proposes and revises analysts | `topic`, `max_analysts` | `analysts` | Yes |
| `interview_analyst` | Runs one interview | `analyst`, `messages`, optional `max_turns` | `sections` | No |

### Nodes

| Node | Calls | Reads | Writes |
| --- | --- | --- | --- |
| **Analysts** | | | |
| `create_analysts` | Model | `topic`, `max_analysts`, `human_analyst_feedback` | `analysts`, `messages` |
| `human_feedback` | You, then model | `analysts` | `human_analyst_feedback`, `messages` |
| **Interview** | | | |
| `generate_question` | Model | `analyst`, `messages` | `messages` |
| `search_web_1`, `search_web_2` | Model, then Tavily | `messages` | `context` |
| `generate_answer` | Model | `analyst`, `messages`, `context` | `messages` |
| `save_interview` | Nothing | `messages` | `interview` |
| `write_section` | Model | `analyst`, `interview`, `context` | `sections` |
| **Report** | | | |
| `write_introduction` | Model | `topic`, `sections` | `introduction` |
| `write_report` | Model | `topic`, `sections` | `content` |
| `write_conclusion` | Model | `topic`, `sections` | `conclusion` |
| `finalize_report` | Nothing | `introduction`, `content`, `conclusion` | `final_report` |

### State

**`ResearchGraphState`** is used by `research_agent`. `create_analysts` uses the first five keys.

| Key | Type | When written again | Contents |
| --- | --- | --- | --- |
| `topic` | `str` | Replaced | What to research |
| `max_analysts` | `int` | Replaced | How many analysts to ask for |
| `messages` | list of messages | Appended | Team proposals, your replies and interview transcripts |
| `human_analyst_feedback` | `str` or `None` | Replaced | The change you asked for; `None` once approved |
| `analysts` | list of `Analyst` | Replaced | The current team |
| `sections` | `list` | Appended | One written section per interview |
| `introduction`, `content`, `conclusion` | `str` | Replaced | Parts of the report |
| `final_report` | `str` | Replaced | The finished Markdown |

**`InterviewState`** is used by `interview_analyst`.

| Key | Type | When written again | Contents |
| --- | --- | --- | --- |
| `analyst` | `Analyst` | Replaced | Who is asking the questions |
| `messages` | list of messages | Appended | The conversation |
| `max_turns` | `int` | Replaced | Expert answers before the interview ends |
| `context` | `list` | Appended | Search results from every turn |
| `interview` | `str` | Replaced | The transcript as text |
| `sections` | `list` | Replaced | The one section this interview wrote |

### Structured outputs

These Pydantic models in [`schemas.py`](src/deep_research_agent/schemas.py) define what the model must return where the code depends on its answer.

| Model | Fields | Used for |
| --- | --- | --- |
| `Analyst` | `name`, `affiliation`, `role`, `description` | One persona |
| `Perspectives` | `analysts` | The proposed team |
| `FeedbackResponse` | `decision`: `approve` or `revise` | Understanding your reply |
| `SearchQuery` | `search_query` | Each web search |

## Development

### Project structure

```text
.
├── langgraph.json           Graphs registered with the server
├── pyproject.toml           Dependencies and build settings
├── uv.lock                  Exact dependency versions
└── src/deep_research_agent/
    ├── graphs/              Graph wiring only
    │   ├── analysts.py          create_analysts
    │   ├── interview.py         interview_analyst
    │   └── research.py          research_agent
    ├── nodes/               The work done at each step
    │   ├── analysts.py          Create analysts, ask for approval
    │   ├── interview.py         Question, search, answer, write section
    │   └── report.py            Write and assemble the report
    ├── prompts/             Prompt text, split the same way as nodes/
    ├── llm.py               Model setup
    ├── routing.py           Conditional edges and parallel fan-out
    ├── schemas.py           Pydantic models for structured output
    └── state.py             State for each graph
```

### How the modules depend on each other

Imports go in one direction, so you can change a prompt or a node without touching the graph wiring.

```mermaid
flowchart LR
    graphs[graphs/] --> nodes[nodes/]
    graphs --> routing[routing.py]
    graphs --> state[state.py]
    nodes --> prompts[prompts/]
    nodes --> llm[llm.py]
    nodes --> state
    nodes --> schemas[schemas.py]
    routing --> state
    state --> schemas

    classDef top fill:#dcfce7,stroke:#16a34a,color:#0f172a
    classDef mid fill:#dbeafe,stroke:#2563eb,color:#0f172a
    classDef base fill:#f1f5f9,stroke:#64748b,color:#0f172a
    class graphs top
    class nodes,routing mid
    class prompts,llm,state,schemas base
```

### Adding a step

1. Write the prompt in `prompts/` and the node function in `nodes/`. A node takes the state and returns only the keys it changes.
2. Add any new state key in `state.py`. If parallel steps write to it, give it a reducer such as `Annotated[list, add]`; otherwise LangGraph raises `InvalidUpdateError`.
3. Connect the node in `graphs/`.
4. Run `uv run langgraph dev` and check the new step in Studio. The server reloads when you save.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `ModuleNotFoundError: deep_research_agent` | Run `uv sync`, and start commands with `uv run` |
| Error about a missing OpenAI or Tavily key | Check that `.env` is in the project root and has both keys, then restart |
| The run stops after creating analysts | It is waiting for your approval. Reply `continue` |
| Resuming from Python fails or starts over | Compile with a checkpointer, and use the same `thread_id` for every call |
| New analysts ignore an earlier request | Only your latest reply is used. Put everything you want in one reply |
| Studio can't reach the server | Safari and Brave can block local servers. Use Chrome, or run `uv run langgraph dev --tunnel` |
| `403 Forbidden` from LangSmith | The key was rejected. Create a new one, update `.env` and restart |
| Port 2024 is already in use | Run `uv run langgraph dev --port 2025`, and use that port in requests |

## Limitations

- **Check citations before relying on them.** The model numbers and merges the sources, so it can make mistakes.
- **Web search is the only built-in source.** The agent sees the content Tavily returns, not full web pages or private documents.
- **`max_analysts` is an instruction to the model.** The code doesn't enforce it.
- **Failed calls stop the run.** The graphs add no retry policy of their own, so you may need to [continue after a failure](#python).
- **There is no automated test suite yet.**
- **`langgraph dev` is a development server.** Don't use it to host the agent in production.

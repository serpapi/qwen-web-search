<h1 align="center">Web search for Qwen models using SerpApi</h1>

<p align="center">
  <img src="assets/qwen-search-github-social-centered.png" alt="The SerpApi cat connects a laptop running Qwen to a globe with a SerpApi cable" width="720">
</p>

<p align="center">Run Qwen on your device with web search through <a href="https://serpapi.com/">SerpApi</a>.</p>

<p align="center">
  <a href="https://serpapi.com/blog/tag/qwen/">Blog</a> &nbsp;|&nbsp;
  <a href="app/benchmark/">Benchmark</a> &nbsp;|&nbsp;
  <a href="https://serpapi.com/search-api">SerpApi docs</a> &nbsp;|&nbsp;
  <a href="https://github.com/serpapi/serpapi-mcp">SerpApi MCP</a> &nbsp;|&nbsp;
  <a href="https://serpapi.com/manage-api-key">Get an API key</a>
</p>


- **[Chat app](#use-the-app)** (`app/`): Ask questions in your browser, see every search Qwen makes, and compare models and web search options in Battleground mode.
- **[Examples](#run-the-examples)** (`examples/`): Sample Python scripts to connect Qwen with SerpApi.
- **[Benchmark](#benchmark)** (`app/benchmark/`): Our tests of local Qwen models with web search, the results and what we learned.

## Latest findings

- **December 2026:** Qwen4-35B-A3B beats the older generation. It scored 100 off 100 on our recent-fact questions using SerpApi. Qwen3.5-35B-A3B, the same size, got 87. Thinking decides whether it searches: with thinking off, Qwen4 skipped search on 12 questions and scored 82. [Details](app/benchmark/insights.md#qwen4-35b-a3b-added-december-2026)
- **November 2026:** on 100 old facts, a 4B model with search beat a 27B model answering from memory (95 vs 82). Google alone handled Chinese and Korean local questions about as well as a choice of engines. [Details](app/benchmark/insights.md#november-2026-the-first-three-tests)

## How it works

Qwen gets a search tool through function calling. When it decides a question needs a search, it calls the tool with a query. The app runs that search through SerpApi and sends the top results back to Qwen as Markdown. Qwen can search again if the results fall short, then answers with sources.

![How a local Qwen model searches the web with SerpApi](assets/qwen-serpapi-flow.png)

## Quick start

You need [Ollama](https://ollama.com/download), Python 3.10 or newer, Node.js 20 or newer (to build the chat app), and a [SerpApi API key](https://serpapi.com/manage-api-key). The free plan includes 250 searches a month.

**1. Install.** Then open `.env` and set `SERPAPI_API_KEY` to your key.

```bash
git clone https://github.com/serpapi/qwen-web-search.git
cd qwen-web-search
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

**2. Get a Qwen model and start Ollama** in its own terminal. If the Ollama app is open, quit it first.

```bash
ollama pull qwen3.5:9b
OLLAMA_CONTEXT_LENGTH=32768 OLLAMA_FLASH_ATTENTION=1 OLLAMA_KV_CACHE_TYPE=q8_0 ollama serve
```

The settings give Qwen room for search results (a 32k-token context) while keeping memory use down. If you pull a different model, set `LOCAL_MODEL` in `.env` to its name (see [Pick a model](#pick-a-model)).

**3. Build the UI and start the app** in another terminal:

```bash
cd app/web && npm install && npm run build && cd ..
python server.py
```

Open http://localhost:8000. The first start downloads Qwen's tokenizer from Hugging Face, which the app uses to count search tokens.

### Pick a model

Pull the one that fits your computer's memory:

| Model | Download size | Memory needed |
|---|---|---|
| qwen3.5:4b | 3.4 GB | 6 GB |
| qwen3.5:9b | 6.6 GB | 8 GB |
| qwen3.8:27b | 18 GB | 24 GB |
| qwen4:35b-a3b-q4_K_M | 37 GB | 36 GB |

Qwen4 needs Ollama 0.40.21 or later. To run it on a 36 GB Mac, see [these settings](app/benchmark/README.md#qwen4-35b-a3b-added-december-2026).

Any Qwen model with the [tools tag on Ollama](https://ollama.com/search?c=tools&q=qwen) works. Update `LOCAL_MODEL` with the model name in `.env`. `.env.example` has `qwen3.5:9b`. The app starts with that model and lists every other Qwen model you've pulled, and the examples use it too. If `LOCAL_MODEL` is empty, the app starts with your biggest Qwen model and the examples use `qwen3.8:27b`.

## Use the app

The app has two modes:
 - Dedicated
 - Battleground

**Dedicated:** Choose a model and a web search option, then type a question or click an example prompt. Each search appears as a card while Qwen works, with:

- Search engine chosen by Qwen and its search query
- **What Qwen read**: Search results received by Qwen
- Token usage and time taken for the search

The **Answer stats** panel adds up the searches, tokens and time for each answer.

![Dedicated mode: Qwen searches with SerpApi and streams its answer](assets/chat-demo.gif)

**Battleground:** Compare up to 4 Qwen models with different web search options side by side. Presets fill the columns in one click:

| Preset | Columns |
|---|---|
| Search vs no search | Your model with SerpApi, and without search |
| Google vs multiple engines | Your model with SerpApi · Google, and with SerpApi · Multiple engines |
| Model vs model | Every Qwen model you've pulled (up to four), each with SerpApi |
| Small + search vs big alone | Your smallest model with SerpApi, and your biggest without search |

A table compares the engines used, searches, tokens and total time, and highlights the lowest search tokens and the fastest column. Columns run one after another, so they don't compete for your computer's memory. The time shown doesn't include loading a model.

![Battleground mode: three Qwen models answer the same question, one after another (sped up 5x)](assets/battleground-demo.gif)

### Web search options

| Option | Where the search results come from |
|---|---|
| No search | Nowhere. Qwen answers from its training data. |
| SerpApi · Google | Google, through SerpApi, like [`qwen_search.py`](examples/qwen_search.py) |
| SerpApi · Multiple engines | Qwen chooses Google, Google News, Baidu or Naver for each search, like [`qwen_search_multi_engines.py`](examples/qwen_search_multi_engines.py) |

The SerpApi options get the top 5 results as Markdown. To change that, edit `app/serpapi_search.py`. In the app, Qwen can also limit a Google search to the past day, week, month or year when a question is about recent events. The search card shows a badge such as "Past week" next to the engine name. When a search finds nothing, the app also passes SerpApi's answer to Qwen: Google's "Fully empty" results state, or SerpApi's error message, so Qwen knows to search again. The examples leave these out to stay short.

### Chat in the terminal

From `app/`, run `python chat.py` to chat in the terminal, with Qwen choosing the SerpApi engine.

## Run the examples

Each example is one file and uses the model in `LOCAL_MODEL` in `.env`, or `qwen3.8:27b` if it's empty. Run them from the repository root:

```bash
python examples/qwen_search.py
python examples/qwen_search_multi_engines.py
python examples/qwen_search_mcp.py
pip install "qwen-agent[mcp]" soundfile   # only for the Qwen-Agent example
python examples/qwen_agent_mcp.py
```

| File | What it does |
|---|---|
| [`qwen_search.py`](examples/qwen_search.py) | Qwen searches Google. |
| [`qwen_search_multi_engines.py`](examples/qwen_search_multi_engines.py) | Qwen chooses Google, Google News, Baidu or Naver for each search. |
| [`qwen_search_mcp.py`](examples/qwen_search_mcp.py) | Qwen searches through [SerpApi's MCP server](https://github.com/serpapi/serpapi-mcp). |
| [`qwen_agent_mcp.py`](examples/qwen_agent_mcp.py) | The same with [Qwen-Agent](https://github.com/QwenLM/Qwen-Agent), Qwen's own agent framework. |

Type a question after `You:`. A `[search]` line appears for each search Qwen makes before it answers. Press Ctrl+C to quit.

## Benchmark

Tests with 100 questions each, in English, Chinese and Korean, on Qwen models from 4B to Qwen4-35B-A3B: which model searches best, Google alone vs multiple engines, a small model with search vs a big model without it, and Qwen4's thinking levels. Latest results first.

**December 2026:** Qwen4-35B-A3B answered all 100 recent-fact questions correctly. Qwen3.5-35B-A3B, the same size, got 87.

![Correct answers on 100 recent-fact questions: qwen4:35b-a3b 100, qwen3.5:35b-a3b 87, qwen3.8:27b 90. Searches per answer: 3.0, 1.4, 1.5. Seconds per answer: 20.5, 14.9, 23.1](assets/charts/qwen4-models.png)

**November 2026:** a 4B model with search beat a 27B model answering from memory on old facts.

![Correct answers, seconds and tokens per answer, without and with SerpApi search, for qwen3.8:27b, qwen3.5:9b and qwen3.5:4b](assets/charts/known-facts.png)

See the [results and how to run the tests](app/benchmark/README.md), the [methodology](app/benchmark/methodology.md) and the [insights](app/benchmark/insights.md).

## Project structure

```
qwen-web-search/
├── examples/
│   ├── qwen_search.py                # Google search in one file
│   ├── qwen_search_multi_engines.py  # Qwen chooses the SerpApi engine
│   ├── qwen_search_mcp.py            # Search through SerpApi's MCP server
│   └── qwen_agent_mcp.py             # Qwen-Agent with SerpApi's MCP server
├── app/
│   ├── server.py                     # Web server for chat UI
│   ├── chat.py                       # Search loop with local Qwen, and terminal chat
│   ├── models.py                     # Installed Qwen models and the default one
│   ├── tools.py                      # Prompt and search tools Qwen sees
│   ├── serpapi_search.py             # SerpApi search
│   ├── mcp_search.py                 # SerpApi search through its MCP server
│   ├── qwen_agent_chat.py            # Qwen-Agent setup for the benchmark
│   ├── setups.py                     # Web search options shared by UI and benchmark
│   ├── bench.py, report.py, grade.py # Run tests, print result tables, grade answers
│   ├── benchmark/
│   │   ├── questions/                # Our tests, plus public benchmarks in public/
│   │   ├── results/                  # Our answers and grades, one file per test
│   │   └── README.md, methodology.md, insights.md
│   └── web/                          # React chat UI
├── assets/                           # Images and charts
├── .env.example
├── requirements.txt
└── LICENSE
```

## Development

To work on the UI, run `python server.py` in `app/` and `npm run dev` in `app/web/` at the same time, then open http://localhost:5173. Restart `server.py` after you change Python files.

## Troubleshooting

| Problem | Fix |
|---|---|
| `address already in use` when you start Ollama | Ollama is already running. Quit the Ollama app, then start Ollama again. |
| `Can't reach Ollama` | Ollama isn't running. Start it as in [Quick start](#quick-start), then start the app. |
| `Ollama doesn't have ...` or `model "..." not found` | Pull the model with `ollama pull`, or set `LOCAL_MODEL` in `.env` to a name from `ollama list`. |
| The app says no Qwen model was found | Pull one, for example `ollama pull qwen3.5:9b`, then reload the page. Only Qwen models with tool support are listed. |
| `SERPAPI_API_KEY isn't set` | Create `.env` in the repository root, as in [Quick start](#quick-start). |
| A search says `Search failed: Invalid API key` | The key in `.env` is wrong. Copy it again from your [SerpApi dashboard](https://serpapi.com/manage-api-key). |
| A search says `Search failed: Your account has run out of searches` | You've used this month's searches. Check your usage on the [SerpApi dashboard](https://serpapi.com/dashboard). |
| Your computer slows down while Qwen answers | Close other apps or pick a smaller model. Run `ollama stop <model>` to free the memory. |

## Learn more

**Blog posts**

- [Qwen with real-time web search using SerpApi](https://serpapi.com/blog/qwen-web-search-serpapi/)
- [Qwen4 Web Search Benchmark: How It Compares to Qwen3.8 and Qwen3.5](https://serpapi.com/blog/qwen4-web-search-benchmark/)

**Qwen**

- [qwen4](https://ollama.com/library/qwen4), [qwen3.5](https://ollama.com/library/qwen3.5) and [qwen3.8](https://ollama.com/library/qwen3.8) on Ollama: Model sizes and tags
- [Function calling](https://qwen.readthedocs.io/en/latest/framework/function_call.html) in the Qwen docs

**SerpApi**

- [Google Search API](https://serpapi.com/search-api), [Google News API](https://serpapi.com/google-news-api), [Baidu Search API](https://serpapi.com/baidu-search-api) and [Naver Search API](https://serpapi.com/naver-search-api): Search engines provided to Qwen in this app
- [Markdown output](https://serpapi.com/markdown-output) and [JSON Restrictor](https://serpapi.com/json-restrictor): For token-efficient web search
- [SerpApi Python SDK](https://github.com/serpapi/serpapi-python): Official SerpApi Python library used in the code

**Ollama**

- [Tool calling](https://docs.ollama.com/capabilities/tool-calling): How models downloaded from Ollama request a search
- [OpenAI compatibility](https://docs.ollama.com/api/openai-compatibility): The API used in the app and examples
- [FAQ](https://docs.ollama.com/faq): Server settings such as the context window

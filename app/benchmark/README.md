# Benchmark

Tests that check how well local Qwen models answer with web search, from qwen3.5:4b to qwen4:35b-a3b. Each test has 100 questions in English, Chinese and Korean, and you can run it on the models you have.

| Path | What it holds |
|---|---|
| [`questions/`](questions/) | The 100 questions of each test |
| [`results/`](results/) | Our answers and their grades, one file per test |
| [`methodology.md`](methodology.md) | How we built the questions, ran the tests and graded the answers |
| [`insights.md`](insights.md) | What we learned |
| `runs.jsonl` | Your own runs, written by `bench.py` (not in git) |

## Results

Latest results first.

### Qwen4-35B-A3B (December 2026)

We ran `models` and `known_facts` on qwen4:35b-a3b on 4 December 2026, the day after its release, next to qwen3.5:35b-a3b: the same size (35B parameters, 3B active per token), one generation older. Both ran on the same day, Mac and Ollama version (0.40.21), with the same prompt and SerpApi tool as in November. A same-day rerun of qwen3.8:27b scored 90 again, so the November results still compare. Details are in [insights](insights.md#qwen4-35b-a3b-added-december-2026).

![Correct answers on 100 recent-fact questions: qwen4:35b-a3b 100, qwen3.5:35b-a3b 87, qwen3.8:27b 90. Searches per answer: 3.0, 1.4, 1.5. Seconds per answer: 20.5, 14.9, 23.1](../../assets/charts/qwen4-models.png)

| Recent facts (`models`), same day | Correct answers | Answer was in its search results | Searches per answer | Seconds per answer |
|---|---|---|---|---|
| qwen4:35b-a3b | **100** | **95 of 100** | 3.0 | 20.5 s |
| qwen3.5:35b-a3b | 87 | 85 of 100 | 1.4 | **14.9 s** |
| qwen3.8:27b | 90 | 88 of 98 | 1.5 | 23.1 s |

- Qwen4 got every question right, in English, Chinese and Korean. It searched on every question, about two searches at a time, and picked Baidu and Naver for some Chinese and Korean ones, so SerpApi's results held the answer 95 times out of 100.
- At the same size, Qwen3.5-35B searched half as often and missed 13 (13 questions only Qwen4 got right, none the other way). It was faster because it searched less, yet Qwen4 generated fewer tokens per answer (645 vs 901).
- Search took almost half of Qwen4's answer time (3.3 seconds per search), against 12-25% for the older models.

![Qwen4 on 100 old facts, without and with SerpApi search: correct answers 89 and 100, seconds per answer 15.3 and 11.8, tokens generated per answer 753 and 401](../../assets/charts/qwen4-search.png)

- On old facts, search took Qwen4 from 89 to 100 correct answers and made it faster (11.8 s instead of 15.3 s). It searched only when it needed to, on 77 of the 100.

![Qwen4's thinking levels on the 100 recent-fact questions with SerpApi search: correct answers off 82, low 99, high (default) 100; seconds per answer 10.6, 18.0, 20.5; tokens generated per answer 263, 587, 645](../../assets/charts/qwen4-thinking.png)

- Thinking is what makes Qwen4 search. With thinking off, it skipped search on 12 questions and scored 82. At low it searched on every question and scored 99, slightly faster than the default. We didn't test xhigh, because the default already scored 100.

**Running Qwen4 on a 36 GB Mac.** With Ollama's defaults, the Mac kept swapping. These settings fixed it without changing the answers: pull the explicit `qwen4:35b-a3b-q4_K_M` tag (on our Mac, the plain `qwen3.5:35b-a3b` tag gave a different, MLX build), set `PARAMETER use_mmap true` so its 13 GB n-gram table is read from the SSD instead of filling memory, and start Ollama with `LLAMA_ARG_CACHE_RAM=0`, which turns off llama-server's prompt cache of up to 8 GB. See [methodology](methodology.md).

### November 2026: the first three tests

We ran the tests in November 2026 on a MacBook Pro with 36 GB of memory, using qwen3.5:4b, qwen3.5:9b and qwen3.8:27b on Ollama. Each question was asked once. The answers were graded with a text match, then checked by an AI review.

#### Which model searches best? (test name: `models`)

All 100 questions are about events in 2026, so the models have to search.

![Correct answers and seconds per answer: qwen3.8:27b 90 in 36.9 s, qwen3.5:9b 73 in 18.5 s, qwen3.5:4b 67 in 21.9 s](../../assets/charts/models.png)

| Metric | qwen3.8:27b | qwen3.5:9b | qwen3.5:4b |
|---|---|---|---|
| Correct answers | **90** | 73 | 67 |
| Time per answer | 36.9 s | 18.5 s | 21.9 s |

- The 27B model wrote sharper queries and searched again when the first results fell short. The gap was largest on questions that combine two facts: 16 of 18, against 12 and 6.
- When the 27B model was wrong, it had usually trusted its memory instead of searching.

#### Google only vs multiple search engines (test name: `engines`)

100 local and recent questions, mostly in Chinese and Korean, on qwen3.8:27b.

![Google only: 93 correct in 32.5 s per answer. Google, Google News, Baidu or Naver: 95 correct in 39.5 s per answer](../../assets/charts/engines.png)

| Category | Google only | Google, Google News, Baidu or Naver |
|---|---|---|
| Correct answers | 93 | 95 |
| Time per answer | **32.5 s** | 39.5 s |

- Google covers regional questions well. The other engines helped on very fresh or very local facts, but made answers slower.

#### Small model with search vs big model without (test name: `known_facts`)

100 old, stable facts that the models could know from training.

![Correct answers, seconds and tokens per answer, without and with SerpApi search, for qwen3.8:27b, qwen3.5:9b and qwen3.5:4b](../../assets/charts/known-facts.png)

| Model | Without search | With search |
|---|---|---|
| qwen3.8:27b | 82 | 91 |
| qwen3.5:9b | 75 | **97** |
| qwen3.5:4b | 66 | 95 |

- A small model with search beat the big model answering from memory.
- It was also faster. Without search, the small models spent about a minute per answer trying to remember. With search, they answered in about 8 seconds.

## Run the tests

From `app/`:

```bash
python bench.py models                        # every Qwen model you've pulled, biggest first
python bench.py models qwen3.5:9b qwen3.5:4b  # only the models you name
python bench.py engines                       # Google only and multiple engines, on your biggest model
python bench.py known_facts                   # without and with search, on every model
python bench.py effort qwen4:35b-a3b-q4_K_M   # Qwen4 with thinking off and low, on the models questions
python bench.py models_rerun qwen3.8:27b     # the models questions again, to compare with an earlier run
python report.py models                       # tables for one test, from your runs
python report.py models benchmark/results/models.jsonl  # the same tables from our results
```

Before you start:

- **Searches.** Our runs on three models used about 610 SerpApi searches for `models`, 470 for `engines` and 220 for `known_facts`. The December runs (Qwen4, Qwen3.5-35B and the 27b rerun) used about 1,200 more. The free plan has 250 a month, so try one model first.
- **Time.** A full test takes hours. Keep the computer awake: on a Mac, plug it in, keep the lid open and run `caffeinate -s python bench.py models`.
- **Memory.** The biggest model needs most of your memory, so quit other apps while it runs.
- **Stopping.** If a run stops, run the same command again. It skips the answers it already has in `runs.jsonl`.

## Read the results

`python report.py <test>` prints Markdown tables. They show correct answers per model and setup, broken down by language, topic and difficulty, and one row per question. They also show which engines Qwen chose.

An answer counts as correct when it contains one of the question's accepted answers. That's a quick first pass: it misses correct answers written differently and passes some wrong ones. So check the answers yourself or with an AI review, as we did. Each question's `review` note says what to look out for. To record your verdict, set `correct` in `runs.jsonl` to `true`, `false` or `"partial"`.

## The questions

| File | Test |
|---|---|
| [`models.yaml`](questions/models.yaml) | 60 English, 20 Chinese and 20 Korean questions about 2026 events, including questions that combine two facts and questions with a false premise |
| [`engines.yaml`](questions/engines.yaml) | 40 Chinese and 40 Korean local questions (a county's new mayor, a city's metro line), plus 20 English questions |
| [`known_facts.yaml`](questions/known_facts.yaml) | 60 English, 20 Chinese and 20 Korean facts that haven't changed in years, from easy to obscure |

Each question has the expected answer, the strings used for grading and the source it was checked against. We verified the answers in November 2026. Some change quickly, such as the latest Next.js version, so check them before you run and update `accept` if needed.

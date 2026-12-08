# PPL Study Buddy

A study chatbot for COMP 4400 (Principles of Programming Languages) that runs entirely on a laptop with [Ollama](https://ollama.com) and the Qwen 2.5 models. No GPU and no cloud API.

**Rayan Chami · COMP 4400 bonus project · December 2026** · [One-page report](report.pdf)

It remembers the conversation, routes every message with a JSON schema so that Python (not the model) decides what happens next, answers from my own course notes with RAG, calls Python tools in an agent loop, and measures how model parameters change speed and memory.

## How it works

```
student message ──> Router (model fills a Pydantic schema via format=)
                       │
                       ├─ concept / logistics ──> RAG over docs/*.md (top 3 of 26 chunks)
                       ├─ calculation ─────────> tool agent (search_course_notes, days_between, calculator)
                       ├─ quiz ────────────────> Quiz object, graded by plain Python
                       └─ off-topic ───────────> refusal, no second model call
```

| File | What it shows |
|---|---|
| `demo1_multiturn.py` | Multi-turn memory, the same question with no history, prompt growth per turn, history trimming |
| `demo2_schema.py` | `format=<pydantic schema>` router that picks the code path, quiz graded by Python, JSON reliability with vs. without a schema |
| `demo3_rag.py` | `nomic-embed-text` embeddings + cosine search over `docs/*.md`, answers with vs. without RAG |
| `demo4_agent.py` | Tool calling with three Python tools, an agent loop, tool-call reliability by model size |
| `demo5_parameters.py` | Model size vs. tokens/s and memory, `temperature` vs. answer variety, `num_ctx` vs. memory |
| `chat.py` | The interactive chatbot that combines all of the above |
| `run_all.py` | Runs every demo and saves screenshots and logs to `outputs/` |
| `docs/` | My course notes used for RAG |

## Run it

1. Install Python 3.10+ and [Ollama](https://ollama.com/download), and make sure Ollama is running.
2. **Windows:** double-click `setup_and_run.bat`. **Mac/Linux:**
   ```
   pip install -r requirements.txt
   ollama pull qwen2.5:3b && ollama pull qwen2.5:1.5b && ollama pull qwen2.5:0.5b && ollama pull nomic-embed-text
   python run_all.py        # all five demos, or e.g. python run_all.py demo3 demo4
   python chat.py           # interactive chatbot (/reset, /temp 0.9, /stats, /quit)
   ```
Models can be changed with the environment variables `CHAT_MODEL`, `BENCH_MODELS` and `EMBED_MODEL`.

## Results from my run

Windows 11 laptop, Intel CPU, no GPU, Ollama 0.40.21. All five demos took 4 min 15 s. Raw logs are in [`outputs/`](outputs).

| Experiment | Result |
|---|---|
| qwen2.5 0.5b vs. 3b | 71.9 vs. 17.7 tokens/s; 0.46 vs. 2.09 GB memory |
| `num_ctx` 2,048 → 32,768 | Reserved memory 2.09 → 3.38 GB |
| Five-turn conversation | Prompt grew from 72 to 520 tokens |
| "How much is the bonus worth?" | Without RAG: "20–30%" (wrong). With RAG: "4%, Monday December 7" (correct) |
| RAG cost | Search about 40 ms vs. 6.7–11 s to generate; prompts 5–7× longer |
| Valid router JSON from 0.5b (8 tries) | 3/8 with "reply in JSON" in the prompt, 5/8 with the schema (3b: 8/8 both ways) |
| Temperature 0 / 0.8 / 1.5 (5 tries) | 2 / 5 / 5 distinct answers |

![Model size and num_ctx benchmark](outputs/benchmark.png)

## What went wrong (and what I learned)

- **The agent's planning failed.** It never called `search_course_notes`. It guessed the presentation date (Dec 8) and answered "4 days" instead of 5, then invented a 10% bonus and answered 85.8% instead of 82%. Every model size called a tool correctly on a direct question (3/3), so the weakness is planning, not the tool format. Fix: have the code look up course facts before any math.
- **The router was wrong at confidence 1.00.** "When is the bonus presentation?" was sent to the quiz path. Self-reported confidence is not a safety check; few-shot examples are the next fix.
- **A schema is not a guarantee.** Even with `format=` set, Pydantic still rejected 3 of 8 outputs from the 0.5b model, so the code validates everything.
- **My memory test was flawed.** With no history the bot still named the course, because the system prompt mentions it. A real test needs a fact that only the conversation contains.

## Screenshots

Saved automatically from the terminal output of the real run.

**Demo 1: multi-turn conversation**
![Demo 1](outputs/screenshots/demo1_multiturn.png)

**Demo 2: schemas control the flow**
![Demo 2](outputs/screenshots/demo2_schema.png)

**Demo 3: RAG over course notes**
![Demo 3](outputs/screenshots/demo3_rag.png)

**Demo 4: tool-calling agent**
![Demo 4](outputs/screenshots/demo4_agent.png)

**Demo 5: parameters vs. compute**
![Demo 5](outputs/screenshots/demo5_parameters.png)

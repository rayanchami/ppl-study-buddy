# PPL Study Buddy

A study chatbot for programming languages concepts (COMP 4400, Principles of Programming Languages) that runs entirely on a laptop with [Ollama](https://ollama.com) and the Qwen 2.5 models. No GPU and no cloud API.

**Rayan Chami · COMP 4400 bonus project · December 2026** · [One-page report](report.pdf)

It remembers the conversation, routes every message with a JSON schema so that Python (not the model) decides what happens next, answers from my own course notes with RAG, calls Python tools in an agent loop, and measures how model parameters change speed and memory.

## How it works

```
student message ──> Router (model fills a Pydantic schema via format=)
                       │
                       ├─ concept / code ──────> RAG over docs/*.md (top 3 of 30 chunks)
                       ├─ calculation ─────────> tool agent (search_course_notes, church_numeral, calculator)
                       ├─ quiz ────────────────> Quiz object, graded by plain Python
                       └─ off-topic ───────────> refusal, no second model call
```

| File | What it shows |
|---|---|
| `demo1_multiturn.py` | Multi-turn memory, the same question with no history, prompt growth per turn, history trimming |
| `demo2_schema.py` | `format=<pydantic schema>` router that picks the code path, quiz graded by Python, JSON reliability with vs. without a schema |
| `demo3_rag.py` | `nomic-embed-text` embeddings + cosine search over `docs/*.md`, answers with vs. without RAG |
| `demo4_agent.py` | Tool calling with three Python tools (notes search, Church numerals, calculator), an agent loop, tool-call reliability by model size |
| `demo5_parameters.py` | Model size vs. tokens/s and memory, `temperature` vs. answer variety, `num_ctx` vs. memory |
| `chat.py` | The interactive chatbot that combines all of the above |
| `run_all.py` | Runs every demo and saves screenshots and logs to `outputs/` |
| `docs/` | My course notes used for RAG: scoping, parameter passing, lambda calculus, syntax and semantics, types |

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

Windows 11 laptop, Intel CPU, no GPU, Ollama 0.40.21. All five demos took 6 min 11 s. Raw logs are in [`outputs/`](outputs).

| Experiment | Result |
|---|---|
| qwen2.5 0.5b vs. 3b | 64.2 vs. 16.0 tokens/s; 0.46 vs. 2.09 GB memory |
| `num_ctx` 2,048 → 32,768 | Reserved memory 2.09 → 3.38 GB |
| Five-turn conversation | Prompt grew from 75 to 1,190 tokens; my name was recalled only with the history |
| Practice exercise PP-3 (pass-by-reference vs. by-name) | Without RAG: mixed up pass-by-name and pass-by-value. With RAG: exact values (a = [20, 20, 30] and [10, 40, 30]) |
| RAG cost | Search 43–90 ms vs. 10–20 s to generate; prompts about 7× longer; right note ranked first 3/3 |
| Router (6 messages) | 6/6 routed correctly, confidence ~1.00 every time |
| Valid router JSON from 0.5b (8 tries) | 4/8 with "reply in JSON" in the prompt, 5/8 with the schema (3b: 8/8 both ways) |
| Temperature 0 / 0.8 / 1.5 (5 tries) | 2 / 5 / 5 distinct answers |

![Model size and num_ctx benchmark](outputs/benchmark.png)

## What went wrong (and what I learned)

- **The agent stopped one step short.** Asked for the sum of the array after exercise PP-3 under pass-by-name, it searched the notes and found a = [10, 40, 30], then answered with the array and never called the calculator (the answer is 80). Every model size called a tool correctly on a direct question (3/3), so the weakness is deciding when it is done. Fix: have the code check that the final answer actually answers the question.
- **Fluent but wrong.** Without notes, the 3b model taught static scoping backwards and claimed an example would raise a NameError when it can't. With grammar G2 retrieved, it gave the correct parses but called subtraction a "unary minus". RAG fixes facts it can copy, not the reasoning around them.
- **Confidence is not a signal.** The router was right 6/6 but reported ~1.00 confidence every time, so the number can't be used to catch mistakes.
- **A schema is not a guarantee.** Even with `format=` set, 3 of 8 outputs from the 0.5b model failed validation, and a valid quiz question still lost its λ symbol inside the JSON text.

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

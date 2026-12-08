"""Demo 5: change parameters and measure the effect on compute and behaviour.

(a) Model size  -> speed (tokens/s), load time, memory, answer quality on one question.
(b) temperature -> how many DIFFERENT answers we get for the same prompt.
(c) num_ctx     -> memory Ollama reserves for the model (from `ollama ps`).
Writes outputs/benchmark.json and a chart outputs/benchmark.png.
"""
import time

import ollama
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rich.table import Table
from rich.markup import escape

from common import CHAT_MODEL, SMALL_MODELS, OUT_DIR, new_console, save_screenshot, stats, save_json

QUESTION = ("In one or two sentences: under pass-by-reference, what does swap(a, b) do to the "
            "caller's variables a and b?")
RUNS = 3


def unload_all():
    for m in ollama.ps().models:
        ollama.generate(model=m.model, prompt="", keep_alive=0)
    time.sleep(1)


def memory_gb(model: str) -> float:
    for m in ollama.ps().models:
        if m.model.startswith(model.split(":")[0]) and m.model.endswith(model.split(":")[-1]):
            return round(m.size / 1e9, 2)
    return 0.0


def bench_model(model: str) -> dict:
    unload_all()
    first = ollama.chat(model=model, messages=[{"role": "user", "content": QUESTION}],
                        options={"temperature": 0, "num_predict": 120, "num_ctx": 2048})
    cold = stats(first)
    runs = []
    for _ in range(RUNS):
        r = ollama.chat(model=model, messages=[{"role": "user", "content": QUESTION}],
                        options={"temperature": 0, "num_predict": 120, "num_ctx": 2048})
        runs.append(stats(r))
    avg = lambda k: round(sum(x[k] for x in runs) / len(runs), 2)
    return {"model": model, "load_s": cold["load_s"], "tokens_per_s": avg("tokens_per_s"),
            "total_s": avg("total_s"), "memory_gb": memory_gb(model),
            "answer": first.message.content.strip()}


def temperature_test(model: str, temps=(0.0, 0.8, 1.5), n=5) -> list[dict]:
    prompt = "Give a one-sentence analogy that explains what a closure is."
    out = []
    for t in temps:
        answers = []
        for i in range(n):
            r = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}],
                            options={"temperature": t, "num_predict": 60, "seed": i})
            answers.append(r.message.content.strip())
        out.append({"temperature": t, "distinct": len(set(answers)), "n": n, "sample": answers[-1]})
    return out


def num_ctx_test(model: str, sizes=(2048, 8192, 32768)) -> list[dict]:
    out = []
    for c in sizes:
        unload_all()
        ollama.chat(model=model, messages=[{"role": "user", "content": "hi"}],
                    options={"num_ctx": c, "num_predict": 5})
        out.append({"num_ctx": c, "memory_gb": memory_gb(model)})
    return out


def chart(models: list[dict], ctx: list[dict]):
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    names = [m["model"].replace("qwen2.5:", "") for m in models]
    axes[0].bar(names, [m["tokens_per_s"] for m in models], color="#2a6f97")
    axes[0].set_title("Generation speed (tokens/s)")
    axes[1].bar(names, [m["memory_gb"] for m in models], color="#61a5c2")
    axes[1].set_title("Memory when loaded (GB)")
    axes[2].plot([c["num_ctx"] for c in ctx], [c["memory_gb"] for c in ctx], marker="o", color="#c75146")
    axes[2].set_xscale("log", base=2)
    axes[2].set_title(f"num_ctx vs memory ({CHAT_MODEL})")
    axes[2].set_xlabel("num_ctx (tokens)")
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("qwen2.5 model size: 0.5b / 1.5b / 3b", fontsize=10, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "benchmark.png", dpi=160)


def main():
    con = new_console()
    con.rule("[bold]Demo 5 - Parameters vs compute and behaviour[/bold]")

    models = [bench_model(m) for m in SMALL_MODELS]
    t = Table(title=f"(a) Model size, same question, temperature 0, avg of {RUNS} warm runs")
    for col in ("model", "load s (cold)", "tok/s", "total s", "memory GB", "answer"):
        t.add_column(col, overflow="fold")
    for m in models:
        t.add_row(m["model"], str(m["load_s"]), str(m["tokens_per_s"]), str(m["total_s"]),
                  str(m["memory_gb"]), escape(m["answer"][:150]))
    con.print(t)

    temps = temperature_test(CHAT_MODEL)
    t = Table(title=f"(b) temperature: distinct answers out of 5 ({CHAT_MODEL})")
    for col in ("temperature", "distinct answers", "example"):
        t.add_column(col, overflow="fold")
    for r in temps:
        t.add_row(str(r["temperature"]), f"{r['distinct']}/{r['n']}", escape(r["sample"][:120]))
    con.print(t)

    ctx = num_ctx_test(CHAT_MODEL)
    t = Table(title=f"(c) num_ctx vs memory reserved ({CHAT_MODEL})")
    t.add_column("num_ctx", justify="right"); t.add_column("memory GB", justify="right")
    for r in ctx:
        t.add_row(str(r["num_ctx"]), str(r["memory_gb"]))
    con.print(t)

    chart(models, ctx)
    save_json("benchmark", {"models": models, "temperature": temps, "num_ctx": ctx})
    save_screenshot(con, "demo5_parameters", "demo5_parameters.py")


if __name__ == "__main__":
    main()

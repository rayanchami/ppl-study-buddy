"""Shared settings and helpers for the PPL Study Buddy chatbot."""
import os
import json
import time
from pathlib import Path

import ollama
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.markup import escape

# ---- settings (override with environment variables) -------------------------
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen2.5:3b")          # main chat model
SMALL_MODELS = os.getenv("BENCH_MODELS", "qwen2.5:0.5b,qwen2.5:1.5b,qwen2.5:3b").split(",")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")  # embeddings for RAG

ROOT = Path(__file__).parent
DOCS_DIR = ROOT / "docs"
OUT_DIR = ROOT / "outputs"
SHOTS_DIR = OUT_DIR / "screenshots"
OUT_DIR.mkdir(exist_ok=True)
SHOTS_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = (
    "You are PPL Study Buddy, a friendly tutor for a university course on "
    "Principles of Programming Languages. Answer clearly and briefly "
    "(at most about 120 words unless asked for more). Use small code examples when helpful."
)


def new_console() -> Console:
    """A console that records everything so we can save it as a screenshot."""
    return Console(record=True, width=110, force_terminal=True, color_system="truecolor")


def save_screenshot(console: Console, name: str, title: str) -> None:
    """Save the recorded terminal output as SVG (a real screenshot of the run) and text."""
    console.save_svg(str(SHOTS_DIR / f"{name}.svg"), title=title, clear=False)
    console.save_text(str(OUT_DIR / f"{name}.txt"), clear=True)


def stats(resp) -> dict:
    """Pull Ollama's timing counters out of a response (durations are nanoseconds)."""
    ev_n = resp.eval_count or 0
    ev_d = resp.eval_duration or 1
    return {
        "prompt_tokens": resp.prompt_eval_count or 0,
        "output_tokens": ev_n,
        "tokens_per_s": round(ev_n / (ev_d / 1e9), 1) if ev_n else 0.0,
        "load_s": round((resp.load_duration or 0) / 1e9, 2),
        "prompt_s": round((resp.prompt_eval_duration or 0) / 1e9, 2),
        "total_s": round((resp.total_duration or 0) / 1e9, 2),
    }


def stat_line(s: dict) -> str:
    return (f"[dim]prompt {s['prompt_tokens']} tok | output {s['output_tokens']} tok | "
            f"{s['tokens_per_s']} tok/s | total {s['total_s']} s[/dim]")


def user_says(console: Console, text: str) -> None:
    console.print(f"[bold cyan]You >[/bold cyan] {escape(text)}")


def bot_says(console: Console, text: str, label: str = "Study Buddy") -> None:
    console.print(Panel(Text(text.strip()), title=f"[bold green]{label}[/bold green]",
                        title_align="left", border_style="green"))


def save_json(name: str, data) -> None:
    (OUT_DIR / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")


class Timer:
    def __enter__(self):
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *a):
        self.seconds = time.perf_counter() - self.t0

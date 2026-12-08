"""Run every demo in order and save screenshots (SVG) + logs (JSON/TXT) into outputs/."""
import platform
import subprocess
import sys
import time

import ollama

from common import CHAT_MODEL, SMALL_MODELS, EMBED_MODEL, OUT_DIR, save_json

import demo1_multiturn, demo2_schema, demo3_rag, demo4_agent, demo5_parameters

DEMOS = [("demo1", demo1_multiturn), ("demo2", demo2_schema), ("demo3", demo3_rag),
         ("demo4", demo4_agent), ("demo5", demo5_parameters)]


def check_models():
    have = {m.model for m in ollama.list().models}
    need = set(SMALL_MODELS) | {CHAT_MODEL, EMBED_MODEL}
    missing = [m for m in need if m not in have and f"{m}:latest" not in have]
    if missing:
        sys.exit("Missing models, run:  " + "  &&  ".join(f"ollama pull {m}" for m in missing))


def machine_info() -> dict:
    info = {"python": platform.python_version(), "os": platform.platform(),
            "cpu": platform.processor(), "ollama_python": getattr(ollama, "__version__", "?")}
    try:
        info["ollama"] = subprocess.run(["ollama", "--version"], capture_output=True,
                                        text=True, timeout=10).stdout.strip()
    except Exception:
        pass
    return info


if __name__ == "__main__":
    only = sys.argv[1:]          # e.g.  python run_all.py demo3 demo4
    check_models()
    timings = {}
    for name, mod in DEMOS:
        if only and name not in only:
            continue
        print(f"\n===== running {name} =====")
        t0 = time.perf_counter()
        mod.main()
        timings[name] = round(time.perf_counter() - t0, 1)
        print(f"===== {name} done in {timings[name]} s =====")
    save_json("run_info", {"machine": machine_info(), "demo_seconds": timings})
    print(f"\nAll done. Screenshots are in {OUT_DIR / 'screenshots'}")

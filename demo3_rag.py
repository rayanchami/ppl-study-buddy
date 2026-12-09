"""Demo 3: RAG over our own course notes (docs/*.md).

For each question we ask the model twice: once alone, once with the top-3 retrieved notes
pasted into the prompt. Questions are about facts only our notes contain.
"""
import ollama
from rich.table import Table

from common import (CHAT_MODEL, SYSTEM_PROMPT, new_console, save_screenshot, stats, stat_line,
                    user_says, bot_says, save_json, Timer)
import rag

QUESTIONS = [
    "In practice exercise PP-3, what are i and a after the call under pass-by-reference and under pass-by-name?",
    "In the course scope quiz, what does g() return under static vs dynamic scoping?",
    "In course example G2, how does the grammar make a - b - c and a - b * c parse correctly?",
]
OPTIONS = {"temperature": 0, "num_ctx": 4096}


def ask(prompt: str):
    resp = ollama.chat(model=CHAT_MODEL, options=OPTIONS, messages=[
        {"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt}])
    return resp.message.content, stats(resp)


def main():
    con = new_console()
    con.rule(f"[bold]Demo 3 - RAG over our course notes[/bold]  (chat: {CHAT_MODEL}, embeddings: {rag.EMBED_MODEL})")
    with Timer() as t:
        index = rag.build_index(force=True)
    con.print(f"Indexed [bold]{len(index)}[/bold] chunks from {len(set(c['source'] for c in index))} "
              f"markdown files in {t.seconds:.1f} s")
    log = []
    for q in QUESTIONS:
        con.rule()
        user_says(con, q)
        plain, s0 = ask(q)
        bot_says(con, plain, label="WITHOUT RAG")
        con.print(stat_line(s0))

        with Timer() as t:
            hits = rag.search(q, k=3)
        table = Table(title=f"Retrieved notes ({t.seconds * 1000:.0f} ms)", show_lines=False)
        table.add_column("#"); table.add_column("score", justify="right")
        table.add_column("source"); table.add_column("section")
        for i, h in enumerate(hits, 1):
            table.add_row(str(i), f"{h['score']:.3f}", h["source"], h["section"])
        con.print(table)

        grounded, s1 = ask(rag.RAG_INSTRUCTIONS.format(context=rag.context_block(hits), question=q))
        bot_says(con, grounded, label="WITH RAG")
        con.print(stat_line(s1))
        log.append({"question": q, "no_rag": plain, "rag": grounded,
                    "hits": [{k: h[k] for k in ("source", "section", "score")} for h in hits],
                    "stats_no_rag": s0, "stats_rag": s1, "retrieval_ms": round(t.seconds * 1000)})
    save_json("demo3_rag", log)
    save_screenshot(con, "demo3_rag", "demo3_rag.py")


if __name__ == "__main__":
    main()

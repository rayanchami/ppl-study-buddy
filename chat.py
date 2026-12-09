"""PPL Study Buddy - the interactive chatbot that combines every piece.

Each message is first routed with a schema (demo 2); Python then sends it to RAG (demo 3),
the tool agent (demo 4), the quiz generator, or a refusal. The conversation history is kept
across turns (demo 1).

Commands:  /reset  clear memory    /temp 0.9  change temperature    /stats  toggle timing    /quit
"""
import ollama
from rich.console import Console
from rich.markup import escape

from common import CHAT_MODEL, SYSTEM_PROMPT, stats, stat_line, bot_says
from demo1_multiturn import ChatSession
from demo2_schema import Route, route, make_quiz
from demo4_agent import run_agent
import rag


def main():
    con = Console()
    chat = ChatSession(options={"temperature": 0.3, "num_ctx": 4096})
    show_stats = True
    con.rule(f"[bold]PPL Study Buddy[/bold]  model={CHAT_MODEL}   (/reset /temp X /stats /quit)")
    while True:
        try:
            text = con.input("[bold cyan]You > [/bold cyan]").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        if text == "/quit":
            break
        if text == "/reset":
            chat.history.clear(); con.print("[dim]memory cleared[/dim]"); continue
        if text == "/stats":
            show_stats = not show_stats; continue
        if text.startswith("/temp"):
            chat.options["temperature"] = float(text.split()[1])
            con.print(f"[dim]temperature = {chat.options['temperature']}[/dim]"); continue

        try:
            r = route(text)
        except Exception:                      # invalid JSON from the model -> safe default
            r = Route(intent="concept_question", topic=text[:40], confidence=0.0)
        con.print(f"[dim]router -> intent={r.intent} topic='{escape(r.topic)}' conf={r.confidence:.2f}[/dim]")

        if r.intent == "off_topic":
            bot_says(con, "I'm your Programming Languages study buddy, so I'll stick to course "
                          "topics. Ask me about scoping, parameter passing, types, lambda calculus...")
            continue
        if r.intent == "calculation":
            out = run_agent(text, con)
            chat.history += [{"role": "user", "content": text},
                             {"role": "assistant", "content": out["answer"] or ""}]
            continue
        if r.intent == "quiz_request":
            q = make_quiz(r.topic)
            con.print(f"[bold]{escape(q.question)}[/bold]")
            for i, o in enumerate(q.options):
                con.print(f"  {'ABCD'[i]}) {escape(o)}")
            pick = con.input("Your answer (A-D): ").strip().upper()[:1]
            ok = pick in ("A", "B", "C", "D") and "ABCD".index(pick) == q.correct_index
            bot_says(con, ("Correct! " if ok else f"Answer: {'ABCD'[q.correct_index]}. ") + q.explanation)
            continue

        # concept_question / code_question -> RAG, inside the multi-turn session
        hits = rag.search(text, k=3)
        con.print(f"[dim]retrieved: {', '.join(h['source'] + '/' + h['section'] for h in hits)}[/dim]")
        chat.history.append({"role": "user", "content":
                             rag.RAG_INSTRUCTIONS.format(context=rag.context_block(hits), question=text)
                             + "\n(If the notes don't cover it, you may use general knowledge but say so.)"})
        resp = ollama.chat(model=chat.model, messages=chat.trimmed(), options=chat.options)
        chat.history[-1] = {"role": "user", "content": text}      # store the short version
        chat.history.append({"role": "assistant", "content": resp.message.content})
        bot_says(con, resp.message.content)
        if show_stats:
            con.print(stat_line(stats(resp)))


if __name__ == "__main__":
    main()

"""Demo 1: multi-turn conversation.

The chatbot keeps a message history so follow-up questions ("the first one", "which of the two")
work. We also show (a) the same question asked WITHOUT history, and (b) how the prompt grows
every turn, which is why we cap the history at MAX_TURNS.
"""
import ollama
from rich.table import Table

from common import (CHAT_MODEL, SYSTEM_PROMPT, new_console, save_screenshot, stats, stat_line,
                    user_says, bot_says, save_json)

MAX_TURNS = 6          # keep only the last 6 user/assistant pairs (+ system prompt)
OPTIONS = {"temperature": 0.3, "num_ctx": 4096}

SCRIPT = [
    "Hi! I'm getting ready for my Principles of Programming Languages final.",
    "What's the difference between static and dynamic scoping?",
    "Can you show a tiny Python example of the first one?",
    "Which of the two does Python use?",
    "What exam did I say I was preparing for?",
]


class ChatSession:
    def __init__(self, model=CHAT_MODEL, system=SYSTEM_PROMPT, options=None):
        self.model, self.options = model, options or OPTIONS
        self.system = {"role": "system", "content": system}
        self.history: list[dict] = []

    def trimmed(self) -> list[dict]:
        return [self.system] + self.history[-2 * MAX_TURNS:]

    def ask(self, text: str):
        self.history.append({"role": "user", "content": text})
        resp = ollama.chat(model=self.model, messages=self.trimmed(), options=self.options)
        self.history.append({"role": "assistant", "content": resp.message.content})
        return resp.message.content, stats(resp)


def main():
    con = new_console()
    con.rule(f"[bold]Demo 1 - Multi-turn conversation[/bold]  (model: {CHAT_MODEL})")
    chat = ChatSession()
    rows = []
    for turn, msg in enumerate(SCRIPT, 1):
        user_says(con, msg)
        answer, s = chat.ask(msg)
        bot_says(con, answer)
        con.print(stat_line(s))
        rows.append({"turn": turn, **s})

    con.rule("[bold]Same last question, but with NO history[/bold]")
    user_says(con, SCRIPT[-1])
    resp = ollama.chat(model=CHAT_MODEL, options=OPTIONS, messages=[
        {"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": SCRIPT[-1]}])
    bot_says(con, resp.message.content, label="Study Buddy (no memory)")

    table = Table(title="Prompt grows every turn because the whole history is re-sent")
    for col in ("turn", "prompt tokens", "output tokens", "tok/s", "total s"):
        table.add_column(col, justify="right")
    for r in rows:
        table.add_row(str(r["turn"]), str(r["prompt_tokens"]), str(r["output_tokens"]),
                      str(r["tokens_per_s"]), str(r["total_s"]))
    con.print(table)
    save_json("demo1_turns", rows)
    save_screenshot(con, "demo1_multiturn", "demo1_multiturn.py")


if __name__ == "__main__":
    main()

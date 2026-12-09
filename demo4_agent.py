"""Demo 4: tool calling + a small agent loop.

The model can call three Python functions. Our loop runs whatever tools it asks for, feeds the
results back, and repeats until the model answers in plain text (max MAX_STEPS rounds).
"""
import ast
import operator

import ollama
from rich.markup import escape

from common import CHAT_MODEL, SMALL_MODELS, new_console, save_screenshot, user_says, bot_says, save_json
import rag

MAX_STEPS = 5


# ---- the tools (ordinary Python functions) ------------------------------------
def search_course_notes(query: str) -> str:
    """Search the course notes (scoping, parameter passing, lambda calculus, syntax, types).

    Args:
        query: what to look for, e.g. 'practice exercise PP-3'
    """
    hits = rag.search(query, k=2)
    return rag.context_block(hits)


def church_numeral(n: int) -> str:
    """Write the Church numeral for a whole number n as a lambda term.

    Args:
        n: a whole number from 0 to 20
    """
    n = int(n)
    if not 0 <= n <= 20:
        raise ValueError("n must be between 0 and 20")
    body = "x"
    for _ in range(n):
        body = f"f ({body})" if body != "x" else "f x"
    return f"{n} = \u03bbf. \u03bbx. {body}"


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg, ast.Mod: operator.mod}


def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression (numbers and + - * / ** % only).

    Args:
        expression: e.g. '78 + 4'
    """
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("unsupported expression")   # never eval() untrusted model output
    return str(ev(ast.parse(expression, mode="eval").body))


TOOLS = {f.__name__: f for f in (search_course_notes, church_numeral, calculator)}

SYSTEM = ("You are PPL Study Buddy. Use the tools to look up facts and examples in the course notes, "
          "to do any arithmetic, and to write Church numerals - never guess numbers. "
          "When you have everything, give a short final answer.")


def run_agent(question: str, con=None, model: str = CHAT_MODEL) -> dict:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
    trace = []
    for step in range(1, MAX_STEPS + 1):
        resp = ollama.chat(model=model, messages=messages, tools=list(TOOLS.values()),
                           options={"temperature": 0})
        messages.append(resp.message)
        if not resp.message.tool_calls:
            if con: bot_says(con, resp.message.content, label=f"Final answer (step {step})")
            return {"answer": resp.message.content, "steps": step, "trace": trace}
        for call in resp.message.tool_calls:
            name, args = call.function.name, dict(call.function.arguments)
            try:
                result = TOOLS[name](**args)
            except Exception as e:                       # bad tool name/args -> tell the model
                result = f"ERROR: {type(e).__name__}: {e}"
            trace.append({"step": step, "tool": name, "args": args, "result": result[:300]})
            if con:
                con.print(f"[bold yellow]step {step}  tool call ->[/bold yellow] "
                          f"[bold]{escape(name)}[/bold]({escape(', '.join(f'{k}={v!r}' for k, v in args.items()))})")
                short = result.replace("\n", " ")
                con.print(f"[dim]           result -> {escape(short[:160])}{'...' if len(short) > 160 else ''}[/dim]")
            messages.append({"role": "tool", "content": result, "tool_name": name})
    return {"answer": None, "steps": MAX_STEPS, "trace": trace}


QUESTIONS = [
    "What is the Church numeral for 2 + 3? Write out the lambda term.",
    "In practice exercise PP-3 from my notes, what is the sum of the elements of a after the call under pass-by-name?",
]


def tool_call_reliability(model: str, tries: int = 3) -> dict:
    """Does the model call church_numeral correctly (right tool, n = 4) on a plain question?"""
    ok = 0
    for _ in range(tries):
        resp = ollama.chat(model=model, tools=list(TOOLS.values()), options={"temperature": 0.7},
                           messages=[{"role": "system", "content": SYSTEM},
                                     {"role": "user", "content": "Write the Church numeral for 4."}])
        calls = resp.message.tool_calls or []
        if any(c.function.name == "church_numeral" and
               [str(v) for v in c.function.arguments.values()] == ["4"]
               for c in calls):
            ok += 1
    return {"model": model, "correct_calls": ok, "tries": tries}


def main():
    con = new_console()
    con.rule(f"[bold]Demo 4 - Tool calling agent[/bold]  (model: {CHAT_MODEL}, tools: {', '.join(TOOLS)})")
    runs = []
    for q in QUESTIONS:
        con.rule()
        user_says(con, q)
        runs.append({"question": q, **run_agent(q, con)})

    con.rule("[bold]Which model sizes can call tools reliably?[/bold]")
    rel = [tool_call_reliability(m) for m in SMALL_MODELS]
    for r in rel:
        con.print(f"{r['model']:>14}: correct church_numeral call {r['correct_calls']}/{r['tries']}")
    save_json("demo4_agent", {"runs": runs, "tool_reliability": rel})
    save_screenshot(con, "demo4_agent", "demo4_agent.py")


if __name__ == "__main__":
    main()

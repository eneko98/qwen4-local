"""Terminal chat with the local model served by llama-server.

Usage: python scripts/chat.py [--url URL] [--system TEXT] [--think]
Commands inside the chat: /think on|off, /system <text>, /reset, /exit
"""
import argparse
import readline  # noqa: F401  (arrow keys and input history in input())
import time

from openai import OpenAI

# Qwen's recommended sampling for each mode. top_k isn't in the OpenAI API, so it goes in extra_body.
SAMPLING = {
    True: dict(temperature=1.0, top_p=0.95, extra_body={"top_k": 20}),
    False: dict(temperature=0.7, top_p=0.8, presence_penalty=1.5, extra_body={"top_k": 20}),
}
DIM, RESET = "\033[2m", "\033[0m"


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="http://localhost:8080/v1", help="OpenAI-compatible server URL")
    p.add_argument("--system", default="", help="system prompt")
    p.add_argument("--think", action="store_true", help="start with thinking on")
    return p.parse_args()


def new_history(system):
    return [{"role": "system", "content": system}] if system else []


def reply(client, history, think):
    """Stream one answer: thinking in dim text, then the answer. Returns the answer text."""
    stream = client.chat.completions.create(
        model="local",  # llama-server serves one model, so the name is ignored
        messages=history,
        reasoning_effort="high" if think else "off",
        stream=True,
        stream_options={"include_usage": True},
        **SAMPLING[think],
    )
    answer, in_reasoning, tokens, first = [], False, 0, None
    try:
        for chunk in stream:
            if chunk.usage:
                tokens = chunk.usage.completion_tokens
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            first = first or time.time()  # time from the first token: measures generation, not prompt reading
            reasoning = getattr(delta, "reasoning_content", None)  # llama.cpp extension
            if reasoning:
                if not in_reasoning:
                    print(DIM + "[thinking] ", end="")
                    in_reasoning = True
                print(reasoning, end="", flush=True)
            if delta.content:
                if in_reasoning:
                    print(RESET + "\n")
                    in_reasoning = False
                answer.append(delta.content)
                print(delta.content, end="", flush=True)
    except KeyboardInterrupt:  # Ctrl+C stops the answer but keeps the chat
        stream.close()
        print(f"{RESET}\n[stopped]", end="")
    print(RESET)
    if tokens and first:
        elapsed = max(time.time() - first, 1e-6)
        print(f"{DIM}[{tokens} tokens, {tokens / elapsed:.1f} tok/s]{RESET}")
    return "".join(answer)


def main():
    args = parse_args()
    client = OpenAI(base_url=args.url, api_key="none")  # local server: the key isn't checked
    system, think = args.system, args.think
    history = new_history(system)
    print(f"Chatting with {args.url}  (thinking {'on' if think else 'off'})")
    print("Commands: /think on|off, /system <text>, /reset, /exit\n")

    while True:
        try:
            user = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user:
            continue
        if user.startswith("/"):
            cmd, _, arg = user.partition(" ")
            if cmd == "/exit":
                break
            elif cmd == "/reset":
                history = new_history(system)
                print("[conversation cleared]")
            elif cmd == "/think" and arg in ("on", "off"):
                think = arg == "on"
                print(f"[thinking {arg}]")
            elif cmd == "/system":
                system = arg
                history = new_history(system)
                print("[system prompt set, conversation cleared]")
            else:
                print("[commands: /think on|off, /system <text>, /reset, /exit]")
            continue

        history.append({"role": "user", "content": user})
        answer = reply(client, history, think)
        # Only the answer goes back into the history, not the thinking: that's what Qwen's template expects.
        history.append({"role": "assistant", "content": answer})


if __name__ == "__main__":
    main()

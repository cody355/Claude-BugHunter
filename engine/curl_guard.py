#!/usr/bin/env python3
"""PreToolUse hook for the engine's agents: allow curl for HTTP requests only.

Blocks curl flags that read local files (-d @f, -T f, -K cfg, file://) or write
them (-o, -O, -c, -D, --trace). Exit 2 = block; reason goes back to the model.
Fails closed: unparseable commands are blocked.
"""
import json
import shlex
import sys

READ_FLAGS = ("-T", "-K", "--upload-file", "--config", "--json-file")
WRITE_FLAGS = ("-o", "-O", "-c", "-D", "--output", "--remote-name", "--cookie-jar",
               "--dump-header", "--trace", "--trace-ascii", "--output-dir")


def blocked_reason(command):
    try:
        tokens = shlex.split(command)
    except ValueError:
        return "unparseable command"
    if not any(t.rsplit("/", 1)[-1] == "curl" for t in tokens):
        return None
    for t in tokens:
        if "@" in t:
            return f"'@' file reference in curl arg: {t}"
        if "file://" in t:
            return f"file:// URL in curl arg: {t}"
        if t.startswith(READ_FLAGS) or t.startswith(WRITE_FLAGS):
            return f"curl file flag not allowed: {t}"
    return None


def main():
    try:
        event = json.load(sys.stdin)
        command = event.get("tool_input", {}).get("command", "")
    except (ValueError, AttributeError):
        print("curl_guard: bad hook input", file=sys.stderr)
        return 2
    reason = blocked_reason(command)
    if reason:
        print(f"curl_guard blocked: {reason}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

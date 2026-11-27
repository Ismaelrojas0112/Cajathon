"""PreToolUse hook: block destructive git commands before Claude runs them.

Exit code 2 blocks the tool call and shows stderr to Claude.
Edit DANGEROUS_PATTERNS to add or remove rules.
"""
import json
import re
import sys

DANGEROUS_PATTERNS = [
    (r"\bgit\b.*\bpush\b.*(--force\b|--force-with-lease\b|\s-f\b)", "force push"),
    (r"\bgit\b.*\breset\b.*--hard\b", "reset --hard"),
    (r"\bgit\b.*\bclean\b.*\s-[a-zA-Z]*f", "clean -f"),
    (r"\bgit\b.*\bbranch\b.*\s-D\b", "branch -D"),
    (r"\bgit\b.*\bcheckout\b\s+(--\s+)?\.(\s|$)", "checkout ."),
    (r"\bgit\b.*\brestore\b\s+(--\S+\s+)*\.(\s|$)", "restore ."),
]


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    command = (data.get("tool_input") or {}).get("command") or ""
    for pattern, label in DANGEROUS_PATTERNS:
        if re.search(pattern, command):
            print(
                f"BLOCKED: '{command}' matches dangerous git pattern '{label}'. "
                "The user has prevented you from doing this; ask them to run it themselves if needed.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

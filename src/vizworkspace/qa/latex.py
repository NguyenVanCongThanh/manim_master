"""Pure-Python LaTeX sanitizer and static safety validator for Manim scenes."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from vizworkspace.core.paths import confined

BANNED_COMMANDS = (
    r"\input",
    r"\include",
    r"\write",
    r"\openout",
    r"\read",
    r"\catcode",
    r"\def",
    r"\newcommand",
    r"\renewcommand",
    r"\newenvironment",
    r"\usepackage",
    r"\require",
    r"\href",
    r"\url",
    r"\verb",
    r"\immediate",
)

_BANNED_PATTERN = re.compile(
    r"(" + "|".join(re.escape(cmd) for cmd in BANNED_COMMANDS) + r")(?![A-Za-z])",
    re.IGNORECASE,
)

_LATEX_CALL_NAMES = frozenset({"MathTex", "Tex", "tex"})


def sanitize_latex(expr: str) -> str:
    """Normalize common copy-pasted LaTeX formatting for Manim `MathTex`/`Tex`."""
    s = "" if expr is None else str(expr)
    s = s.replace("\r\n", "\n").replace("\r", "\n")
    s = s.replace('"""', "").replace("'''", "").strip()
    if s.startswith("$$") and s.endswith("$$") and len(s) >= 4:
        s = s[2:-2].strip()
    elif s.startswith("$") and s.endswith("$") and len(s) >= 2:
        s = s[1:-1].strip()
    s = s.replace(r"\[", "").replace(r"\]", "")
    s = s.replace("\n", " ")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\ldots", r"\cdots")
    s = re.sub(r"\s+", " ", s).strip()
    while s.endswith("\\") and not s.endswith("\\\\"):
        s = s[:-1].rstrip()
    return s


def _balanced_delimiters(expr: str, opener: str, closer: str) -> bool:
    depth = 0
    escaped = False
    for ch in expr:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def _has_unescaped_dollar(expr: str) -> bool:
    escaped = False
    for ch in expr:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "$":
            return True
    return False


def validate_latex(expr: str, *, max_length: int = 400, allow_dollar: bool = False) -> list[str]:
    """Return a list of validation errors for a LaTeX expression (empty if valid)."""
    issues: list[str] = []
    if not isinstance(expr, str) or not expr.strip():
        return ["Empty LaTeX expression"]
    if len(expr) > max_length:
        issues.append(f"LaTeX expression exceeds {max_length} characters ({len(expr)})")
    if match := _BANNED_PATTERN.search(expr):
        issues.append(f"Disallowed LaTeX command: {match.group(1)}")
    for opener, closer, label in (
        ("{", "}", "braces"),
        ("(", ")", "parentheses"),
        ("[", "]", "brackets"),
    ):
        if not _balanced_delimiters(expr, opener, closer):
            issues.append(f"Unbalanced {label}")
    if not allow_dollar and _has_unescaped_dollar(expr):
        issues.append("Unescaped '$' delimiter inside expression")
    stripped = expr.rstrip()
    trailing_slashes = len(stripped) - len(stripped.rstrip("\\"))
    if trailing_slashes % 2 == 1:
        issues.append("Dangling trailing backslash")
    return issues


def _call_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def _string_literal(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def check_project_latex(project_root: Path) -> list[dict]:
    """Statically inspect string literals passed to `MathTex`, `Tex`, `tex`, and `right_tex=`."""
    issues: list[dict] = []
    root = Path(project_root)
    for py_file in sorted(root.rglob("*.py")):
        safe_file = confined(root, py_file)
        if "__pycache__" in safe_file.parts:
            continue
        source = safe_file.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(safe_file))
        rel = str(safe_file.relative_to(root))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = _call_name(node)
            if name in _LATEX_CALL_NAMES:
                allow_dollar = name == "Tex"
                for arg in node.args:
                    literal = _string_literal(arg)
                    if literal is None:
                        continue
                    for msg in validate_latex(literal, allow_dollar=allow_dollar):
                        issues.append(
                            {
                                "file": rel,
                                "line": node.lineno,
                                "call": name,
                                "severity": "error",
                                "message": msg,
                                "snippet": literal[:80],
                            }
                        )
            for kw in node.keywords:
                if kw.arg == "right_tex":
                    literal = _string_literal(kw.value)
                    if literal is None:
                        continue
                    for msg in validate_latex(literal, allow_dollar=False):
                        issues.append(
                            {
                                "file": rel,
                                "line": node.lineno,
                                "call": f"{name or 'call'}(right_tex=...)",
                                "severity": "error",
                                "message": msg,
                                "snippet": literal[:80],
                            }
                        )
    return issues

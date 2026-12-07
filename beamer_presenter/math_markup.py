#!/usr/bin/env python3
"""
LaTeX Inline Math & Markdown Typography -> Pango Markup / Plain Unicode Converter for HyprBeamer.

Converts raw LaTeX math spans (`$...$`) and stray inline TeX tokens (`\\Delta`, `\\mathcal{O}`,
`\\infty`, `\\le`, `\\ge`, `\\times`, `\\to`, etc.) into valid, high-contrast Pango XML markup
(`<i>`, `<b>`, `<tt>`, `<sub>`, `<sup>`, `<u>`, Unicode Greek/math symbols) with guaranteed
`Pango.parse_markup` validation and zero raw TeX leakage.
"""

from __future__ import annotations

import re
import gi

gi.require_version("GLib", "2.0")
gi.require_version("Pango", "1.0")
from gi.repository import GLib, Pango  # noqa: E402

# Mathematical script (\mathcal{A..Z}) and double-struck (\mathbb{A..Z}) Unicode tables
_MATHCAL: dict[str, str] = {
    "A": "𝒜", "B": "ℬ", "C": "𝒞", "D": "𝒟", "E": "ℰ", "F": "ℱ", "G": "𝒢",
    "H": "ℋ", "I": "ℐ", "J": "𝒥", "K": "𝒦", "L": "ℒ", "M": "ℳ", "N": "𝒩",
    "O": "𝒪", "P": "𝒫", "Q": "𝒬", "R": "ℛ", "S": "𝒮", "T": "𝒯", "U": "𝒰",
    "V": "𝒱", "W": "𝒲", "X": "𝒳", "Y": "𝒴", "Z": "𝒵",
}

_MATHBB: dict[str, str] = {
    "C": "ℂ", "E": "𝔼", "F": "𝔽", "N": "ℕ", "P": "ℙ", "Q": "ℚ", "R": "ℝ", "Z": "ℤ",
}

# Zero-argument LaTeX symbol commands -> (unicode_glyph, italic_in_math)
_SYM_CMDS: dict[str, tuple[str, bool]] = {
    # Greek lowercase (italic in math)
    "alpha": ("α", True),
    "beta": ("β", True),
    "gamma": ("γ", True),
    "delta": ("δ", True),
    "epsilon": ("ϵ", True),
    "varepsilon": ("ε", True),
    "zeta": ("ζ", True),
    "eta": ("η", True),
    "theta": ("θ", True),
    "vartheta": ("ϑ", True),
    "iota": ("ι", True),
    "kappa": ("κ", True),
    "lambda": ("λ", True),
    "mu": ("μ", True),
    "nu": ("ν", True),
    "xi": ("ξ", True),
    "pi": ("π", True),
    "rho": ("ρ", True),
    "sigma": ("σ", True),
    "tau": ("τ", True),
    "upsilon": ("υ", True),
    "phi": ("φ", True),
    "varphi": ("φ", True),
    "chi": ("χ", True),
    "psi": ("ψ", True),
    "omega": ("ω", True),
    "ell": ("ℓ", True),
    # Greek uppercase (upright in TeX)
    "Delta": ("Δ", False),
    "Gamma": ("Γ", False),
    "Theta": ("Θ", False),
    "Lambda": ("Λ", False),
    "Xi": ("Ξ", False),
    "Pi": ("Π", False),
    "Sigma": ("Σ", False),
    "Upsilon": ("Υ", False),
    "Phi": ("Φ", False),
    "Psi": ("Ψ", False),
    "Omega": ("Ω", False),
    # Operators & relations
    "le": (" ≤ ", False),
    "leq": (" ≤ ", False),
    "ge": (" ≥ ", False),
    "geq": (" ≥ ", False),
    "ll": (" ≪ ", False),
    "gg": (" ≫ ", False),
    "ne": (" ≠ ", False),
    "neq": (" ≠ ", False),
    "approx": (" ≈ ", False),
    "equiv": (" ≡ ", False),
    "sim": (" ∼ ", False),
    "simeq": (" ≃ ", False),
    "propto": (" ∝ ", False),
    "in": (" ∈ ", False),
    "notin": (" ∉ ", False),
    "subset": (" ⊂ ", False),
    "subseteq": (" ⊆ ", False),
    "cup": (" ∪ ", False),
    "cap": (" ∩ ", False),
    "emptyset": ("∅", False),
    "infty": ("∞", False),
    "pm": ("±", False),
    "mp": ("∓", False),
    "times": ("×", False),
    "cdot": ("·", False),
    "star": ("★", False),
    "ast": ("∗", False),
    "mid": (" ∣ ", False),
    "sum": ("∑", False),
    "prod": ("∏", False),
    "int": ("∫", False),
    "partial": ("∂", False),
    "nabla": ("∇", False),
    "forall": ("∀", False),
    "exists": ("∃", False),
    # Arrows
    "to": (" → ", False),
    "rightarrow": (" → ", False),
    "leftarrow": (" ← ", False),
    "leftrightarrow": (" ↔ ", False),
    "Rightarrow": (" ⇒ ", False),
    "Leftarrow": (" ⇐ ", False),
    "Leftrightarrow": (" ⇔ ", False),
    "implies": (" ⇒ ", False),
    "iff": (" ⇔ ", False),
    "mapsto": (" ↦ ", False),
    # Delimiters & dots
    "langle": ("⟨", False),
    "rangle": ("⟩", False),
    "lfloor": ("⌊", False),
    "rfloor": ("⌋", False),
    "lceil": ("⌈", False),
    "rceil": ("⌉", False),
    "dots": ("…", False),
    "ldots": ("…", False),
    "cdots": ("⋯", False),
    # Upright math functions
    "log": ("log", False),
    "ln": ("ln", False),
    "exp": ("exp", False),
    "max": ("max", False),
    "min": ("min", False),
    "sup": ("sup", False),
    "inf": ("inf", False),
    "sin": ("sin", False),
    "cos": ("cos", False),
    "tan": ("tan", False),
    "lim": ("lim", False),
    "arg": ("arg", False),
    "bmod": (" mod ", False),
    "enspace": (" ", False),
    "quad": ("  ", False),
    "qquad": ("   ", False),
}

_TAG_STRIP_RE = re.compile(r"<[^>]+>")
_MULTI_SPACE_RE = re.compile(r" {2,}")


def _esc(s: str) -> str:
    return GLib.markup_escape_text(s)


def _read_braced_or_token(src: str, pos: int) -> tuple[str, int]:
    r"""Read `{...}` (balanced) or a single `\command` / char starting at `pos`."""
    n = len(src)
    while pos < n and src[pos] == " ":
        pos += 1
    if pos >= n:
        return ("", pos)
    if src[pos] == "{":
        depth = 1
        i = pos + 1
        while i < n and depth > 0:
            if src[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if src[i] == "{":
                depth += 1
            elif src[i] == "}":
                depth -= 1
            i += 1
        return (src[pos + 1 : max(pos + 1, i - 1)], i)
    if src[pos] == "\\":
        i = pos + 1
        if i < n and not src[i].isalpha():
            return (src[pos : i + 1], i + 1)
        while i < n and src[i].isalpha():
            i += 1
        return (src[pos:i], i)
    return (src[pos], pos + 1)


def _strip_script_tags(pango_frag: str) -> str:
    """Prevent nested `<sub>`/`<sup>` inside an outer `<sub>`/`<sup>`."""
    return (
        pango_frag.replace("<sub>", "(")
        .replace("</sub>", ")")
        .replace("<sup>", "^")
        .replace("</sup>", "")
    )


def _render_math_expr(expr: str, upright: bool = False, in_script: bool = False) -> str:
    """Recursive parser converting the interior of a `$...$` LaTeX math expression into Pango markup."""
    out: list[str] = []
    n = len(expr)
    i = 0
    while i < n:
        ch = expr[i]

        # Escaped command or symbol
        if ch == "\\":
            if i + 1 >= n:
                i += 1
                continue
            nxt = expr[i + 1]
            if not nxt.isalpha():
                if nxt in ("{", "}", "%", "$", "&", "_", "#"):
                    out.append(_esc(nxt))
                elif nxt in (" ", ",", ";", "!"):
                    out.append(" " if nxt != "!" else "")
                else:
                    out.append(_esc(nxt))
                i += 2
                continue

            j = i + 1
            while j < n and expr[j].isalpha():
                j += 1
            cmd = expr[i + 1 : j]
            i = j

            if cmd in ("left", "right", "bigl", "bigr", "Bigl", "Bigr", "allowbreak"):
                continue
            if cmd in ("mathrm", "text", "operatorname"):
                arg, i = _read_braced_or_token(expr, i)
                inner = _render_math_expr(arg, upright=True, in_script=in_script)
                out.append(f"<span style='normal'>{inner}</span>" if not upright else inner)
                continue
            if cmd in ("mathbf", "textbf", "bm"):
                arg, i = _read_braced_or_token(expr, i)
                inner = _render_math_expr(arg, upright=True, in_script=in_script)
                out.append(f"<span style='normal' weight='bold'>{inner}</span>")
                continue
            if cmd in ("texttt", "mathtt", "code"):
                arg, i = _read_braced_or_token(expr, i)
                inner = _render_math_expr(arg, upright=True, in_script=in_script)
                out.append(f"<tt>{inner}</tt>")
                continue
            if cmd == "mathcal":
                arg, i = _read_braced_or_token(expr, i)
                clean = arg.strip()
                mapped = "".join(_MATHCAL.get(c, c) for c in clean)
                out.append(_esc(mapped))
                continue
            if cmd == "mathbb":
                arg, i = _read_braced_or_token(expr, i)
                clean = arg.strip()
                mapped = "".join(_MATHBB.get(c, c) for c in clean)
                out.append(_esc(mapped))
                continue
            if cmd in ("hat", "widehat"):
                arg, i = _read_braced_or_token(expr, i)
                plain_arg = _TAG_STRIP_RE.sub("", _render_math_expr(arg, upright=True, in_script=True)).strip()
                if len(plain_arg) == 1:
                    glyph = _esc(plain_arg + "\u0302")
                    out.append(f"<i>{glyph}</i>" if (not upright and plain_arg.isalpha()) else glyph)
                else:
                    inner = _render_math_expr(arg, upright=upright, in_script=in_script)
                    out.append(f"{inner}\u0302")
                continue
            if cmd in ("tilde", "widetilde"):
                arg, i = _read_braced_or_token(expr, i)
                plain_arg = _TAG_STRIP_RE.sub("", _render_math_expr(arg, upright=True, in_script=True)).strip()
                if len(plain_arg) == 1:
                    glyph = _esc(plain_arg + "\u0303")
                    out.append(f"<i>{glyph}</i>" if (not upright and plain_arg.isalpha()) else glyph)
                else:
                    inner = _render_math_expr(arg, upright=upright, in_script=in_script)
                    out.append(f"{inner}\u0303")
                continue
            if cmd == "underline":
                arg, i = _read_braced_or_token(expr, i)
                inner = _render_math_expr(arg, upright=upright, in_script=in_script)
                out.append(f"<u>{inner}</u>")
                continue
            if cmd == "pmod":
                arg, i = _read_braced_or_token(expr, i)
                inner = _render_math_expr(arg, upright=upright, in_script=in_script)
                out.append(f" (mod {inner})")
                continue
            if cmd == "frac":
                num_s, i = _read_braced_or_token(expr, i)
                den_s, i = _read_braced_or_token(expr, i)
                num_r = _render_math_expr(num_s, upright=upright, in_script=in_script)
                den_r = _render_math_expr(den_s, upright=upright, in_script=in_script)
                out.append(f"({num_r})/({den_r})")
                continue
            if cmd in _SYM_CMDS:
                glyph, is_it = _SYM_CMDS[cmd]
                # TeX eats one delimiter space after \cmd before letters/digits, keep space before `=`, `+`, `-`
                if (
                    i < n
                    and expr[i] == " "
                    and not glyph.endswith(" ")
                    and (i + 1 >= n or expr[i + 1] not in ("=", "+", "-"))
                ):
                    i += 1
                eg = _esc(glyph)
                out.append(f"<i>{eg}</i>" if (is_it and not upright) else eg)
                continue

            # Unknown \cmd -> render name cleanly without backslash
            if i < n and expr[i] == " ":
                i += 1
            out.append(_esc(cmd))
            continue

        # Subscripts & superscripts
        if ch in ("_", "^"):
            is_sub = ch == "_"
            arg, i = _read_braced_or_token(expr, i + 1)
            if not arg:
                continue
            inner = _strip_script_tags(_render_math_expr(arg, upright=upright, in_script=True))
            if in_script:
                out.append(f"_{inner}" if is_sub else f"^{inner}")
            else:
                tag = "sub" if is_sub else "sup"
                out.append(f"<{tag}>{inner}</{tag}>")
            continue

        # Grouping braces
        if ch == "{":
            grp, i = _read_braced_or_token(expr, i)
            out.append(_render_math_expr(grp, upright=upright, in_script=in_script))
            continue
        if ch == "}":
            i += 1
            continue

        # Runs of ASCII letters -> italic variables in math mode, normal in \mathrm/\text
        if ch.isalpha():
            j = i + 1
            while j < n and expr[j].isalpha():
                j += 1
            word = expr[i:j]
            i = j
            if upright:
                out.append(_esc(word))
            else:
                out.append(f"<i>{_esc(word)}</i>")
            continue

        # Proper mathematical minus in math mode (keep `..` and `–` intact)
        if ch == "-" and not upright:
            out.append("−")
            i += 1
            continue

        if ch == "*":
            out.append("∗")
            i += 1
            continue

        out.append(_esc(ch))
        i += 1

    rendered = "".join(out)
    # Collapse duplicate spaces around relation symbols
    rendered = _MULTI_SPACE_RE.sub(" ", rendered).strip()
    return rendered


# Stray TeX commands occasionally appearing outside `$...$` (e.g. `\Delta IC`, `RD = \infty`)
_STRAY_TEX_RE = re.compile(
    r"\\(?:mathcal|mathbb|mathrm|mathbf|textbf|texttt)\{[^{}]*\}"
    r"|\\(?:Delta|Gamma|Theta|Lambda|Pi|Sigma|Phi|Psi|Omega|alpha|beta|gamma|delta|varepsilon|epsilon"
    r"|lambda|mu|rho|sigma|tau|phi|ell|infty|emptyset|le|leq|ge|geq|ll|gg|ne|neq|approx|equiv|sim"
    r"|propto|pm|times|cdot|star|sum|prod|to|rightarrow|leftrightarrow|Leftrightarrow|implies"
    r"|langle|rangle|lfloor|rfloor|lceil|rceil|in|notin)\b\s*"
)


def _render_plain_segment_to_pango(seg: str) -> str:
    """Escape a non-`$...$` prose segment while converting stray TeX & common ASCII math tokens."""
    # Convert unambiguous ASCII math operators before XML escaping
    seg_norm = (
        seg.replace("<->", " ↔ ")
        .replace("<=", " ≤ ")
        .replace(">=", " ≥ ")
        .replace("!=", " ≠ ")
    )
    seg_norm = re.sub(r"\bO\(1\)", "𝒪(1)", seg_norm)
    seg_norm = re.sub(r"\bO\(L\)", "𝒪(L)", seg_norm)
    seg_norm = re.sub(r"\bO\(N\)", "𝒪(N)", seg_norm)
    seg_norm = re.sub(r"\bO\(log\s+M\)", "𝒪(log M)", seg_norm)

    if "\\" not in seg_norm and not re.search(r"\bRD_[0-9]+\b", seg_norm):
        return _esc(_MULTI_SPACE_RE.sub(" ", seg_norm) if seg_norm != seg else seg)

    # Render stray \Delta / \infty tokens first, then clean `RD_0` / `RD_1` subscripts
    parts: list[str] = []
    last = 0
    for m in _STRAY_TEX_RE.finditer(seg_norm):
        if m.start() > last:
            parts.append(_esc(seg_norm[last : m.start()]))
        tok = m.group(0)
        had_trailing_space = tok.endswith(" ")
        parts.append(_render_math_expr(tok.strip(), upright=True))
        if had_trailing_space and not parts[-1].endswith(" "):
            parts.append(" ")
        last = m.end()
    if last < len(seg_norm):
        parts.append(_esc(seg_norm[last:]))
    joined = "".join(parts)
    joined = re.sub(r"\b(RD|F)_([0-9]+)\b", r"\1<sub>\2</sub>", joined)
    return joined


_DOLLAR_MATH_RE = re.compile(r"\$([^$]+)\$")


def tex_to_pango(text: str, dark_mode: bool = True) -> str:
    """
    Convert mixed prose + `$...$` LaTeX math into validated Pango markup.
    Guaranteed never to return invalid XML (validated via `Pango.parse_markup`).
    """
    if not text:
        return ""
    needs_norm = (
        "$" in text
        or "\\" in text
        or "<=" in text
        or ">=" in text
        or "!=" in text
        or "<->" in text
        or "O(" in text
        or "RD_" in text
        or "F_" in text
    )
    if not needs_norm:
        return _esc(text)

    math_fg = "#E0F2FE" if dark_mode else "#0C4A6E"
    parts: list[str] = []
    last = 0
    for m in _DOLLAR_MATH_RE.finditer(text):
        if m.start() > last:
            parts.append(_render_plain_segment_to_pango(text[last : m.start()]))
        expr_markup = _render_math_expr(m.group(1), upright=False)
        parts.append(f"<span foreground='{math_fg}'>{expr_markup}</span>")
        last = m.end()
    if last < len(text):
        parts.append(_render_plain_segment_to_pango(text[last:]))

    candidate = "".join(parts)
    try:
        ok, _attr, _plain, _accel = Pango.parse_markup(candidate, -1, "\x00")
        if ok:
            return candidate
    except Exception:
        pass
    return _esc(tex_to_plain(text))


_SUB_DIGITS = str.maketrans("0123456789+-=()nijktrms", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₙᵢⱼₖₜᵣₘₛ")
_SUP_DIGITS = str.maketrans("0123456789+-=()ni", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱ")


def tex_to_plain(text: str) -> str:
    """Convert mixed prose + `$...$` LaTeX math into clean plain Unicode text (for titles/search)."""
    if not text:
        return ""
    if "$" not in text and "\\" not in text:
        return text

    pango = tex_to_pango(text, dark_mode=True)

    def _sub_repl(m: re.Match[str]) -> str:
        raw = _unescape_xml(_TAG_STRIP_RE.sub("", m.group(1)))
        if all(c in "0123456789+-=()nijktrms" for c in raw):
            return raw.translate(_SUB_DIGITS)
        return f"_{raw}" if len(raw) == 1 else f"_({raw})"

    def _sup_repl(m: re.Match[str]) -> str:
        raw = _unescape_xml(_TAG_STRIP_RE.sub("", m.group(1)))
        if raw == "★":
            return "★"
        if all(c in "0123456789+-=()ni" for c in raw):
            return raw.translate(_SUP_DIGITS)
        return f"^{raw}" if len(raw) == 1 else f"^({raw})"

    pango = re.sub(r"<sub>(.*?)</sub>", _sub_repl, pango)
    pango = re.sub(r"<sup>(.*?)</sup>", _sup_repl, pango)
    plain = _unescape_xml(_TAG_STRIP_RE.sub("", pango))
    return _MULTI_SPACE_RE.sub(" ", plain).strip()


def _unescape_xml(s: str) -> str:
    return (
        s.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .replace("&apos;", "'")
        .replace("&amp;", "&")
    )

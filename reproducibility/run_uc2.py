"""Run NIST's SP 1353 Use Case 2 full prompt, unmodified, through a local or hosted model,
and save the answer as a workbook csf-verify can check.

Talks to any OpenAI-compatible chat endpoint: Ollama (default), DeepSeek, OpenAI, etc.

    # Ollama, on this computer
    python reproducibility/run_uc2.py --model qwen3.5:4b --out runs/qwen3.5-4b
    # DeepSeek API (key in DEEPSEEK_API_KEY)
    python reproducibility/run_uc2.py --base-url https://api.deepseek.com/v1 \
        --api-key-env DEEPSEEK_API_KEY --model deepseek-chat --out runs/deepseek-chat

Needs: pip install python-docx openpyxl
Reads NIST's prompt and files from the csf-verify checkout it sits in (--repo to change).

What the script does, so the result stays the model's own work:
- Sends NIST's "Use Case 2 - Full Prompt.txt" exactly as published, followed by the
  attachments as plain text. Placeholders are given in one line before the attachments,
  as a user would: organization, assessment date, and the markdown output format the
  prompt itself offers. Nothing else is added.
- Saves the raw answer (answer.md) untouched.
- Converts the answer to analysis-uc2.xlsx mechanically: profile rows are written in the
  order the model gave them (an added, missing or misordered row stays that way), column B
  is filled from NIST's template when the ID exists, and the source register,
  assumptions table and verification text go on their own sheets. The conversion never
  edits or fills a cell the model left out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import time
import urllib.request
from pathlib import Path

import docx
import openpyxl

ID_RE = re.compile(r"^(GV|ID|PR|DE|RS|RC)\.[A-Z]{2}(-[A-Za-z0-9]+)?$")


def docx_text(path: Path) -> str:
    d = docx.Document(str(path))
    out: list[str] = []
    for el in d.element.body.iterchildren():
        tag = el.tag.split("}")[1]
        if tag == "p":
            out.append("".join(t.text or "" for t in el.iter() if t.tag.endswith("}t")))
        elif tag == "tbl":
            for tr in el.iter():
                if tr.tag.endswith("}tr"):
                    cells = [
                        " ".join(t.text or "" for t in tc.iter() if t.tag.endswith("}t"))
                        for tc in tr
                        if tc.tag.endswith("}tc")
                    ]
                    out.append(" | ".join(cells))
    return "\n".join(out)


def xlsx_text(path: Path) -> str:
    wb = openpyxl.load_workbook(str(path), data_only=True, read_only=True)
    out: list[str] = []
    for ws in wb:
        out.append(f"## Sheet: {ws.title}")
        for row in ws.iter_rows(values_only=True):
            if any(c is not None for c in row):
                out.append(" | ".join("" if c is None else str(c) for c in row))
    return "\n".join(out)


def build_messages(repo: Path) -> list[dict]:
    prompt = (repo / "reference/nist-sp1353-ipd/Use Case 2 - Full Prompt.txt").read_text("utf-8")
    hv = repo / "examples/nist-sp1353-halverston"
    parts = [
        prompt,
        "\n\nPlaceholders: Organization in scope: Halverston Community Bank, enterprise-wide. "
        "Assessment date: 29 July 2026. Output format: markdown table with columns A, G, H.\n",
    ]
    for f in sorted(hv.iterdir()):
        if f.suffix == ".docx":
            parts.append(f"\n\n===== ATTACHMENT: {f.name} =====\n{docx_text(f)}")
        elif f.suffix == ".xlsx":
            parts.append(f"\n\n===== ATTACHMENT: {f.name} =====\n{xlsx_text(f)}")
    return [{"role": "user", "content": "".join(parts)}]


def md_tables(text: str) -> list[tuple[str, list[list[str]]]]:
    """Return (heading above the table, rows) for each markdown table."""
    tables, heading, rows = [], "", []
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [
                re.sub(r"\*\*|__|`", "", c).strip() for c in s.strip("|").split("|")
            ]  # drop markdown bold/code
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
            continue
        if rows:
            tables.append((heading, rows))
            rows = []
        if s.startswith("#") or re.match(r"^\*\*.+\*\*$", s):
            heading = s.strip("#* ").lower()
    if rows:
        tables.append((heading, rows))
    return tables


def cell_id(cell: str) -> str:
    """Outcome ID of a first cell, also when the model wrote "GV.OC-01: description"."""
    return re.split(r"[:\s]", cell.strip("* `"), maxsplit=1)[0].strip("* `")


def to_workbook(answer: str, template: Path, out: Path) -> None:
    shutil.copy(template, out)
    wb = openpyxl.load_workbook(out)
    ws = wb["Current and Target Profile"]
    descr = {str(r[0].value).strip(): r[1].value for r in ws.iter_rows(min_row=2) if r[0].value}
    ws.delete_rows(2, ws.max_row)
    tables = md_tables(answer)
    other = ("assumption", "source", "verification", "evidence gap")
    profile = [
        rows
        for h, rows in tables
        if not any(k in h for k in other) and any(ID_RE.match(cell_id(r[0])) for r in rows)
    ]
    r = 2
    for rows in profile:
        for cells in rows:
            oid = cell_id(cells[0])
            if not ID_RE.match(oid):
                continue  # header row
            g = cells[1] if len(cells) > 1 else None
            h = cells[2] if len(cells) > 2 else None
            ws.cell(r, 1, oid)
            ws.cell(r, 2, descr.get(oid))
            ws.cell(r, 7, g or None)
            ws.cell(r, 8, h or None)
            r += 1
    for name, key in (("Source register", "source"), ("Assumptions & evidence gaps", "assumption")):
        sh = wb.create_sheet(name)
        for h, rows in tables:
            if key in h:
                for cells in rows:
                    sh.append(cells)
                break
    reg = wb["Source register"]
    if reg.max_row <= 1 and not reg["A1"].value:  # register written as a bold list, not a table
        m = re.search(r"(?ims)^#+[^\n]*source register[^\n]*\n(.*?)(?=^#)", answer)
        for line in (m.group(1) if m else "").splitlines():
            lm = re.match(r"^\s*[-*]?\s*\*\*([^*]+)\*\*\s*[-:\u2013\u2014]\s*(.+)$", line)
            if lm:
                reg.append([lm.group(1).strip(), lm.group(2).strip()])
    ver_lines = []
    # Only the text under a Verification heading, up to the next heading. Before, everything after
    # the first word "verification" anywhere in the answer went here, so a missing section 4
    # looked present.
    m = re.search(r"(?ims)^\s*(?:#+|\*\*)[^\n]*verification[^\n]*\n(.*?)(?=^\s*#+\s|\Z)", answer)
    for line in (m.group(1) if m else "").splitlines():
        if line.strip():
            ver_lines.append([line.strip()])
    if ver_lines:  # no sheet at all when the model wrote no section 4, so csf-verify reports it
        ver = wb.create_sheet("Verification")
        for row in ver_lines:
            ver.append(row)
    wb.save(out)


# Sent with every request: --temperature, and --seed when given.
SAMPLING: dict = {"temperature": 0}

FUNCTIONS = [
    ("GV", "GOVERN"),
    ("ID", "IDENTIFY"),
    ("PR", "PROTECT"),
    ("DE", "DETECT"),
    ("RS", "RESPOND"),
    ("RC", "RECOVER"),
]
# Rows per Function in NIST's template (106 in all); used only to size each part's reply.
ROWS = {"GV": 31, "ID": 21, "PR": 22, "DE": 11, "RS": 13, "RC": 8}
SPLIT_NOTE = (
    "Splitting by CSF Function is a workaround, not NIST's method: SP 1353 gives one prompt for "
    "the whole answer. The same prompt and attachments are sent once per Function (GV, ID, PR, "
    "DE, RS, RC), each asking for that Function's rows only, and the answers are merged. The "
    "workbook gets a 'Prompt variant' sheet and csf-verify labels the report as a variant."
)


def _root(base_url: str) -> str:
    return base_url.split("/v1")[0].rstrip("/")


def is_local(base_url: str) -> bool:
    host = re.sub(r"^\w+://", "", base_url).split("/")[0].rsplit(":", 1)[0].strip("[]")
    return host in ("localhost", "0.0.0.0", "::1") or host.startswith("127.")


def _get(url: str, body: dict | None = None, timeout: int = 30) -> dict | None:
    """GET (or POST with a JSON body) and return JSON, or None if the server doesn't offer it."""
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(body).encode() if body is not None else None,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except Exception:
        return None


def count_tokens(base_url: str, model: str, text: str) -> tuple[int, str]:
    """(tokens, how they were counted). Exact where the server has a tokenizer endpoint
    (llama.cpp-style /tokenize), otherwise a cautious estimate."""
    root = _root(base_url)
    res = _get(root + "/tokenize", {"content": text, "model": model}, timeout=300)
    if res and isinstance(res.get("tokens"), list):
        return len(res["tokens"]), "counted by the server's tokenizer"
    # 1.4 tokens a word matched Janas's own count of this prompt (122,770 vs 122,703); a
    # characters-based rule overcounted the attachments' tables by about a third.
    return int(len(text.split()) * 1.4), "estimated (this server has no tokenizer endpoint)"


def context_window(base_url: str, model: str, num_ctx: int) -> tuple[int | None, str]:
    """(tokens, where the number came from), or (None, why) when it can't be found."""
    root = _root(base_url)
    props = _get(root + "/props")  # llama.cpp-style servers
    n = (props or {}).get("default_generation_settings", {}).get("n_ctx")
    if isinstance(n, int) and n > 0:
        return n, "the server's loaded context (/props)"
    ps = _get(root + "/api/ps")  # Ollama, model already loaded
    for m in (ps or {}).get("models", []):
        named = model in (m.get("name"), m.get("model"))
        if named and isinstance(m.get("context_length"), int):
            return m["context_length"], "Ollama's loaded context for this model (/api/ps)"
    show = _get(root + "/api/show", {"model": model})  # Ollama, the model's own maximum
    info = (show or {}).get("model_info", {})
    mx = next((v for k, v in info.items() if k.endswith(".context_length")), None)
    if isinstance(mx, int):
        return min(mx, num_ctx), (
            f"the smaller of the model's maximum ({mx:,}) and --num-ctx ({num_ctx:,}); Ollama "
            "may load less (OLLAMA_CONTEXT_LENGTH), so pass --context if you know it"
        )
    return None, "the server didn't say; pass --context N to check before running"


def model_digest(base_url: str, model: str) -> str | None:
    """Ollama's digest of the model, so a later run can tell whether a tag has moved."""
    for m in (_get(_root(base_url) + "/api/tags") or {}).get("models", []):
        if model in (m.get("name"), m.get("model")):
            return m.get("digest")
    return None


def _confirm(question: str) -> bool:
    return input(question + " [y/N] ").strip().lower() in ("y", "yes")


def preflight(a: argparse.Namespace, messages: list[dict]) -> str:
    """Count the prompt for a local model and decide how to run: "single", "split" or "stop".
    NIST's single prompt stays the default: splitting only happens on the user's yes, and a run
    that can't fit is not started without one either."""
    local = is_local(a.base_url) or a.context
    if local and not a.context:  # remembered for sizing the verification part
        a.context = context_window(a.base_url, a.model, a.num_ctx)[0]
    if a.split == "yes":
        print(SPLIT_NOTE)
        return "split"
    if a.split == "no" or not local:
        return "single"
    prompt_tokens, how = count_tokens(a.base_url, a.model, messages[-1]["content"])
    ctx, ctx_how = (
        (a.context, "--context or the server")
        if a.context
        else context_window(a.base_url, a.model, a.num_ctx)
    )
    whole = prompt_tokens + a.reply_tokens
    largest = max(ROWS.values())
    # Part 1 writes the register and later parts read it, so it counts once per part.
    part = prompt_tokens + int(a.reply_tokens * (largest / 106)) + a.register_tokens
    print(f"Prompt: about {prompt_tokens:,} tokens ({how}).")
    if ctx is None:
        print(f"Context window: unknown ({ctx_how}). Running NIST's single prompt.")
        return "single"
    print(f"Context window: {ctx:,} tokens, from {ctx_how}.")
    print(f"The whole answer needs about {whole:,} (prompt + {a.reply_tokens:,} for the reply).")
    if whole <= ctx:
        print("It fits. Running NIST's single prompt as published.")
        return "single"
    interactive = sys.stdin.isatty()
    if prompt_tokens >= ctx or part > ctx:
        if prompt_tokens >= ctx:
            print(
                "The prompt alone doesn't fit, so the model would never see the later "
                "documents. Splitting can't help, because every part sends the whole prompt."
            )
        else:
            print(
                f"Even one Function per call needs about {part:,}, so splitting won't fit either."
            )
        print("Start the server with a larger context, or use a model with a longer one.")
        if interactive and _confirm("Run NIST's single prompt anyway?"):
            return "single"
        if not interactive:
            print("Not started. Pass --split no to run it anyway.")
        return "stop"
    print("The answer is likely to be cut off before the last rows.")
    print(f"Split by CSF Function: each call needs at most about {part:,}, which fits.")
    print(SPLIT_NOTE)
    if not interactive:
        print(
            "Not started, because this isn't an interactive terminal to ask in. Rerun with "
            "--split yes to split, or --split no for NIST's single prompt."
        )
        return "stop"
    if _confirm("Split by CSF Function?"):
        return "split"
    return "single" if _confirm("Run NIST's single prompt anyway?") else "stop"


def chat(
    base_url: str,
    api_key: str | None,
    model: str,
    messages: list[dict],
    num_ctx: int,
    max_tokens: int,
    no_think: bool = False,
) -> tuple[str, dict]:
    """(answer, stats) with prompt and reply tokens, cached tokens and whether it was cut off,
    where the server reports them."""
    if no_think and "11434" in base_url:  # Ollama's native API: the only way to turn thinking off
        body = {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": False,
            "options": {"num_ctx": num_ctx, "num_predict": max_tokens, **SAMPLING},
        }
        req = urllib.request.Request(
            _root(base_url) + "/api/chat",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=6 * 3600) as r:
            res = json.load(r)
        return res["message"]["content"], {
            "prompt_tokens": res.get("prompt_eval_count"),
            "reply_tokens": res.get("eval_count"),
            "cut_off": res.get("done_reason") == "length",
        }
    body: dict = {"model": model, "messages": messages, "max_tokens": max_tokens, **SAMPLING}
    if "11434" in base_url:  # Ollama: make sure the whole input fits
        body["options"] = {"num_ctx": num_ctx}
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
        },
    )
    with urllib.request.urlopen(req, timeout=6 * 3600) as r:
        res = json.load(r)
    usage = res.get("usage") or {}
    cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens")
    if cached is None:
        cached = (res.get("timings") or {}).get("cache_n")  # llama.cpp
    return res["choices"][0]["message"]["content"], {
        "prompt_tokens": usage.get("prompt_tokens"),
        "reply_tokens": usage.get("completion_tokens"),
        "cached_tokens": cached,
        "cut_off": res["choices"][0].get("finish_reason") == "length",
    }


def _with_scope(messages: list[dict], scope: str) -> list[dict]:
    """The full run's messages unchanged, then the scope as a message of its own. The documents
    message stays byte-identical across parts, so a server that caches prompt prefixes (Janas,
    llama.cpp) reads the documents once instead of once per part."""
    return [*messages, {"role": "user", "content": scope}]


def register_block(answer: str) -> str:
    """Part 1's source register, verbatim: the table (or list) under its heading."""
    m = re.search(
        r"(?ims)^\s*(?:#+|\*\*)[^\n]*source register[^\n]*\n(.*?)(?=^\s*(?:#+|\*\*\s*\d)|\Z)",
        answer,
    )
    return (m.group(1) if m else "").strip()


def scope_text(code: str, name: str, register: str | None) -> str:
    if register is None:
        return (
            "Scope for this response: produce section 1 (Source register) in full. Produce "
            f"section 2 only for the {name} ({code}) Subcategory rows, and section 3 only for "
            "those rows. Omit section 4; it will be done after all Functions."
        )
    return (
        "Scope for this response: use exactly this source register, already produced; do not "
        f"repeat it:\n{register}\nProduce section 2 only for the {name} ({code}) Subcategory "
        "rows, and section 3 only for those rows. Omit sections 1 and 4."
    )


def block_rows(text: str) -> list[list[str]]:
    """Profile rows a model wrote as blocks instead of a table:
        GV.OC-01            (or **GV.OC-01**, ### GV.OC-01, "GV.OC-01: description")
        G: Partial - ...
        H: Strength - ...
    Returns [id, G, H] per block; a block missing G or H keeps that cell empty."""
    rows: list[list[str]] = []
    cur: list[str] | None = None
    for line in text.splitlines():
        s = re.sub(r"\*\*|__|`", "", line).strip().lstrip("#-* ").strip()
        if s.startswith("|"):
            continue
        oid = cell_id(s) if s else ""
        if ID_RE.match(oid):
            cur = [oid, "", ""]
            rows.append(cur)
            continue
        m = re.match(r"^(?:column\s+)?([GH])\s*[:\-\u2013\u2014]\s*(.*)$", s, re.I)
        if cur is not None and m:
            cur[1 if m.group(1).upper() == "G" else 2] = m.group(2).strip()
    return [r for r in rows if r[1] or r[2]]


def part_rows(text: str) -> list[list[str]]:
    """A part's profile rows, from tables and from G:/H: blocks, first occurrence of each ID."""
    rows: list[list[str]] = []
    for h, table in md_tables(text):
        if any(k in h for k in ("assumption", "source", "verification", "evidence gap")):
            continue
        rows += [c for c in table if ID_RE.match(cell_id(c[0]))]
    rows += block_rows(text)
    seen: set[str] = set()
    out = []
    for c in rows:
        oid = cell_id(c[0])
        if oid not in seen:
            seen.add(oid)
            out.append(c)
    return out


def merge(parts: dict[str, str], verification: str) -> str:
    """One answer in the full prompt's shape: part 1's register, every part's profile rows in
    template order, all assumptions rows in one table, then section 4 if it was produced."""
    first = parts[FUNCTIONS[0][0]]
    out = [
        "## 1. Source register",
        "",
        register_block(first),
        "",
        "## 2. Profile",
        "",
        "| A | G | H |",
        "|---|---|---|",
    ]
    for code, _ in FUNCTIONS:
        rows = part_rows(parts.get(code, ""))
        if code in parts and len(rows) < ROWS[code]:
            print(
                f"Warning: part {code} gave {len(rows)} of {ROWS[code]} rows; check part-{code}.md."
            )
        for cells in rows:
            cells = [cell_id(cells[0]), *[c.replace("|", "/") for c in cells[1:3]]]
            out.append("| " + " | ".join(cells + [""] * (3 - len(cells))) + " |")
    out += ["", "## 3. Assumptions and evidence gaps", ""]
    header_done = False
    for code, _ in FUNCTIONS:
        for h, rows in md_tables(parts.get(code, "")):
            if "assumption" not in h and "evidence gap" not in h:
                continue
            for i, cells in enumerate(rows):
                if i == 0 and header_done:
                    continue
                out.append("| " + " | ".join(cells) + " |")
                if i == 0:
                    out.append("|" + "---|" * len(cells))
                    header_done = True
    out += ["", "## 4. Verification", "", verification.strip()]
    return "\n".join(out) + "\n"


def run_split(a: argparse.Namespace, messages: list[dict], key: str | None) -> tuple[str, list]:
    """Six calls, one per Function, then one for section 4 if it fits. Each part is saved as it
    finishes, and a part already saved is reused, so a stopped run can resume."""
    parts: dict[str, str] = {}
    stats: list[dict] = []
    register: str | None = None
    scopes: list[str] = []
    todo = [c for c, _ in FUNCTIONS if not (a.out / f"part-{c}.md").exists()]
    if todo and is_local(a.base_url):
        # Read the documents in a request of their own first. Some local servers (Janas) can
        # resume only from the end of a whole earlier request, so without this every part would
        # read the documents again. One reply token: only the cache matters.
        t0 = time.time()
        try:
            _, st = chat(a.base_url, key, a.model, messages, a.num_ctx, 1, a.no_think)
            stats.append({"part": "read-documents", "seconds": round(time.time() - t0), **st})
            print(f"Read the documents: {stats[-1]}")
        except Exception as e:
            stats.append({"part": "read-documents", "failed": str(e)[:300]})
    for code, name in FUNCTIONS:
        scope = scope_text(code, name, register)
        scopes.append(f"### Part {code}\n\n{scope}")
        path = a.out / f"part-{code}.md"
        if path.exists():
            parts[code] = path.read_text("utf-8")
            stats.append({"part": code, "reused_from_disk": True})
        else:
            t0 = time.time()
            text, st = chat(
                a.base_url,
                key,
                a.model,
                _with_scope(messages, scope),
                a.num_ctx,
                a.max_tokens,
                a.no_think,
            )
            path.write_text(text, "utf-8")
            parts[code] = text
            stats.append({"part": code, "seconds": round(time.time() - t0), **st})
            print(f"Part {code}: {stats[-1]}")
        if register is None:
            register = register_block(parts[code])
            if not register:
                print("Warning: no source register found in part 1; later parts get none.")
    merged_so_far = merge(parts, "")
    verification = ""
    scope4 = (
        "Scope for this response: sections 1 to 3 are already produced, merged below. "
        "Produce only section 4 (Verification) for them.\n\n" + merged_so_far
    )
    vpath = a.out / "part-verification.md"
    scopes.append(
        "### Part verification\n\n" + scope4.split("\n\n")[0] + "\n\n<merged sections 1-3>"
    )
    if vpath.exists():
        verification = vpath.read_text("utf-8")
    elif a.context is None and is_local(a.base_url):
        stats.append({"part": "verification", "skipped": "context unknown; pass --context"})
    elif (
        a.context is not None
        and count_tokens(a.base_url, a.model, messages[-1]["content"] + scope4)[0] + 4000
        > a.context
    ):
        stats.append({"part": "verification", "skipped": "would not fit the context"})
    else:
        t0 = time.time()
        try:
            verification, st = chat(
                a.base_url, key, a.model, _with_scope(messages, scope4), a.num_ctx, 8000, a.no_think
            )
            vpath.write_text(verification, "utf-8")
            stats.append({"part": "verification", "seconds": round(time.time() - t0), **st})
        except Exception as e:
            stats.append({"part": "verification", "failed": str(e)[:300]})
    if stats[-1]["part"] == "verification" and "seconds" not in stats[-1]:
        # Left empty on purpose, so csf-verify reports the missing section instead of reading
        # a note of ours as the model's verification. The reason goes in the Prompt variant sheet.
        print(f"Section 4 not produced: {stats[-1]}.")
    (a.out / "SPLIT.md").write_text(
        "# Split by CSF Function: a variant of NIST's prompt\n\n" + SPLIT_NOTE + "\n\n"
        "Every part sends NIST's unmodified Use Case 2 full prompt, the placeholder line and the "
        "attachments, exactly as the single run does, followed by one scope instruction:\n\n"
        + "\n\n".join(scopes)
        + "\n\n## Parts\n\n```json\n"
        + json.dumps(stats, indent=2)
        + "\n```\n",
        "utf-8",
    )
    return merge(parts, verification), stats


def mark_variant(workbook: Path, model: str, stats: list) -> None:
    """Add the 'Prompt variant' sheet csf-verify reads to label the report."""
    wb = openpyxl.load_workbook(workbook)
    ws = wb.create_sheet("Prompt variant")
    for row in (
        ["Key", "Value"],
        ["Variant", "split-by-function"],
        ["Parts", ", ".join(c for c, _ in FUNCTIONS) + ", then verification"],
        ["Model", model],
        ["Note", SPLIT_NOTE],
        [
            "Cut off",
            ", ".join(
                s["part"] for s in stats if s.get("cut_off") and s["part"] != "read-documents"
            )
            or "none",
        ],
        [
            "Section 4",
            next(
                (
                    str(s.get("skipped") or s.get("failed") or "produced")
                    for s in stats
                    if s.get("part") == "verification"
                ),
                "not produced",
            ),
        ],
    ):
        ws.append(row)
    wb.save(workbook)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument(
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="csf-verify checkout with NIST's prompt and files (default: this one)",
    )
    ap.add_argument("--base-url", default="http://localhost:11434/v1")
    ap.add_argument("--api-key-env", default=None, help="name of the env var holding the key")
    ap.add_argument("--num-ctx", type=int, default=131072)
    ap.add_argument("--max-tokens", type=int, default=32000)
    ap.add_argument("--no-think", action="store_true", help="Ollama only: turn thinking off")
    ap.add_argument("--reconvert", action="store_true", help="only rebuild the xlsx from answer.md")
    ap.add_argument(
        "--split",
        choices=("ask", "yes", "no"),
        default="ask",
        help="split by CSF Function (a variant, not NIST's method). 'ask' (default) "
        "checks the token count first for a local model and offers the split "
        "only when the answer won't fit",
    )
    ap.add_argument(
        "--context",
        type=int,
        default=None,
        help="the model's context window in tokens, if the server doesn't report it",
    )
    ap.add_argument(
        "--reply-tokens",
        type=int,
        default=18000,
        help="tokens to allow for the whole answer when checking the fit",
    )
    ap.add_argument(
        "--register-tokens",
        type=int,
        default=1500,
        help="tokens to allow for the source register each later part repeats",
    )
    ap.add_argument("--temperature", type=float, default=0)
    ap.add_argument(
        "--seed",
        type=int,
        default=None,
        help="sampling seed; use a different one per run with --temperature above 0",
    )
    a = ap.parse_args()
    SAMPLING["temperature"] = a.temperature
    if a.seed is not None:
        SAMPLING["seed"] = a.seed
    a.out.mkdir(parents=True, exist_ok=True)
    ans = a.out / "answer.md"
    run_file = a.out / "run.json"
    if not a.reconvert:
        key = os.environ.get(a.api_key_env) if a.api_key_env else None
        messages = build_messages(a.repo)
        mode = preflight(a, messages)
        if mode == "stop":
            raise SystemExit(2)
        split = mode == "split"
        t0 = time.time()
        if split:
            text, stats = run_split(a, messages, key)
        else:
            text, st = chat(a.base_url, key, a.model, messages, a.num_ctx, a.max_tokens, a.no_think)
            stats = [{"part": "whole", **st}]
        ans.write_text(text, "utf-8")
        run_file.write_text(
            json.dumps(
                {
                    "model": a.model,
                    "base_url": a.base_url,
                    # --no-think only reaches Ollama; other servers use their own setting.
                    "think": (not a.no_think) if "11434" in a.base_url else "server setting",
                    "sampling": SAMPLING,
                    "num_ctx": a.num_ctx,
                    "prompt_sha256": hashlib.sha256(messages[0]["content"].encode()).hexdigest(),
                    "model_digest": model_digest(a.base_url, a.model),
                    "finished": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "seconds": round(time.time() - t0),
                    "prompt_variant": "split-by-function" if split else "as published",
                    "parts": stats,
                },
                indent=2,
            )
        )
        cut = [s["part"] for s in stats if s.get("cut_off") and s["part"] != "read-documents"]
        if cut:
            print("Warning: the model's answer was cut off: " + ", ".join(cut))
    split_run = (
        run_file.exists()
        and json.loads(run_file.read_text("utf-8")).get("prompt_variant") == "split-by-function"
    )
    xlsx = a.out / "analysis-uc2.xlsx"
    to_workbook(
        ans.read_text("utf-8"),
        a.repo
        / "examples/nist-sp1353-halverston/CSF 2.0 Organizational Profile Template_v1.0.xlsx",
        xlsx,
    )
    if split_run:
        mark_variant(xlsx, a.model, json.loads(run_file.read_text("utf-8")).get("parts", []))
    halverston = a.repo / "examples/nist-sp1353-halverston"
    print(
        f"Wrote {xlsx}{' (marked as a split-by-Function variant)' if split_run else ''}. "
        f"Check it with:\n"
        f"  csf-verify check {xlsx} --use-case uc2 "
        f"--sources {halverston} "
        f"--risk-register '{halverston / 'Halverston_Risk_Register_v1.0.xlsx'}' "
        f"--out {a.out / 'report'} --fail-on none"
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Measure token usage in recent OpenCode or Claude Code sessions, read-only.

    uv run session_stats.py                    # last 5 top-level sessions, every project
    uv run session_stats.py --limit 10 --dir swp-backend
    uv run session_stats.py --session ses_abc  # one session, plus its subagent sessions
    uv run session_stats.py --session ses_abc --turns   # per-turn context curve
    uv run session_stats.py --since last       # only sessions newer than the last recorded audit
    uv run session_stats.py --since last --record   # same, then record this audit's metrics
    uv run session_stats.py --until ses_abc    # only sessions created before ses_abc
    uv run session_stats.py --harness opencode # default: claude-code inside Claude Code, else opencode

--since takes `last`, a session id, or a date/time (2026-12-09 or 2026-12-09T14:30). It keeps
sessions created strictly after that point. --record appends the newest reviewed session's
timestamp and per-session metrics to state.jsonl; a later run prints them beside its own.
The session running this script (OPENCODE_SESSION_ID or CLAUDE_CODE_SESSION_ID) is left out.
Audits are recorded and compared per harness. Claude Code transcripts are read from
$CLAUDE_CONFIG_DIR/projects (default ~/.claude/projects).

Sizes are characters of tool output; tokens are roughly chars / 4.
"""

import argparse
import json
import os
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

DEFAULT_DB = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "opencode" / "opencode.db"
CLAUDE_PROJECTS = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / "projects"
DEFAULT_STATE = Path(__file__).resolve().parent.parent / "state.jsonl"
DEFAULT_LIMIT = 5
MID_SESSION_WRITE = 20_000  # cache-write tokens after turn 1 that suggest a cache miss


def connect(path):
    if not Path(path).exists():
        sys.exit(f"no OpenCode database at {path}; pass --db")
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def read_state(path, harness, dir_filter):
    if not Path(path).exists():
        return []
    recs = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    # Records written before --harness existed are all OpenCode.
    return [r for r in recs if r.get("harness", "opencode") == harness and r.get("dir") == dir_filter]


def since_ms(find_created, ref, state):
    if ref == "last":
        if not state:
            print("note: no recorded audit for this --dir yet; selecting without --since", file=sys.stderr)
            return None
        return state[-1]["watermark_ms"]
    try:
        return int(datetime.fromisoformat(ref).timestamp() * 1000)
    except ValueError:
        pass
    created = find_created(ref)
    if created is None:
        sys.exit(f"--since wants last, a session id, or a date/time; no session matches {ref!r}")
    return created


def pick_sessions(db, args, since, until):
    if args.session:
        rows = db.execute("select * from session_v2 where id like ?", (f"{args.session}%",)).fetchall()
    else:
        sql = "select * from session_v2 where parent_id is null"
        params = []
        current = os.environ.get("OPENCODE_SESSION_ID")
        if current:
            sql += " and id != ?"
            params.append(current)
        if since is not None:
            sql += " and time_created > ?"
            params.append(since)
        if until is not None:
            sql += " and time_created < ?"
            params.append(until)
        if args.dir:
            sql += " and directory like ?"
            params.append(f"%{args.dir}%")
        sql += " order by time_created desc limit ?"
        params.append(args.limit or (-1 if since is not None or until is not None else DEFAULT_LIMIT))
        rows = db.execute(sql, params).fetchall()
    require(rows, since)
    return rows


def require(rows, since):
    if not rows:
        sys.exit("no new sessions since the last audit" if since is not None else "no sessions matched")


def children_of(db, ids):
    marks = ",".join("?" * len(ids))
    return db.execute(f"select * from session_v2 where parent_id in ({marks})", ids).fetchall()


def total_tokens(s):
    return s["tokens_input"] + s["tokens_output"] + s["tokens_cache_read"] + s["tokens_cache_write"]


def model_name(s):
    try:
        return json.loads(s["model"])["id"]
    except (TypeError, ValueError, KeyError):
        return "?"


def turns(db, sid):
    out = []
    for r in db.execute(
        "select seq, data from session_message where session_id = ? and type = 'assistant' order by seq", (sid,)
    ):
        d = json.loads(r["data"])
        t = d.get("tokens") or {}
        cache = t.get("cache") or {}
        out.append(
            {
                "seq": r["seq"],
                "input": t.get("input", 0),
                "output": t.get("output", 0),
                "reasoning": t.get("reasoning", 0),
                "read": cache.get("read", 0),
                "write": cache.get("write", 0),
            }
        )
    for t in out:
        t["context"] = t["input"] + t["read"] + t["write"]
    return out


def content_chars(content):
    if isinstance(content, list):
        return sum(len(c.get("text", "")) for c in content if isinstance(c, dict))
    return len(content) if isinstance(content, str) else 0


def tool_target(name, inp):
    if not isinstance(inp, dict):
        return ""
    for key in ("command", "path", "filePath", "file_path", "url", "pattern", "query", "skill", "name", "id"):
        if key in inp:
            return str(inp[key]).replace("\n", " ")[:110]
    return json.dumps(inp)[:110]


def tool_calls(db, sid):
    out = []
    for r in db.execute(
        "select m.seq, p.data from session_part p join session_message m on m.id = p.message_id "
        "where p.session_id = ? and p.type = 'tool' order by m.seq, p.ordinal",
        (sid,),
    ):
        d = json.loads(r["data"])
        state = d.get("state") or {}
        out.append(
            {
                "seq": r["seq"],
                "tool": d.get("name", "?"),
                "chars": content_chars(state.get("content")),
                "target": tool_target(d.get("name"), state.get("input")),
                "status": state.get("status"),
            }
        )
    return out


def claude_session(path, parent_id):
    """One transcript file as a session row plus its turns, tool calls and compactions."""
    created = directory = title = model = None
    usage, calls, seqs = {}, {}, {}
    compacted = 0
    with open(path) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue  # a session still being written can end mid-line
            kind = d.get("type")
            if created is None and d.get("timestamp"):
                created = int(datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).timestamp() * 1000)
            directory = directory or d.get("cwd")
            if kind in ("ai-title", "custom-title"):
                title = d.get("customTitle") or d.get("aiTitle") or title
            if kind == "system" and d.get("subtype") == "compact_boundary":
                compacted += 1
            msg = d.get("message")
            if not isinstance(msg, dict):
                continue
            content = msg.get("content")
            blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
            if kind == "assistant" and msg.get("usage") and msg.get("model") != "<synthetic>":
                # One API response spans several lines that repeat its usage: keep one per message id.
                seq = seqs.setdefault(msg["id"], len(seqs) + 1)
                usage[msg["id"]] = msg["usage"]
                model = msg.get("model")
                for b in blocks:
                    if b.get("type") == "tool_use":
                        calls[b["id"]] = {
                            "seq": seq,
                            "tool": b.get("name", "?"),
                            "chars": 0,
                            "target": tool_target(b.get("name"), b.get("input")),
                            "status": None,
                        }
            elif kind == "user":
                for b in blocks:
                    call = calls.get(b.get("tool_use_id"))
                    if b.get("type") == "tool_result" and call:
                        call["chars"] = content_chars(b.get("content"))
                        call["status"] = "error" if b.get("is_error") else "completed"

    turn_list = []
    for mid, u in usage.items():
        thinking = (u.get("output_tokens_details") or {}).get("thinking_tokens", 0)
        t = {
            "seq": seqs[mid],
            "input": u.get("input_tokens", 0),
            "output": u.get("output_tokens", 0) - thinking,
            "reasoning": thinking,
            "read": u.get("cache_read_input_tokens", 0),
            "write": u.get("cache_creation_input_tokens", 0),
        }
        t["context"] = t["input"] + t["read"] + t["write"]
        turn_list.append(t)
    row = {
        "id": path.stem,
        "parent_id": parent_id,
        "title": title,
        "directory": directory or "?",
        "model": json.dumps({"id": model or "?"}),
        "time_created": created or 0,
        **{
            f"tokens_{name}": sum(t[key] for t in turn_list)
            for name, key in [
                ("input", "input"),
                ("output", "output"),
                ("reasoning", "reasoning"),
                ("cache_read", "read"),
                ("cache_write", "write"),
            ]
        },
    }
    data = {
        "turns": turn_list,
        "tools": list(calls.values()),
        "compactions": f"{compacted}/0",
        "child": parent_id is not None,
    }
    return row, data


def load_claude(root):
    """Every transcript under the projects folder, as ({id: row}, {id: data})."""
    if not root.is_dir():
        sys.exit(f"no Claude Code transcripts at {root}")
    files = [(p, None) for p in root.glob("*/*.jsonl")]
    files += [(p, p.parent.parent.name) for p in root.glob("*/*/subagents/**/*.jsonl")]
    rows, data = {}, {}
    # A moved session can leave a copy under two projects: the larger file is read last and wins.
    for path, parent in sorted(files, key=lambda x: x[0].stat().st_size):
        row, d = claude_session(path, parent)
        if d["turns"]:
            rows[row["id"]], data[row["id"]] = row, d
    return rows, data


def pick_claude(rows, args, since, until):
    if args.session:
        picked = [r for r in rows.values() if r["id"].startswith(args.session)]
    else:
        current = os.environ.get("CLAUDE_CODE_SESSION_ID")
        picked = [
            r
            for r in rows.values()
            if r["parent_id"] is None
            and r["id"] != current
            and (since is None or r["time_created"] > since)
            and (until is None or r["time_created"] < until)
            and (not args.dir or args.dir.lower() in r["directory"].lower())
        ]
        picked.sort(key=lambda r: -r["time_created"])
        limit = args.limit or (None if since is not None or until is not None else DEFAULT_LIMIT)
        picked = picked[:limit]
    require(picked, since)
    return picked


def table(headers, rows):
    rows = [[str(c) for c in r] for r in rows]
    widths = [max(len(h), *(len(r[i]) for r in rows)) if rows else len(h) for i, h in enumerate(headers)]
    print("  ".join(h.ljust(w) for h, w in zip(headers, widths)))
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r, widths)))


def k(n):
    return f"{n / 1000:.1f}k" if abs(n) >= 1000 else str(int(n))


def section(title):
    print(f"\n## {title}")


def report_sessions(sessions, kids, per_session):
    section("Sessions (tokens: in / out / reasoning / cache-read / cache-write)")
    kid_tokens = defaultdict(lambda: [0, 0])
    for c in kids:
        kid_tokens[c["parent_id"]][0] += 1
        kid_tokens[c["parent_id"]][1] += total_tokens(c)
    rows = []
    for s in sessions:
        ts = per_session[s["id"]]["turns"]
        ctx = [t["context"] for t in ts]
        rows.append(
            [
                s["id"][:16],
                (s["title"] or "")[:34],
                Path(s["directory"]).name,
                model_name(s),
                len(ts),
                k(ctx[0]) if ctx else "-",
                k(max(ctx)) if ctx else "-",
                k(s["tokens_input"]),
                k(s["tokens_output"]),
                k(s["tokens_reasoning"]),
                k(s["tokens_cache_read"]),
                k(s["tokens_cache_write"]),
                f"{kid_tokens[s['id']][0]} / {k(kid_tokens[s['id']][1])}",
            ]
        )
    table(
        ["id", "title", "repo", "model", "turns", "ctx@1", "ctx peak", "in", "out", "reason", "c-read", "c-write", "subagents / tok"],
        rows,
    )
    print("ctx@1 = context size on the first model call: system prompt + tools + AGENTS.md + skills + first prompt.")


def report_tools(per_session):
    section("Tool output by tool (all selected sessions, chars)")
    agg = defaultdict(lambda: [0, 0, 0, 0])
    for ps in per_session.values():
        for c in ps["tools"]:
            a = agg[c["tool"]]
            a[0] += 1
            a[1] += c["chars"]
            a[2] = max(a[2], c["chars"])
            a[3] += c["status"] == "error"
    rows = sorted(agg.items(), key=lambda kv: -kv[1][1])
    table(
        ["tool", "calls", "total chars", "~tokens", "max chars", "errors"],
        [[t, a[0], k(a[1]), k(a[1] // 4), k(a[2]), a[3]] for t, a in rows],
    )


def report_largest(per_session, top):
    section(f"Largest {top} tool outputs")
    calls = [(sid, c) for sid, ps in per_session.items() for c in ps["tools"]]
    calls.sort(key=lambda x: -x[1]["chars"])
    table(
        ["session", "turn seq", "tool", "chars", "target"],
        [[sid[:16], c["seq"], c["tool"], k(c["chars"]), c["target"]] for sid, c in calls[:top]],
    )


def report_repeats(per_session, top):
    section("Repeated calls within a session (same tool + target, 2+ times)")
    rows = []
    for sid, ps in per_session.items():
        seen = defaultdict(list)
        for c in ps["tools"]:
            if c["target"] and c["tool"].lower() not in ("question", "askuserquestion", "skill", "subagent", "agent", "write"):
                seen[(c["tool"], c["target"])].append(c["chars"])
        for (tool, target), sizes in seen.items():
            if len(sizes) > 1:
                rows.append((sum(sizes), [sid[:16], tool, len(sizes), k(sum(sizes)), target]))
    rows.sort(key=lambda r: -r[0])
    if rows:
        table(["session", "tool", "times", "total chars", "target"], [r for _, r in rows[:top]])
    else:
        print("none")


def report_cache(per_session):
    section(f"Cache misses: turns after the first writing >{k(MID_SESSION_WRITE)} cache tokens")
    rows = []
    for sid, ps in per_session.items():
        ts = ps["turns"][1:]
        big = [t for t in ts if t["write"] > MID_SESSION_WRITE]
        if big:
            rows.append([sid[:16], len(big), k(sum(t["write"] for t in big)), ", ".join(str(t["seq"]) for t in big[:8])])
    if rows:
        table(["session", "turns", "cache-write tokens", "message seq (first 8)"], rows)
    else:
        print("none")


def report_growth(per_session):
    section("Context growth (tokens carried per model call)")
    rows = []
    for sid, ps in per_session.items():
        ctx = [t["context"] for t in ps["turns"]]
        if not ctx:
            continue
        reread = sum(t["read"] for t in ps["turns"])
        label = sid[:16] + (" (subagent)" if ps["child"] else "")
        rows.append(
            [label, len(ctx), k(ctx[0]), k(int(statistics.median(ctx))), k(max(ctx)), k(reread), ps["compactions"]]
        )
    table(["session", "turns", "first", "median", "peak", "cache re-read total", "compactions (ok/failed)"], rows)


def report_reasoning(per_session):
    section("Output split")
    rows = []
    for sid, ps in per_session.items():
        out = sum(t["output"] for t in ps["turns"])
        rea = sum(t["reasoning"] for t in ps["turns"])
        if out or rea:
            rows.append([sid[:16], k(out), k(rea), f"{rea / (out + rea):.0%}" if out + rea else "-"])
    table(["session", "output", "reasoning", "reasoning share"], rows)


def report_turns(per_session):
    for sid, ps in per_session.items():
        section(f"Per-turn context: {sid}")
        table(
            ["seq", "context", "fresh in", "cache-read", "cache-write", "out", "reason"],
            [[t["seq"], k(t["context"]), t["input"], k(t["read"]), k(t["write"]), t["output"], t["reasoning"]] for t in ps["turns"]],
        )


def compactions(db, sid):
    ok = failed = 0
    for r in db.execute("select data from session_message where session_id = ? and type = 'compaction'", (sid,)):
        if json.loads(r["data"]).get("status") == "failed":
            failed += 1
        else:
            ok += 1
    return f"{ok}/{failed}"


def metrics(sessions, kids, per_session):
    """Per-session figures that stay comparable when the number of sessions differs."""
    n = len(sessions)
    tops = [per_session[s["id"]] for s in sessions]
    with_turns = [ps["turns"] for ps in tops if ps["turns"]]
    miss = [t for ts in with_turns for t in ts[1:] if t["write"] > MID_SESSION_WRITE]
    out = sum(t["output"] for ts in with_turns for t in ts)
    rea = sum(t["reasoning"] for ts in with_turns for t in ts)
    tool_chars = sum(c["chars"] for ps in tops for c in ps["tools"])
    return {
        "sessions": n,
        "ctx_first_median": int(statistics.median(ts[0]["context"] for ts in with_turns)) if with_turns else 0,
        "ctx_peak_median": int(statistics.median(max(t["context"] for t in ts) for ts in with_turns)) if with_turns else 0,
        "cache_read_per_session": sum(s["tokens_cache_read"] for s in sessions) // n,
        "cache_write_per_session": sum(s["tokens_cache_write"] for s in sessions) // n,
        "miss_turns_per_session": round(len(miss) / n, 2),
        "miss_write_per_session": sum(t["write"] for t in miss) // n,
        "output_per_session": out // n,
        "reasoning_share": round(rea / (out + rea), 3) if out + rea else 0,
        "tool_output_tokens_per_session": tool_chars // 4 // n,
        "subagent_sessions": len(kids),
        "subagent_models": dict(Counter(model_name(c).removeprefix("bedrock.").removeprefix("claude-") for c in kids)),
    }


COMPARE_ROWS = [
    ("sessions", "sessions"),
    ("ctx_first_median", "ctx@1 (median)"),
    ("ctx_peak_median", "ctx peak (median)"),
    ("cache_read_per_session", "cache-read / session"),
    ("cache_write_per_session", "cache-write / session"),
    ("miss_turns_per_session", "cache-miss turns / session"),
    ("miss_write_per_session", "cache-miss write / session"),
    ("output_per_session", "output / session"),
    ("reasoning_share", "reasoning share"),
    ("tool_output_tokens_per_session", "tool output tokens / session"),
    ("subagent_sessions", "subagent sessions"),
    ("subagent_models", "subagent models"),
]


def show(v):
    if isinstance(v, dict):
        return " ".join(f"{m}:{c}" for m, c in sorted(v.items())) or "-"
    return str(v) if isinstance(v, float) else k(v)


def report_compare(prev, now):
    section(f"Compared with the last recorded audit ({prev['recorded'][:10]}, {prev['last_session'][:16]} newest)")
    rows = []
    for key, label in COMPARE_ROWS:
        a, b = prev["metrics"].get(key), now[key]
        if key == "reasoning_share":
            a_s, b_s = (f"{a:.0%}" if a is not None else "-"), f"{b:.0%}"
        else:
            a_s, b_s = (show(a) if a is not None else "-"), show(b)
        change = ""
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a and key != "sessions":
            change = f"{(b - a) / a:+.0%}"
        rows.append([label, a_s, b_s, change])
    table(["metric", "last audit", "now", "change"], rows)


def record(path, args, sessions, now):
    newest = max(sessions, key=lambda s: s["time_created"])
    rec = {
        "recorded": datetime.now().astimezone().isoformat(timespec="seconds"),
        "harness": args.harness,
        "dir": args.dir,
        "watermark_ms": newest["time_created"],
        "last_session": newest["id"],
        "metrics": now,
    }
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(f"\nrecorded: {newest['id'][:16]} is the newest session covered; next `--since last` starts after it ({path})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument(
        "--harness",
        choices=["claude-code", "opencode"],
        default="claude-code" if os.environ.get("CLAUDECODE") else "opencode",
    )
    ap.add_argument("--db", default=str(DEFAULT_DB), help="OpenCode database")
    ap.add_argument("--state", default=str(DEFAULT_STATE), help="file holding recorded audits")
    ap.add_argument("--limit", type=int, help=f"top-level sessions to analyse (default {DEFAULT_LIMIT}; all with --since)")
    ap.add_argument("--since", help="last, a session id, or a date/time: only sessions created after it")
    ap.add_argument("--until", help="same forms as --since: only sessions created before it")
    ap.add_argument("--record", action="store_true", help="append this audit's watermark and metrics to the state file")
    ap.add_argument("--dir", help="only sessions whose directory contains this text")
    ap.add_argument("--session", help="analyse one session id")
    ap.add_argument("--top", type=int, default=12, help="rows in the largest/repeat lists")
    ap.add_argument("--turns", action="store_true", help="print the per-turn context curve")
    args = ap.parse_args()
    if args.record and args.session:
        sys.exit("--record needs a selection by --since/--limit/--dir, not --session")

    state = read_state(args.state, args.harness, args.dir)
    if args.harness == "claude-code":
        source = CLAUDE_PROJECTS
        rows, data = load_claude(source)

        def find_created(ref):
            return next((r["time_created"] for r in rows.values() if r["id"].startswith(ref)), None)

    else:
        source = args.db
        db = connect(args.db)

        def find_created(ref):
            row = db.execute("select time_created from session_v2 where id like ?", (f"{ref}%",)).fetchone()
            return row[0] if row else None

    since = since_ms(find_created, args.since, state) if args.since else None
    until = since_ms(find_created, args.until, state) if args.until else None
    if args.harness == "claude-code":
        sessions = pick_claude(rows, args, since, until)
        picked = {s["id"] for s in sessions}
        kids = [r for r in rows.values() if r["parent_id"] in picked]
        per_session = {s["id"]: data[s["id"]] for s in [*sessions, *kids]}
    else:
        sessions = pick_sessions(db, args, since, until)
        kids = children_of(db, [s["id"] for s in sessions])
        per_session = {}
        for s in [*sessions, *kids]:
            per_session[s["id"]] = {
                "turns": turns(db, s["id"]),
                "tools": tool_calls(db, s["id"]),
                "compactions": compactions(db, s["id"]),
                "child": s["parent_id"] is not None,
            }

    print(f"{len(sessions)} sessions + {len(kids)} subagent sessions from {source}")
    report_sessions(sessions, kids, per_session)
    report_growth(per_session)
    report_tools(per_session)
    report_largest(per_session, args.top)
    report_repeats(per_session, args.top)
    report_cache(per_session)
    report_reasoning(per_session)
    if args.turns:
        report_turns(per_session)
    if not args.session:
        now = metrics(sessions, kids, per_session)
        if state:
            report_compare(state[-1], now)
        if args.record:
            record(args.state, args, sessions, now)


if __name__ == "__main__":
    main()

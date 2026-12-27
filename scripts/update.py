#!/usr/bin/env python3
"""CLI helper to update CS concepts/questions CSVs and rebuild interactive HTML tables.

Examples:
  # Update a concept row and rebuild full-stack-cs-concepts.html
  python3 scripts/update.py concept 22 --rating 4 --status 能应用 --note "要点..."

  # Update mastery status of an existing question and rebuild classic-cs-questions.html
  python3 scripts/update.py question Q06 --mastery 已掌握

  # Add a single classic question
  python3 scripts/update.py add-question --id Q16 --rank 5 --priority P0 \
    --category 网络协议与通信 --concept "连接池、超时、重试与背压" --kind 故障场景 --difficulty 高 \
    --scenario "..." --root-cause "..." --solution "..." --mastery 已掌握

  # Batch upsert questions from JSON via stdin (avoids shell escaping)
  python3 scripts/update.py add-questions --stdin < questions.json

  # Rebuild both HTML files from CSVs
  python3 scripts/update.py rebuild
"""

import argparse
import csv
import datetime as dt
import json
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT = SCRIPTS_DIR.parent
CONCEPTS_CSV = ROOT / "full-stack-cs-concepts.csv"
QUESTIONS_CSV = ROOT / "classic-cs-questions.csv"

VALID_RATINGS = {"", "0", "1", "2", "3", "4", "5"}
VALID_STATUSES = {"未开始", "学习中", "能应用", "能讲解"}
VALID_MASTERY = {"未作答", "需复习", "已掌握"}
VALID_DIFFICULTY = {"低", "中", "高"}

sys.path.insert(0, str(SCRIPTS_DIR))
import build_html  # noqa: E402
import build_questions  # noqa: E402


def read_csv(path: Path) -> list[list[str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def write_csv(path: Path, rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)


def cmd_concept(args: argparse.Namespace) -> None:
    rows = read_csv(CONCEPTS_CSV)
    h = rows[0]
    i_rank = h.index("总排名")
    i_rating = h.index("自评(0-5)")
    i_status = h.index("掌握状态")
    i_notes = h.index("备注")

    target = str(args.rank)
    found = None
    for r in rows[1:]:
        if r[i_rank] == target:
            found = r
            break
    if found is None:
        sys.exit(f"Concept rank #{target} not found in {CONCEPTS_CSV.name}")

    if args.rating is not None:
        if args.rating not in VALID_RATINGS:
            sys.exit(f"Invalid rating {args.rating!r}; expected 0..5 or empty")
        found[i_rating] = args.rating
    if args.status is not None:
        if args.status not in VALID_STATUSES:
            sys.exit(f"Invalid status {args.status!r}; expected {sorted(VALID_STATUSES)}")
        found[i_status] = args.status
    if args.note is not None:
        found[i_notes] = args.note
    elif args.append_note:
        found[i_notes] = f"{found[i_notes]}; {args.append_note}" if found[i_notes] else args.append_note

    write_csv(CONCEPTS_CSV, rows)
    print(f"Updated #{target} {found[h.index('概念')]}: rating={found[i_rating]!r}, status={found[i_status]!r}")
    if not args.no_build:
        build_html.main()


def cmd_question(args: argparse.Namespace) -> None:
    rows = read_csv(QUESTIONS_CSV)
    h = rows[0]
    i_id = h.index("题号")
    i_mastery = h.index("掌握情况")
    i_date = h.index("复习日期")

    found = None
    for r in rows[1:]:
        if r[i_id] == args.id:
            found = r
            break
    if found is None:
        sys.exit(f"Question {args.id} not found in {QUESTIONS_CSV.name}")

    if args.mastery is not None:
        if args.mastery not in VALID_MASTERY:
            sys.exit(f"Invalid mastery {args.mastery!r}; expected {sorted(VALID_MASTERY)}")
        found[i_mastery] = args.mastery
    if args.date is not None:
        found[i_date] = args.date
    elif args.mastery is not None:
        found[i_date] = dt.date.today().isoformat()

    write_csv(QUESTIONS_CSV, rows)
    print(f"Updated {args.id}: mastery={found[i_mastery]!r}, date={found[i_date]!r}")
    if not args.no_build:
        build_questions.main()


def _upsert_questions(items: list[dict], no_build: bool) -> None:
    rows = read_csv(QUESTIONS_CSV)
    h = rows[0]
    idx_by_id = {r[0]: i for i, r in enumerate(rows[1:], start=1)}

    today = dt.date.today().isoformat()
    added = 0
    updated = 0
    for item in items:
        qid = str(item["id"]).strip()
        mastery = str(item.get("mastery", "未作答")).strip()
        if mastery not in VALID_MASTERY:
            sys.exit(f"Invalid mastery {mastery!r} for {qid}")
        difficulty = str(item.get("difficulty", "中")).strip()
        if difficulty not in VALID_DIFFICULTY:
            sys.exit(f"Invalid difficulty {difficulty!r} for {qid}")

        record = [
            qid,
            str(item["rank"]).strip(),
            str(item["priority"]).strip(),
            str(item["category"]).strip(),
            str(item["concept"]).strip(),
            str(item["kind"]).strip(),
            difficulty,
            str(item["scenario"]).strip(),
            str(item["root_cause"]).strip(),
            str(item["solution"]).strip(),
            mastery,
            str(item.get("date", today)).strip(),
        ]
        if len(record) != len(h):
            sys.exit(f"Column count mismatch for {qid}: got {len(record)}, expected {len(h)}")

        if qid in idx_by_id:
            rows[idx_by_id[qid]] = record
            updated += 1
        else:
            rows.append(record)
            idx_by_id[qid] = len(rows) - 1
            added += 1

    write_csv(QUESTIONS_CSV, rows)
    print(f"Questions CSV saved: +{added} added, {updated} updated, {len(rows) - 1} total")
    if not no_build:
        build_questions.main()


def cmd_add_question(args: argparse.Namespace) -> None:
    item = {
        "id": args.id,
        "rank": args.rank,
        "priority": args.priority,
        "category": args.category,
        "concept": args.concept,
        "kind": args.kind,
        "difficulty": args.difficulty,
        "scenario": args.scenario,
        "root_cause": args.root_cause,
        "solution": args.solution,
        "mastery": args.mastery,
        "date": args.date or dt.date.today().isoformat(),
    }
    _upsert_questions([item], args.no_build)


def cmd_add_questions(args: argparse.Namespace) -> None:
    if args.file:
        raw = Path(args.file).read_text(encoding="utf-8")
    elif args.stdin:
        raw = sys.stdin.read()
    else:
        sys.exit("Specify --file <path> or --stdin")

    data = json.loads(raw)
    items = data if isinstance(data, list) else [data]
    _upsert_questions(items, args.no_build)


def cmd_rebuild(_: argparse.Namespace) -> None:
    build_html.main()
    build_questions.main()


def main() -> None:
    parser = argparse.ArgumentParser(description="Update CS study CSVs and rebuild HTML tables.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_c = sub.add_parser("concept", help="Update a concept row by 总排名")
    p_c.add_argument("rank", type=int, help="总排名 (e.g. 22)")
    p_c.add_argument("--rating", help="自评(0-5), or empty string")
    p_c.add_argument("--status", help="掌握状态: 未开始|学习中|能应用|能讲解")
    p_c.add_argument("--note", help="Replace 备注")
    p_c.add_argument("--append-note", help="Append text to existing 备注")
    p_c.add_argument("--no-build", action="store_true", help="Skip rebuilding HTML")
    p_c.set_defaults(func=cmd_concept)

    p_q = sub.add_parser("question", help="Update an existing question's mastery/date")
    p_q.add_argument("id", help="题号 (e.g. Q06)")
    p_q.add_argument("--mastery", help="掌握情况: 未作答|需复习|已掌握")
    p_q.add_argument("--date", help="复习日期 (YYYY-MM-DD)")
    p_q.add_argument("--no-build", action="store_true", help="Skip rebuilding HTML")
    p_q.set_defaults(func=cmd_question)

    p_aq = sub.add_parser("add-question", help="Add or overwrite a single classic question")
    p_aq.add_argument("--id", required=True)
    p_aq.add_argument("--rank", type=int, required=True)
    p_aq.add_argument("--priority", required=True)
    p_aq.add_argument("--category", required=True)
    p_aq.add_argument("--concept", required=True)
    p_aq.add_argument("--kind", required=True)
    p_aq.add_argument("--difficulty", default="中")
    p_aq.add_argument("--scenario", required=True)
    p_aq.add_argument("--root-cause", dest="root_cause", required=True)
    p_aq.add_argument("--solution", required=True)
    p_aq.add_argument("--mastery", default="未作答")
    p_aq.add_argument("--date")
    p_aq.add_argument("--no-build", action="store_true")
    p_aq.set_defaults(func=cmd_add_question)

    p_aqs = sub.add_parser("add-questions", help="Batch upsert classic questions from JSON")
    src = p_aqs.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", help="Path to JSON file containing list of question objects")
    src.add_argument("--stdin", action="store_true", help="Read JSON from stdin")
    p_aqs.add_argument("--no-build", action="store_true")
    p_aqs.set_defaults(func=cmd_add_questions)

    p_r = sub.add_parser("rebuild", help="Rebuild both HTML tables from CSVs")
    p_r.set_defaults(func=cmd_rebuild)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build a standalone, zero-dependency interactive HTML viewer/editor from full-stack-cs-concepts.csv."""

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "full-stack-cs-concepts.csv"
HTML_PATH = ROOT / "full-stack-cs-concepts.html"

HEADERS = [
    "总排名",
    "优先级",
    "重要性分(1-5)",
    "分类序号",
    "分类",
    "概念",
    "偏向",
    "核心价值 / 典型场景",
    "自评(0-5)",
    "掌握状态",
    "备注",
]

PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
STATUS_OPTIONS = ["未开始", "学习中", "能应用", "能讲解"]
STATUS_ORDER = {s: i for i, s in enumerate(STATUS_OPTIONS)}


def load_rows() -> list[dict]:
    rows = []
    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(
                {
                    "rank": int(r["总排名"]),
                    "priority": r["优先级"].strip(),
                    "score": int(r["重要性分(1-5)"]),
                    "catRank": int(r["分类序号"]),
                    "category": r["分类"].strip(),
                    "concept": r["概念"].strip(),
                    "side": r["偏向"].strip(),
                    "why": r["核心价值 / 典型场景"].strip(),
                    "rating": r["自评(0-5)"].strip(),
                    "status": r["掌握状态"].strip() or "未开始",
                    "notes": r["备注"].strip(),
                }
            )
    return rows


def render_row_html(r: dict) -> str:
    rank = r["rank"]
    pri = html.escape(r["priority"])
    score = r["score"]
    cat_rank = r["catRank"]
    cat = html.escape(r["category"])
    concept = html.escape(r["concept"])
    side = html.escape(r["side"])
    why = html.escape(r["why"])
    rating = r["rating"]
    rating_sort = rating if rating != "" else "99"
    status = r["status"] if r["status"] in STATUS_OPTIONS else "未开始"
    status_sort = STATUS_ORDER.get(status, 0)
    notes = html.escape(r["notes"])

    rating_opts = ['<option value="">-</option>'] + [
        f'<option value="{i}"{" selected" if rating == str(i) else ""}>{i}</option>'
        for i in range(6)
    ]
    status_opts = [
        f'<option value="{html.escape(s)}"{" selected" if status == s else ""}>{html.escape(s)}</option>'
        for s in STATUS_OPTIONS
    ]

    return f"""        <tr data-rank="{rank}" data-priority="{pri}" data-cat-rank="{cat_rank}" data-category="{cat}" data-side="{side}" data-status="{html.escape(status)}" data-rating="{html.escape(rating)}">
          <td class="col-rank" data-value="{rank}">{rank}</td>
          <td class="col-pri" data-value="{PRIORITY_ORDER.get(r['priority'], 9)}"><span class="badge pri-{pri.lower()}">{pri}</span></td>
          <td class="col-score" data-value="{score}">{score}</td>
          <td class="col-cat" data-value="{cat_rank:02d}-{cat}">{cat}</td>
          <th scope="row" class="col-concept" data-value="{concept}">{concept}</th>
          <td class="col-side" data-value="{side}"><span class="chip-side side-{side}">{side}</span></td>
          <td class="col-why">{why}</td>
          <td class="col-rating" data-value="{rating_sort}">
            <select class="cell-select rating-select" aria-label="{concept} 自评">
              {''.join(rating_opts)}
            </select>
          </td>
          <td class="col-status" data-value="{status_sort}">
            <select class="cell-select status-select status-{html.escape(status)}" aria-label="{concept} 掌握状态">
              {''.join(status_opts)}
            </select>
          </td>
          <td class="col-notes">
            <input type="text" class="cell-input notes-input" value="{notes}" placeholder="记录要点或链接…" aria-label="{concept} 备注">
          </td>
        </tr>"""


def build_html(rows: list[dict]) -> str:
    categories = sorted({(r["catRank"], r["category"]) for r in rows})
    sides = ["通用", "后端", "前端", "基建"]

    cat_options = "\n".join(
        f'              <option value="{html.escape(name)}">{idx}. {html.escape(name)}</option>'
        for idx, name in categories
    )
    side_options = "\n".join(
        f'              <option value="{html.escape(s)}">{html.escape(s)}</option>'
        for s in sides
    )
    tbody_html = "\n".join(render_row_html(r) for r in rows)
    seed_json = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    try {{
      var stored = localStorage.getItem("cs-table-color-scheme");
      if (stored === "light" || stored === "dark") {{
        document.querySelector('meta[name="color-scheme"]').content = stored;
      }}
    }} catch (e) {{}}
  </script>
  <title>全栈专家 CS 核心概念清单</title>
  <style>
    :root {{
      --bg-light: #f6f7f9;
      --bg-dark: #0f1115;
      --surface-light: #ffffff;
      --surface-dark: #161a22;
      --surface-2-light: #f0f2f5;
      --surface-2-dark: #1d222c;
      --border-light: #e2e6ed;
      --border-dark: #2a3140;
      --text-light: #16191f;
      --text-dark: #e8ecf2;
      --muted-light: #5c6573;
      --muted-dark: #98a2b3;
      --accent-light: #2563eb;
      --accent-dark: #60a5fa;
      --accent-soft-light: #eff6ff;
      --accent-soft-dark: #172554;
      --ok-light: #15803d;
      --ok-dark: #4ade80;
      --ok-bg-light: #dcfce7;
      --ok-bg-dark: #14532d;
      --warn-light: #b45309;
      --warn-dark: #fbbf24;
      --warn-bg-light: #fef3c7;
      --warn-bg-dark: #451a03;
      --p0-fg-light: #991b1b;
      --p0-fg-dark: #fca5a5;
      --p0-bg-light: #fee2e2;
      --p0-bg-dark: #450a0a;
      --p1-fg-light: #92400e;
      --p1-fg-dark: #fcd34d;
      --p1-bg-light: #fef3c7;
      --p1-bg-dark: #451a03;
      --p2-fg-light: #1e40af;
      --p2-fg-dark: #93c5fd;
      --p2-bg-light: #dbeafe;
      --p2-bg-dark: #172554;
      --p3-fg-light: #374151;
      --p3-fg-dark: #d1d5db;
      --p3-bg-light: #e5e7eb;
      --p3-bg-dark: #1f2937;

      --bg: var(--bg-light);
      --surface: var(--surface-light);
      --surface-2: var(--surface-2-light);
      --border: var(--border-light);
      --text: var(--text-light);
      --muted: var(--muted-light);
      --accent: var(--accent-light);
      --accent-soft: var(--accent-soft-light);
      --ok: var(--ok-light);
      --ok-bg: var(--ok-bg-light);
      --warn: var(--warn-light);
      --warn-bg: var(--warn-bg-light);
      --p0-fg: var(--p0-fg-light);
      --p0-bg: var(--p0-bg-light);
      --p1-fg: var(--p1-fg-light);
      --p1-bg: var(--p1-bg-light);
      --p2-fg: var(--p2-fg-light);
      --p2-bg: var(--p2-bg-light);
      --p3-fg: var(--p3-fg-light);
      --p3-bg: var(--p3-bg-light);

      color-scheme: light dark;
    }}

    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: var(--bg-dark);
        --surface: var(--surface-dark);
        --surface-2: var(--surface-2-dark);
        --border: var(--border-dark);
        --text: var(--text-dark);
        --muted: var(--muted-dark);
        --accent: var(--accent-dark);
        --accent-soft: var(--accent-soft-dark);
        --ok: var(--ok-dark);
        --ok-bg: var(--ok-bg-dark);
        --warn: var(--warn-dark);
        --warn-bg: var(--warn-bg-dark);
        --p0-fg: var(--p0-fg-dark);
        --p0-bg: var(--p0-bg-dark);
        --p1-fg: var(--p1-fg-dark);
        --p1-bg: var(--p1-bg-dark);
        --p2-fg: var(--p2-fg-dark);
        --p2-bg: var(--p2-bg-dark);
        --p3-fg: var(--p3-fg-dark);
        --p3-bg: var(--p3-bg-dark);
      }}
    }}

    @supports (color: light-dark(white, black)) {{
      :root {{
        --bg: light-dark(var(--bg-light), var(--bg-dark));
        --surface: light-dark(var(--surface-light), var(--surface-dark));
        --surface-2: light-dark(var(--surface-2-light), var(--surface-2-dark));
        --border: light-dark(var(--border-light), var(--border-dark));
        --text: light-dark(var(--text-light), var(--text-dark));
        --muted: light-dark(var(--muted-light), var(--muted-dark));
        --accent: light-dark(var(--accent-light), var(--accent-dark));
        --accent-soft: light-dark(var(--accent-soft-light), var(--accent-soft-dark));
        --ok: light-dark(var(--ok-light), var(--ok-dark));
        --ok-bg: light-dark(var(--ok-bg-light), var(--ok-bg-dark));
        --warn: light-dark(var(--warn-light), var(--warn-dark));
        --warn-bg: light-dark(var(--warn-bg-light), var(--warn-bg-dark));
        --p0-fg: light-dark(var(--p0-fg-light), var(--p0-fg-dark));
        --p0-bg: light-dark(var(--p0-bg-light), var(--p0-bg-dark));
        --p1-fg: light-dark(var(--p1-fg-light), var(--p1-fg-dark));
        --p1-bg: light-dark(var(--p1-bg-light), var(--p1-bg-dark));
        --p2-fg: light-dark(var(--p2-fg-light), var(--p2-fg-dark));
        --p2-bg: light-dark(var(--p2-bg-light), var(--p2-bg-dark));
        --p3-fg: light-dark(var(--p3-fg-light), var(--p3-fg-dark));
        --p3-bg: light-dark(var(--p3-bg-light), var(--p3-bg-dark));
      }}
    }}

    :root:has(> head > meta[name="color-scheme"][content="dark"]) {{
      color-scheme: dark;
    }}
    :root:has(> head > meta[name="color-scheme"][content="light"]) {{
      color-scheme: light;
    }}

    * {{
      box-sizing: border-box;
    }}

    html {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      accent-color: var(--accent);
      scrollbar-color: var(--muted) transparent;
    }}

    body {{
      margin: 0;
      padding: 16px 20px 28px;
      line-height: 1.45;
    }}

    .sr-only {{
      position: absolute;
      width: 1px;
      height: 1px;
      overflow: hidden;
      clip-path: inset(50%);
      white-space: nowrap;
    }}

    .app-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
    }}

    .title-block h1 {{
      margin: 0;
      font-size: 1.25rem;
      font-weight: 700;
      letter-spacing: -0.01em;
    }}

    .title-block p {{
      margin: 3px 0 0;
      font-size: 0.82rem;
      color: var(--muted);
    }}

    .header-actions {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }}

    .btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      height: 32px;
      padding: 0 12px;
      font-size: 0.82rem;
      font-weight: 500;
      color: var(--text);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 7px;
      cursor: pointer;
      white-space: nowrap;
      text-decoration: none;
    }}

    .btn:hover {{
      background: var(--surface-2);
    }}

    .btn:focus-visible,
    .filter-control:focus-visible,
    .cell-select:focus-visible,
    .cell-input:focus-visible,
    .sort-btn:focus-visible,
    .table-wrapper:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 1px;
    }}

    .btn-primary {{
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }}

    .btn-primary:hover {{
      filter: brightness(1.06);
      background: var(--accent);
    }}

    .btn-danger {{
      color: var(--p0-fg);
    }}

    /* Theme icon switching without JS */
    .theme-toggle .icon-dark {{ display: none; }}
    .theme-toggle .icon-light {{ display: inline; }}
    @media (prefers-color-scheme: dark) {{
      :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .theme-toggle .icon-light {{ display: none; }}
      :root:not(:has(> head > meta[name="color-scheme"][content="light"])) .theme-toggle .icon-dark {{ display: inline; }}
    }}
    :root:has(> head > meta[name="color-scheme"][content="dark"]) .theme-toggle .icon-light {{ display: none; }}
    :root:has(> head > meta[name="color-scheme"][content="dark"]) .theme-toggle .icon-dark {{ display: inline; }}

    .stats-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
      gap: 10px;
      margin-bottom: 12px;
    }}

    .stat-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 14px;
    }}

    .stat-label {{
      font-size: 0.74rem;
      color: var(--muted);
    }}

    .stat-value {{
      margin-top: 2px;
      font-size: 1.15rem;
      font-weight: 700;
      font-variant-numeric: tabular-nums;
    }}

    .stat-sub {{
      margin-top: 2px;
      font-size: 0.74rem;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
    }}

    .progress-bar {{
      width: 100%;
      height: 5px;
      margin-top: 6px;
      border-radius: 999px;
      background: var(--surface-2);
      overflow: hidden;
    }}

    .progress-fill {{
      height: 100%;
      width: 0%;
      background: var(--ok);
      border-radius: inherit;
      transition: width 0.2s ease;
    }}

    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 12px;
      margin-bottom: 12px;
    }}

    .pri-chips {{
      display: inline-flex;
      flex-wrap: wrap;
      gap: 4px;
    }}

    .chip-btn {{
      height: 30px;
      padding: 0 10px;
      font-size: 0.78rem;
      font-weight: 600;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      cursor: pointer;
    }}

    .chip-btn[aria-pressed="true"] {{
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
    }}

    .filter-control {{
      height: 30px;
      padding: 0 9px;
      font-size: 0.8rem;
      color: var(--text);
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 6px;
    }}

    .search-input {{
      flex: 1 1 200px;
      min-width: 160px;
    }}

    .toolbar-spacer {{
      margin-left: auto;
      font-size: 0.76rem;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
      white-space: nowrap;
    }}

    .table-wrapper {{
      overflow: auto;
      max-inline-size: 100%;
      max-block-size: calc(100vh - 245px);
      min-block-size: 320px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      container-type: inline-size;
    }}

    table {{
      width: 100%;
      min-inline-size: 980px;
      border-collapse: separate;
      border-spacing: 0;
      font-size: 0.84rem;
    }}

    thead {{
      position: sticky;
      inset-block-start: 0;
      z-index: 3;
      background: var(--surface-2);
    }}

    thead th {{
      border-bottom: 1px solid var(--border);
      font-size: 0.76rem;
      font-weight: 600;
      color: var(--muted);
      text-align: left;
      white-space: nowrap;
      padding: 9px 10px;
    }}

    thead th:has(> button) {{
      padding: 0;
    }}

    .sort-btn {{
      display: flex;
      align-items: center;
      justify-content: flex-start;
      gap: 4px;
      width: 100%;
      min-height: 36px;
      padding: 6px 10px;
      border: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
    }}

    .sort-btn:hover {{
      color: var(--text);
      background: color-mix(in srgb, var(--accent) 8%, transparent);
    }}

    .sort-icon {{
      display: inline-block;
      width: 10px;
      height: 10px;
      flex: none;
      opacity: 0.35;
      background: currentColor;
      clip-path: polygon(50% 10%, 90% 45%, 10% 45%, 50% 10%, 50% 90%, 10% 55%, 90% 55%, 50% 90%);
    }}

    th[aria-sort] .sort-btn {{
      color: var(--accent);
    }}

    th[aria-sort="ascending"] .sort-icon {{
      opacity: 1;
      clip-path: polygon(50% 18%, 90% 76%, 10% 76%);
    }}

    th[aria-sort="descending"] .sort-icon {{
      opacity: 1;
      clip-path: polygon(50% 82%, 90% 24%, 10% 24%);
    }}

    tbody tr {{
      background: var(--surface);
      view-transition-name: match-element;
    }}

    tbody tr:nth-child(even) {{
      background: color-mix(in srgb, var(--surface-2) 45%, var(--surface));
    }}

    tbody tr:hover {{
      background: var(--accent-soft);
    }}

    tbody tr[hidden] {{
      display: none !important;
    }}

    tbody td,
    tbody th {{
      border-bottom: 1px solid var(--border);
      padding: 7px 10px;
      vertical-align: middle;
    }}

    tbody th.col-concept {{
      position: sticky;
      inset-inline-start: 0;
      z-index: 1;
      background: inherit;
      font-weight: 600;
      min-width: 190px;
      max-width: 260px;
      text-align: left;
    }}

    .col-rank, .col-pri, .col-score, .col-side, .col-rating, .col-status {{
      text-align: center;
      white-space: nowrap;
      font-variant-numeric: tabular-nums;
    }}

    thead .col-rank .sort-btn,
    thead .col-pri .sort-btn,
    thead .col-score .sort-btn,
    thead .col-side .sort-btn,
    thead .col-rating .sort-btn,
    thead .col-status .sort-btn {{
      justify-content: center;
    }}

    .col-cat {{
      white-space: nowrap;
      font-size: 0.78rem;
      color: var(--muted);
    }}

    .col-why {{
      min-width: 220px;
      max-width: 340px;
      font-size: 0.8rem;
      color: var(--muted);
    }}

    .col-notes {{
      min-width: 160px;
    }}

    .badge {{
      display: inline-block;
      min-width: 30px;
      padding: 2px 7px;
      border-radius: 999px;
      font-size: 0.72rem;
      font-weight: 700;
    }}
    .pri-p0 {{ color: var(--p0-fg); background: var(--p0-bg); }}
    .pri-p1 {{ color: var(--p1-fg); background: var(--p1-bg); }}
    .pri-p2 {{ color: var(--p2-fg); background: var(--p2-bg); }}
    .pri-p3 {{ color: var(--p3-fg); background: var(--p3-bg); }}

    .chip-side {{
      display: inline-block;
      padding: 2px 7px;
      border-radius: 6px;
      font-size: 0.72rem;
      font-weight: 500;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
    }}

    .cell-select,
    .cell-input {{
      height: 28px;
      padding: 0 6px;
      font-size: 0.78rem;
      color: var(--text);
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 5px;
    }}

    .rating-select {{
      width: 52px;
      text-align: center;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }}

    .status-select {{
      min-width: 78px;
      font-weight: 500;
    }}
    .status-select.status-学习中 {{
      background: var(--warn-bg);
      color: var(--warn);
      border-color: color-mix(in srgb, var(--warn) 35%, transparent);
    }}
    .status-select.status-能应用,
    .status-select.status-能讲解 {{
      background: var(--ok-bg);
      color: var(--ok);
      border-color: color-mix(in srgb, var(--ok) 35%, transparent);
    }}

    .notes-input {{
      width: 100%;
      min-width: 140px;
    }}

    .empty-state {{
      padding: 36px 16px;
      text-align: center;
      color: var(--muted);
      font-size: 0.88rem;
    }}

    .footer-hint {{
      margin-top: 10px;
      font-size: 0.76rem;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 8px;
    }}

    dialog {{
      border: 1px solid var(--border);
      border-radius: 12px;
      background: var(--surface);
      color: var(--text);
      padding: 18px 20px;
      max-width: 400px;
      box-shadow: 0 20px 50px rgb(0 0 0 / 0.25);
    }}

    dialog::backdrop {{
      background: rgb(0 0 0 / 0.45);
    }}

    dialog h2 {{
      margin: 0 0 8px;
      font-size: 1rem;
    }}

    dialog p {{
      margin: 0 0 16px;
      font-size: 0.85rem;
      color: var(--muted);
    }}

    dialog .dialog-actions {{
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }}

    .toast {{
      position: fixed;
      right: 20px;
      bottom: 20px;
      padding: 9px 14px;
      border-radius: 8px;
      background: var(--text);
      color: var(--bg);
      font-size: 0.8rem;
      font-weight: 500;
      box-shadow: 0 8px 24px rgb(0 0 0 / 0.2);
      opacity: 0;
      pointer-events: none;
      transform: translateY(8px);
      transition: opacity 0.18s ease, transform 0.18s ease;
      z-index: 50;
    }}

    .toast.show {{
      opacity: 1;
      transform: translateY(0);
    }}

    @container (width < 760px) {{
      table {{
        min-inline-size: 0;
        --label-rank: "总排名";
        --label-pri: "优先级";
        --label-score: "重要性分";
        --label-cat: "分类";
        --label-side: "偏向";
        --label-why: "核心价值 / 场景";
        --label-rating: "自评(0-5)";
        --label-status: "掌握状态";
        --label-notes: "备注";
      }}

      table, tbody, tr, th, td {{
        display: block;
      }}

      thead {{
        display: none;
      }}

      tbody tr {{
        margin: 10px;
        border: 1px solid var(--border);
        border-radius: 8px;
        overflow: hidden;
      }}

      tbody th.col-concept {{
        position: sticky;
        inset-block-start: 0;
        inset-inline-start: auto;
        z-index: 2;
        max-width: none;
        background: var(--surface-2);
      }}

      tbody td {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        text-align: right;
        max-width: none;
        min-width: 0;
      }}

      tbody td::before {{
        font-size: 0.74rem;
        color: var(--muted);
        flex: none;
        text-align: left;
      }}

      tbody td.col-rank::before {{ content: var(--label-rank); }}
      tbody td.col-pri::before {{ content: var(--label-pri); }}
      tbody td.col-score::before {{ content: var(--label-score); }}
      tbody td.col-cat::before {{ content: var(--label-cat); }}
      tbody td.col-side::before {{ content: var(--label-side); }}
      tbody td.col-why::before {{ content: var(--label-why); }}
      tbody td.col-rating::before {{ content: var(--label-rating); }}
      tbody td.col-status::before {{ content: var(--label-status); }}
      tbody td.col-notes::before {{ content: var(--label-notes); }}

      .notes-input {{
        max-width: 65%;
      }}
    }}

    @media (prefers-reduced-motion: reduce) {{
      ::view-transition-group(*),
      ::view-transition-old(*),
      ::view-transition-new(*) {{
        animation: none;
      }}
      .progress-fill,
      .toast {{
        transition: none;
      }}
    }}
  </style>
</head>
<body>
  <header class="app-header">
    <div class="title-block">
      <h1>全栈专家 CS 核心概念清单</h1>
      <p>点击表头排序 · 任意组合筛选 · 行内改自评/状态/备注（自动保存在本地浏览器）</p>
    </div>
    <div class="header-actions">
      <a class="btn" href="./classic-cs-questions.html">经典题库 →</a>
      <button type="button" class="btn theme-toggle" id="theme-btn" aria-label="切换明暗主题">
        <span class="icon-light" aria-hidden="true">🌙 深色</span>
        <span class="icon-dark" aria-hidden="true">☀️ 浅色</span>
      </button>
      <label class="btn" for="import-csv-input">导入 CSV</label>
      <input type="file" id="import-csv-input" accept=".csv,text/csv" class="sr-only">
      <button type="button" class="btn btn-primary" id="export-csv-btn">导出 CSV</button>
      <button type="button" class="btn btn-danger" id="reset-btn">重置本地修改</button>
    </div>
  </header>

  <section class="stats-strip" aria-label="学习统计">
    <div class="stat-card">
      <div class="stat-label">当前显示 / 总概念</div>
      <div class="stat-value"><span id="stat-visible">0</span> / <span id="stat-total">0</span></div>
      <div class="stat-sub" id="stat-pri-breakdown">P0 0 · P1 0 · P2 0 · P3 0</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">已达「能应用 / 能讲解」</div>
      <div class="stat-value"><span id="stat-done">0</span> <span class="stat-sub" id="stat-done-pct">(0%)</span></div>
      <div class="progress-bar" aria-hidden="true"><div class="progress-fill" id="progress-fill"></div></div>
    </div>
    <div class="stat-card">
      <div class="stat-label">P0 核心掌握进度</div>
      <div class="stat-value"><span id="stat-p0-done">0</span> / <span id="stat-p0-total">0</span></div>
      <div class="stat-sub" id="stat-p0-weak">待补（空或 ≤2）：0</div>
    </div>
    <div class="stat-card">
      <div class="stat-label">平均自评（已评分项）</div>
      <div class="stat-value" id="stat-avg">-</div>
      <div class="stat-sub" id="stat-rated-count">已自评 0 / 0</div>
    </div>
  </section>

  <section class="toolbar" aria-label="筛选条件">
    <div class="pri-chips" role="group" aria-label="优先级筛选">
      <button type="button" class="chip-btn" data-pri="ALL" aria-pressed="true">全部</button>
      <button type="button" class="chip-btn" data-pri="P0" aria-pressed="false">P0</button>
      <button type="button" class="chip-btn" data-pri="P1" aria-pressed="false">P1</button>
      <button type="button" class="chip-btn" data-pri="P2" aria-pressed="false">P2</button>
      <button type="button" class="chip-btn" data-pri="P3" aria-pressed="false">P3</button>
    </div>

    <select id="filter-category" class="filter-control" aria-label="按分类筛选">
      <option value="">全部分类</option>
{cat_options}
    </select>

    <select id="filter-side" class="filter-control" aria-label="按偏向筛选">
      <option value="">全部偏向</option>
{side_options}
    </select>

    <select id="filter-status" class="filter-control" aria-label="按掌握状态筛选">
      <option value="">全部状态</option>
      <option value="未开始">未开始</option>
      <option value="学习中">学习中</option>
      <option value="能应用">能应用</option>
      <option value="能讲解">能讲解</option>
    </select>

    <select id="filter-rating" class="filter-control" aria-label="按自评筛选">
      <option value="">全部自评</option>
      <option value="unrated">未评</option>
      <option value="weak">薄弱（空或 ≤2）</option>
      <option value="mid">一般（3）</option>
      <option value="strong">扎实（≥4）</option>
    </select>

    <input type="search" id="filter-search" class="filter-control search-input" placeholder="搜索概念 / 分类 / 场景 / 备注…" aria-label="搜索">

    <button type="button" class="btn" id="clear-filters-btn">清空筛选</button>
  </section>

  <div tabindex="0" role="region" aria-labelledby="table-caption" class="table-wrapper">
    <table id="concepts-table">
      <caption id="table-caption" class="sr-only">全栈专家 CS 核心概念清单（支持排序、筛选和行内编辑）</caption>
      <thead>
        <tr>
          <th scope="col" class="col-rank" data-type="number" aria-sort="ascending">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              排名 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-pri" data-type="number">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              优先级 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-score" data-type="number">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              分值 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-cat" data-type="text">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              分类 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-concept" data-type="text">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              概念 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-side" data-type="text">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              偏向 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-why">核心价值 / 典型场景</th>
          <th scope="col" class="col-rating" data-type="number">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              自评 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-status" data-type="number">
            <button type="button" class="sort-btn" commandfor="concepts-table" command="--sort" aria-description="Sortable">
              状态 <span class="sort-icon" aria-hidden="true"></span>
            </button>
          </th>
          <th scope="col" class="col-notes">备注</th>
        </tr>
      </thead>
      <tbody id="concepts-tbody">
{tbody_html}
      </tbody>
    </table>
    <div id="empty-state" class="empty-state" hidden>没有匹配当前筛选条件的概念。</div>
  </div>

  <div class="footer-hint">
    <span>自评标尺：<code>0</code> 不知道 · <code>1</code> 听过 · <code>2</code> 能跟 · <code>3</code> 有人帮能做 · <code>4</code> 能独立 · <code>5</code> 能教人</span>
    <span id="save-indicator">修改自动保存于 localStorage；点「导出 CSV」可同步回项目文件</span>
  </div>

  <div id="live-status" class="sr-only" role="status" aria-live="polite"></div>
  <div id="toast" class="toast" aria-hidden="true"></div>

  <dialog id="reset-dialog">
    <h2>重置所有本地修改？</h2>
    <p>这会清空你在浏览器里保存的自评、掌握状态和备注，恢复为生成本页时的初始状态（不会影响磁盘上的 CSV/XLSX 文件）。</p>
    <div class="dialog-actions">
      <button type="button" class="btn" id="reset-cancel">取消</button>
      <button type="button" class="btn btn-primary" id="reset-confirm">确认重置</button>
    </div>
  </dialog>

  <script>
    (() => {{
      const STORAGE_KEY = "full-stack-cs-concepts-edits-v1";
      const THEME_KEY = "cs-table-color-scheme";
      const CSV_HEADERS = {json.dumps(HEADERS, ensure_ascii=False)};
      const STATUS_ORDER = {json.dumps(STATUS_ORDER, ensure_ascii=False)};
      const STATUS_OPTIONS = {json.dumps(STATUS_OPTIONS, ensure_ascii=False)};
      const SEED_ROWS = {seed_json};
      const seedByRank = new Map(SEED_ROWS.map((r) => [String(r.rank), r]));

      const table = document.getElementById("concepts-table");
      const tbody = document.getElementById("concepts-tbody");
      const emptyState = document.getElementById("empty-state");
      const liveStatus = document.getElementById("live-status");
      const toast = document.getElementById("toast");
      const collator = new Intl.Collator("zh-CN", {{ numeric: true, sensitivity: "base" }});

      const filterState = {{
        pri: "ALL",
        category: "",
        side: "",
        status: "",
        rating: "",
        search: "",
      }};

      let edits = {{}};
      try {{
        const raw = localStorage.getItem(STORAGE_KEY);
        if (raw) edits = JSON.parse(raw) || {{}};
      }} catch (e) {{
        edits = {{}};
      }}

      let toastTimer = null;
      function showToast(msg) {{
        toast.textContent = msg;
        toast.classList.add("show");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(() => toast.classList.remove("show"), 2000);
      }}

      function saveEdits() {{
        try {{
          localStorage.setItem(STORAGE_KEY, JSON.stringify(edits));
        }} catch (e) {{
          showToast("无法写入 localStorage");
        }}
      }}

      function applyRowEditToDOM(tr, data) {{
        const rating = data.rating ?? "";
        const status = STATUS_OPTIONS.includes(data.status) ? data.status : "未开始";
        const notes = data.notes ?? "";

        tr.dataset.rating = rating;
        tr.dataset.status = status;

        const ratingCell = tr.querySelector(".col-rating");
        const ratingSelect = tr.querySelector(".rating-select");
        ratingCell.dataset.value = rating === "" ? "99" : rating;
        if (ratingSelect.value !== rating) ratingSelect.value = rating;

        const statusCell = tr.querySelector(".col-status");
        const statusSelect = tr.querySelector(".status-select");
        statusCell.dataset.value = String(STATUS_ORDER[status] ?? 0);
        if (statusSelect.value !== status) statusSelect.value = status;
        statusSelect.className = "cell-select status-select status-" + status;

        const notesInput = tr.querySelector(".notes-input");
        if (notesInput.value !== notes) notesInput.value = notes;
      }}

      function hydrateFromEdits() {{
        for (const tr of tbody.rows) {{
          const rank = tr.dataset.rank;
          const seed = seedByRank.get(rank);
          const edit = edits[rank] || {{}};
          applyRowEditToDOM(tr, {{
            rating: edit.rating ?? seed.rating ?? "",
            status: edit.status ?? seed.status ?? "未开始",
            notes: edit.notes ?? seed.notes ?? "",
          }});
        }}
      }}

      function updateStats() {{
        const rows = [...tbody.rows];
        let visible = 0;
        let done = 0;
        let p0Total = 0;
        let p0Done = 0;
        let p0Weak = 0;
        let ratedCount = 0;
        let ratedSum = 0;
        const priCounts = {{ P0: 0, P1: 0, P2: 0, P3: 0 }};

        for (const tr of rows) {{
          const pri = tr.dataset.priority;
          const rating = tr.dataset.rating;
          const status = tr.dataset.status;

          if (!tr.hidden) {{
            visible++;
            if (priCounts[pri] !== undefined) priCounts[pri]++;
          }}

          if (status === "能应用" || status === "能讲解") done++;
          if (pri === "P0") {{
            p0Total++;
            if (status === "能应用" || status === "能讲解") p0Done++;
            if (rating === "" || Number(rating) <= 2) p0Weak++;
          }}
          if (rating !== "") {{
            ratedCount++;
            ratedSum += Number(rating);
          }}
        }}

        const total = rows.length;
        const donePct = total ? Math.round((done / total) * 100) : 0;

        document.getElementById("stat-visible").textContent = String(visible);
        document.getElementById("stat-total").textContent = String(total);
        document.getElementById("stat-pri-breakdown").textContent =
          `P0 ${{priCounts.P0}} · P1 ${{priCounts.P1}} · P2 ${{priCounts.P2}} · P3 ${{priCounts.P3}}`;
        document.getElementById("stat-done").textContent = String(done);
        document.getElementById("stat-done-pct").textContent = `(${{donePct}}%)`;
        document.getElementById("progress-fill").style.width = `${{donePct}}%`;
        document.getElementById("stat-p0-done").textContent = String(p0Done);
        document.getElementById("stat-p0-total").textContent = String(p0Total);
        document.getElementById("stat-p0-weak").textContent = `待补（空或 ≤2）：${{p0Weak}}`;
        document.getElementById("stat-avg").textContent = ratedCount ? (ratedSum / ratedCount).toFixed(2) : "-";
        document.getElementById("stat-rated-count").textContent = `已自评 ${{ratedCount}} / ${{total}}`;

        emptyState.hidden = visible !== 0;
      }}

      function applyFilters() {{
        const q = filterState.search.trim().toLowerCase();
        let shown = 0;

        for (const tr of tbody.rows) {{
          const matchPri = filterState.pri === "ALL" || tr.dataset.priority === filterState.pri;
          const matchCat = !filterState.category || tr.dataset.category === filterState.category;
          const matchSide = !filterState.side || tr.dataset.side === filterState.side;
          const matchStatus = !filterState.status || tr.dataset.status === filterState.status;

          const rating = tr.dataset.rating;
          let matchRating = true;
          if (filterState.rating === "unrated") matchRating = rating === "";
          else if (filterState.rating === "weak") matchRating = rating === "" || Number(rating) <= 2;
          else if (filterState.rating === "mid") matchRating = rating === "3";
          else if (filterState.rating === "strong") matchRating = rating !== "" && Number(rating) >= 4;

          let matchSearch = true;
          if (q) {{
            const notesVal = tr.querySelector(".notes-input").value;
            const hay = (
              tr.dataset.category + " " +
              tr.querySelector(".col-concept").textContent + " " +
              tr.querySelector(".col-why").textContent + " " +
              tr.dataset.side + " " +
              notesVal
            ).toLowerCase();
            matchSearch = hay.includes(q);
          }}

          const ok = matchPri && matchCat && matchSide && matchStatus && matchRating && matchSearch;
          tr.hidden = !ok;
          if (ok) shown++;
        }}

        updateStats();
        liveStatus.textContent = `筛选后显示 ${{shown}} 行`;
      }}

      function reorderRows(ordered) {{
        const canMoveBefore = typeof tbody.moveBefore === "function";
        for (const row of ordered) {{
          if (canMoveBefore) tbody.moveBefore(row, null);
          else tbody.appendChild(row);
        }}
      }}

      function sortBy(button) {{
        const th = button.closest("th");
        const direction = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
        for (const header of table.tHead.rows[0].cells) header.removeAttribute("aria-sort");
        th.setAttribute("aria-sort", direction);

        const colIdx = th.cellIndex;
        const type = th.dataset.type || "text";
        const factor = direction === "ascending" ? 1 : -1;
        const rows = [...tbody.rows].map((row) => {{
          const cell = row.cells[colIdx];
          const raw = cell.dataset.value ?? cell.textContent.trim();
          return {{ row, val: type === "number" ? Number(raw) : raw, rank: Number(row.dataset.rank) }};
        }});

        rows.sort((a, b) => {{
          const cmp = type === "number" ? a.val - b.val : collator.compare(a.val, b.val);
          return cmp !== 0 ? factor * cmp : a.rank - b.rank;
        }});

        const ordered = rows.map((x) => x.row);
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        if (!reduceMotion && typeof table.startViewTransition === "function") {{
          table.startViewTransition(() => reorderRows(ordered));
        }} else {{
          reorderRows(ordered);
        }}

        liveStatus.textContent = `已按 ${{button.textContent.trim()}} ${{direction === "ascending" ? "升序" : "降序"}}排列`;
      }}

      // Invoker command sorting + fallback
      table.addEventListener("command", (event) => {{
        if (event.command === "--sort") sortBy(event.source);
      }});
      if (!("commandForElement" in HTMLButtonElement.prototype)) {{
        for (const button of table.tHead.querySelectorAll('button[command="--sort"]')) {{
          button.addEventListener("click", () => sortBy(button));
        }}
      }}

      // Inline editing handlers (event delegation)
      tbody.addEventListener("change", (event) => {{
        const target = event.target;
        const tr = target.closest("tr");
        if (!tr) return;
        const rank = tr.dataset.rank;
        const current = edits[rank] ? {{ ...edits[rank] }} : {{ ...seedByRank.get(rank) }};

        if (target.classList.contains("rating-select")) {{
          current.rating = target.value;
        }} else if (target.classList.contains("status-select")) {{
          current.status = target.value;
        }} else {{
          return;
        }}

        edits[rank] = {{ rating: current.rating, status: current.status, notes: current.notes }};
        applyRowEditToDOM(tr, current);
        saveEdits();
        applyFilters();
      }});

      let noteTimer = null;
      tbody.addEventListener("input", (event) => {{
        const target = event.target;
        if (!target.classList.contains("notes-input")) return;
        const tr = target.closest("tr");
        if (!tr) return;
        const rank = tr.dataset.rank;
        const current = edits[rank] ? {{ ...edits[rank] }} : {{ ...seedByRank.get(rank) }};
        current.notes = target.value;
        edits[rank] = {{ rating: current.rating, status: current.status, notes: current.notes }};
        clearTimeout(noteTimer);
        noteTimer = setTimeout(() => {{
          saveEdits();
          if (filterState.search.trim()) applyFilters();
        }}, 200);
      }});

      // Filter UI wiring
      for (const chip of document.querySelectorAll(".chip-btn")) {{
        chip.addEventListener("click", () => {{
          for (const c of document.querySelectorAll(".chip-btn")) c.setAttribute("aria-pressed", "false");
          chip.setAttribute("aria-pressed", "true");
          filterState.pri = chip.dataset.pri;
          applyFilters();
        }});
      }}

      document.getElementById("filter-category").addEventListener("change", (e) => {{
        filterState.category = e.target.value;
        applyFilters();
      }});
      document.getElementById("filter-side").addEventListener("change", (e) => {{
        filterState.side = e.target.value;
        applyFilters();
      }});
      document.getElementById("filter-status").addEventListener("change", (e) => {{
        filterState.status = e.target.value;
        applyFilters();
      }});
      document.getElementById("filter-rating").addEventListener("change", (e) => {{
        filterState.rating = e.target.value;
        applyFilters();
      }});
      document.getElementById("filter-search").addEventListener("input", (e) => {{
        filterState.search = e.target.value;
        applyFilters();
      }});
      document.getElementById("clear-filters-btn").addEventListener("click", () => {{
        filterState.pri = "ALL";
        filterState.category = "";
        filterState.side = "";
        filterState.status = "";
        filterState.rating = "";
        filterState.search = "";
        for (const c of document.querySelectorAll(".chip-btn")) {{
          c.setAttribute("aria-pressed", c.dataset.pri === "ALL" ? "true" : "false");
        }}
        document.getElementById("filter-category").value = "";
        document.getElementById("filter-side").value = "";
        document.getElementById("filter-status").value = "";
        document.getElementById("filter-rating").value = "";
        document.getElementById("filter-search").value = "";
        applyFilters();
      }});

      // CSV Export (UTF-8 BOM, matches exact schema)
      function csvEscape(val) {{
        const s = String(val ?? "");
        if (s.includes('"') || s.includes(",") || s.includes("\\n") || s.includes("\\r")) {{
          return '"' + s.replaceAll('"', '""') + '"';
        }}
        return s;
      }}

      document.getElementById("export-csv-btn").addEventListener("click", () => {{
        const lines = [CSV_HEADERS.map(csvEscape).join(",")];
        const sortedSeeds = [...SEED_ROWS].sort((a, b) => a.rank - b.rank);
        for (const seed of sortedSeeds) {{
          const edit = edits[String(seed.rank)] || {{}};
          const row = [
            seed.rank,
            seed.priority,
            seed.score,
            seed.catRank,
            seed.category,
            seed.concept,
            seed.side,
            seed.why,
            edit.rating ?? seed.rating ?? "",
            edit.status ?? seed.status ?? "未开始",
            edit.notes ?? seed.notes ?? "",
          ];
          lines.push(row.map(csvEscape).join(","));
        }}
        const blob = new Blob(["\\ufeff" + lines.join("\\r\\n")], {{ type: "text/csv;charset=utf-8;" }});
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "full-stack-cs-concepts.csv";
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        showToast("已导出 full-stack-cs-concepts.csv");
      }});

      // CSV Import (simple RFC 4180 parser)
      function parseCSV(text) {{
        const out = [];
        let row = [];
        let field = "";
        let inQuotes = false;
        const clean = text.replace(/^\\ufeff/, "");
        for (let i = 0; i < clean.length; i++) {{
          const ch = clean[i];
          if (inQuotes) {{
            if (ch === '"' && clean[i + 1] === '"') {{
              field += '"';
              i++;
            }} else if (ch === '"') {{
              inQuotes = false;
            }} else {{
              field += ch;
            }}
          }} else {{
            if (ch === '"') inQuotes = true;
            else if (ch === ",") {{
              row.push(field);
              field = "";
            }} else if (ch === "\\r" && clean[i + 1] === "\\n") {{
              row.push(field);
              out.push(row);
              row = [];
              field = "";
              i++;
            }} else if (ch === "\\n" || ch === "\\r") {{
              row.push(field);
              out.push(row);
              row = [];
              field = "";
            }} else {{
              field += ch;
            }}
          }}
        }}
        if (field.length || row.length) {{
          row.push(field);
          out.push(row);
        }}
        return out;
      }}

      document.getElementById("import-csv-input").addEventListener("change", (e) => {{
        const file = e.target.files?.[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {{
          const parsed = parseCSV(String(reader.result || ""));
          if (parsed.length < 2) {{
            showToast("CSV 内容为空或格式不正确");
            return;
          }}
          const header = parsed[0];
          const idxRank = header.indexOf("总排名");
          const idxRating = header.indexOf("自评(0-5)");
          const idxStatus = header.indexOf("掌握状态");
          const idxNotes = header.indexOf("备注");
          if (idxRank === -1) {{
            showToast("未找到「总排名」列，请检查 CSV 格式");
            return;
          }}
          let updated = 0;
          for (let i = 1; i < parsed.length; i++) {{
            const cols = parsed[i];
            const rank = (cols[idxRank] || "").trim();
            if (!seedByRank.has(rank)) continue;
            const prev = edits[rank] || seedByRank.get(rank);
            edits[rank] = {{
              rating: idxRating >= 0 ? (cols[idxRating] || "").trim() : prev.rating,
              status: idxStatus >= 0 ? ((cols[idxStatus] || "").trim() || "未开始") : prev.status,
              notes: idxNotes >= 0 ? (cols[idxNotes] || "").trim() : prev.notes,
            }};
            updated++;
          }}
          saveEdits();
          hydrateFromEdits();
          applyFilters();
          showToast(`已导入并更新 ${{updated}} 条记录`);
        }};
        reader.readAsText(file, "utf-8");
        e.target.value = "";
      }});

      // Reset dialog
      const resetDialog = document.getElementById("reset-dialog");
      document.getElementById("reset-btn").addEventListener("click", () => resetDialog.showModal());
      document.getElementById("reset-cancel").addEventListener("click", () => resetDialog.close());
      document.getElementById("reset-confirm").addEventListener("click", () => {{
        edits = {{}};
        try {{ localStorage.removeItem(STORAGE_KEY); }} catch (e) {{}}
        hydrateFromEdits();
        applyFilters();
        resetDialog.close();
        showToast("已恢复初始状态");
      }});

      // Two-state color-scheme toggle (keeps system default when matching OS)
      const themeMeta = document.querySelector('meta[name="color-scheme"]');
      const osDark = window.matchMedia("(prefers-color-scheme: dark)");
      document.getElementById("theme-btn").addEventListener("click", () => {{
        const rendered = themeMeta.content === "dark" ? "dark"
          : themeMeta.content === "light" ? "light"
          : (osDark.matches ? "dark" : "light");
        const target = rendered === "dark" ? "light" : "dark";
        const system = osDark.matches ? "dark" : "light";
        try {{
          if (target === system) {{
            localStorage.removeItem(THEME_KEY);
            themeMeta.content = "light dark";
          }} else {{
            localStorage.setItem(THEME_KEY, target);
            themeMeta.content = target;
          }}
        }} catch (e) {{
          themeMeta.content = target;
        }}
      }});

      window.addEventListener("storage", (e) => {{
        if (e.key === THEME_KEY) {{
          themeMeta.content = (e.newValue === "light" || e.newValue === "dark") ? e.newValue : "light dark";
        }} else if (e.key === STORAGE_KEY) {{
          try {{ edits = e.newValue ? JSON.parse(e.newValue) : {{}}; }} catch (err) {{ edits = {{}}; }}
          hydrateFromEdits();
          applyFilters();
        }}
      }});

      hydrateFromEdits();
      applyFilters();
    }})();
  </script>
</body>
</html>
"""


def main() -> None:
    rows = load_rows()
    HTML_PATH.write_text(build_html(rows), encoding="utf-8")
    print(f"Generated {HTML_PATH.name} with {len(rows)} rows ({HTML_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

# Full-Stack CS Study Tracker

面向全栈工程师的 CS 核心概念清单（119 个概念，11 类，`P0`–`P3`）与经典故障题库，附零依赖交互式 HTML 和 AI 苏格拉底式导师协议（[`AGENTS.md`](./AGENTS.md)）。

## 文件

- `full-stack-cs-concepts.csv` / `.html` — 概念总表（排序、筛选、本地编辑、`localStorage` + CSV 导入导出）
- `classic-cs-questions.csv` / `.html` — 经典题库（答案默认折叠）
- `notes.md` — 已学知识点的基础知识与高频坑复习手册
- `scripts/update.py` — 增量更新 CSV 并重建两个 HTML（Python 3.9+，零依赖）
- `AGENTS.md` — AI 提问引导方式与学完后的更新协议

## 使用

- **直接浏览**：浏览器打开 `full-stack-cs-concepts.html` 或 `classic-cs-questions.html`（页内右上角可互跳）。
- **配合 AI 学习**：在支持 `AGENTS.md` 的工具中打开目录，直接说 `从 P0 选一个未开始的概念带我学` 或 `继续学 #26`。
- **更新数据**：CSV 是唯一数据源，不要手改 HTML；常用命令见 `python3 scripts/update.py --help`，手动改 CSV 后运行：

```bash
python3 scripts/update.py rebuild
```

## 复用

Fork 后清空 `full-stack-cs-concepts.csv` 的自评/状态/备注列（及按需调整 `classic-cs-questions.csv`），运行 `rebuild` 即可从零记录；如浏览器曾本地编辑，点页面「重置本地修改」对齐最新 CSV。

## License

[MIT](./LICENSE)

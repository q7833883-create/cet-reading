# 交接：四六级每日阅读站

接手这个站只需要两样东西：本文件 + 仓库。

- 线上：https://kingwang.me
- 仓库：https://github.com/q7833883-create/cet-reading（公开，clone 不用授权；push 需要 King 自己的 GitHub 授权）
- 部署：GitHub Pages（legacy build），`CNAME` = kingwang.me；DNS 在 Cloudflare（A 记录指向 GitHub Pages IP，DNS only），**不要动 DNS**；HTTPS 已就绪。
- 成品是单文件站：`index.html` 是生成文件，**禁止直接改**；源码 = `data/` + `site-template.html` + `build-site.py` + `validate.py`。

## 改内容

`data/` 里每篇一个 JSON。命名：`cet4-YYYYMM-p1/p2.json`（真题库）、`cet4-d1.json`（每日阅读）。

字段（缺一不可）：`id` / `level` / `collection` / `day` / `session` / `passage` / `type` / `title` / `topic` / `bodyEn[]` / `translationZh[]` / `glossary{}` / `questions[3]` / `coreVocabulary[8-10]` / `source{examReference}`。

- 真题库篇（`collection="papers"`）：`day` 为 null，必须有 `session`（`YYYY-MM`，只取 06 或 12）+ `passage`（1 或 2）。
- 每日篇（`collection="daily"`）：必须有 `day`（1–7）。
- 篇幅：CET-4 正文 300–350 词，CET-6 400–460 词（实测 CET-6 Section C 原文约 441–454 词）。
- `glossary` 必须覆盖正文每一个词（小写去重，每条含词性 / 音标 / 中文释义 / 英文释义）。
- `translationZh` 段数与 `bodyEn` 一一对应。
- 站内练习每篇 3 道题，每题 4 选项、答案下标 0–3。题干和选项用英文，解析用中文，答案必须能从正文推出。
- `coreVocabulary` 8–10 条，必须是正文原词，例句独立成句。
- **真题库正文**：`bodyEn` 必须逐字保留对应场次、篇次的真题阅读原文，沿用原文措辞和分段。
- 当前真题库的「真题原文与原题」入口读取 `papers-inventory.md` 中对应篇目的来源链接。现有改编 JSON 在站内提供配套练习。

## 改样式 / 功能

改 `site-template.html`。单文件自包含：不引入外部资源；**localStorage 键名不要改**（打卡和生词本数据在里面，改键会丢用户数据）。

## 校验 + 构建 + 上线

```bash
python3 validate.py data/*.json   # 必须全过：58/58 OK
python3 build-site.py              # 生成 site.html（58 篇，约 19,305 词）
cp site.html index.html
git add -A && git commit -m "..." && git push   # Pages 1–2 分钟后自动更新
```

- 构建后自测：跑 `test-site-v2.py`（24 项）或至少确认页面无 JS 报错、真题库筛选正常。
- 注意：仓库目前没有自动构建（缺 workflow 授权），改完必须手动跑上面几步再 push；不要直接改 `index.html`。

## 其他资料

- `PLAN.md`：完整规划与 §7 数据契约。
- `papers-inventory.md`：44 篇真题库总清单与解析来源（2021-06 至 2026-06，11 场全齐）。
- Muse 这边还有一份 artifact 快照（四六级每日阅读），仓库改完后它不会自动同步，**以仓库 / 线上版为准**；需要同步时让 Muse 从 `site.html` 更新。

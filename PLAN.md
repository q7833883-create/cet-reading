# 四六级每日阅读网站实施规划

成品交付截止时间为 2026 年 11 月 28 日 08:00（UTC，按工作环境时区）。本文件定义产品、内容、实现和验收规格，文章由后续内容任务提供。

## 1. 产品定位

为备考大学英语四、六级的大学生提供手机上的每日英语精读练习，读者可以随点随查，并在 5 分钟内读完一篇短文、完成三道题并打卡。默认从四级开始，随时可切换六级。导航、按钮、提示、题干、选项和解析使用简体中文。文章正文、英文简释和核心词汇例句保留英文。

## 2. 功能优先级

| 顺序 | 功能 | 必须实现的行为 |
|---|---|---|
| 1 | 级别切换 | 顶部「四级」「六级」切换，记住上次级别，切换后打开该级今日推荐 |
| 2 | 每日一篇与归档 | 每级 Day 1–7 始终可点，标记今日推荐和各篇完成状态 |
| 3 | 点词翻译 | 正文每个英文词可点，底部卡片显示音标、词性、中文释义、英文简释及收藏按钮 |
| 4 | 全文译文 | 一键展开或收起中文全文，英文正文持续可读可点 |
| 5 | 阅读理解 | 每篇三题，每题四选一，交卷即时逐题反馈与解析 |
| 6 | 生词本 | 收藏和取消收藏即时保存，支持列表、自测和点按揭晓释义 |
| 7 | 进度与打卡 | 完成练习后记录已读文章、已读天数及连续打卡天数，每篇显示正文词数和预计阅读时间 |
| 8 | 手机优先与静态交付 | 单 HTML 内嵌全部资源，无后端、外部运行依赖或构建步骤 |

以上为实现顺序，每项均为交付要求。

## 3. 内容规格

四级每篇目标 180 词，允许 170–190 词。六级每篇目标 220 词，允许 210–230 词。四级使用较直接的句法和常见词义，六级适度增加复杂从句、抽象论述和语境推断。各级覆盖七类题材。全站共 10 篇真题改编、2 篇原创故事、2 篇新闻，每级分别为 5、1、1 篇。

| 级别 | Day | 类型 | 题材 |
|---|---:|---|---|
| CET-4 | 1 | 真题改编 | 科技 |
| CET-4 | 2 | 新闻 | 环境 |
| CET-4 | 3 | 真题改编 | 教育 |
| CET-4 | 4 | 真题改编 | 健康 |
| CET-4 | 5 | 真题改编 | 社会 |
| CET-4 | 6 | 原创故事 | 文化 |
| CET-4 | 7 | 真题改编 | 经济 |
| CET-6 | 1 | 真题改编 | 经济 |
| CET-6 | 2 | 真题改编 | 科技 |
| CET-6 | 3 | 真题改编 | 环境 |
| CET-6 | 4 | 原创故事 | 教育 |
| CET-6 | 5 | 新闻 | 健康 |
| CET-6 | 6 | 真题改编 | 社会 |
| CET-6 | 7 | 真题改编 | 文化 |

- 真题改编以对应级别的历年阅读真题为基准。先记录年月、级别、场次和篇目，再提炼原题材、难度、篇幅结构、题型与出题角度。保留题材、难度和出题角度，将篇幅压缩到本项目范围，重新组织段落，换主角、数据、例子和措辞，按新正文重写题干、选项和解析。禁止全文照搬。交付前逐句对照，统一大小写、空格与标点后检查重复句，发现相同完整句即重写，确保没有与真题完全相同的连续句子。
- 原创故事采用原创人物、情节与措辞。新闻根据可核查的报道或一手公告撰写，保留可核查的日期、事实与数据，使用独立措辞。文章页展示类型，新闻同时展示日期与来源链接，真题改编显示参考篇目标识。
- 每篇三题，至少一题考查细节，至少一题考查主旨或推断，剩余一题按素材选主旨、推断、语境词义或态度。每题只有一个正确选项，干扰项与正文相关且可排除，解析指出正文证据及关键判断依据。核心词汇选自正文，列出 8–10 个词及独立英文例句。
- 中文译文与英文段落一一对应。正文所有可点词均应覆盖，实词和难词填写完整的词性、音标及中英文释义，虚词使用简短释义。同一词形在同篇有多个义项时，逐次记录命中的义项，避免卡片显示错误语境。

### 数据契约

内嵌 JSON 的顶层对象含 `articles` 数组：14 篇每日（Day 1–7）+ 44 篇真题库（2021-06 至 2026-06，11 场 × 2 级 × Section C 2 篇），共 58 篇。以下 JSON Schema（Draft 2020-12）校验完整的单篇对象。篇数、级别和 Day 的组合唯一、题材及类型分配、正文词数、词条引用和译文段落对应由内容验收交叉检查。

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["id", "level", "collection", "type", "title", "topic", "bodyEn", "translationZh", "glossary", "questions", "coreVocabulary", "source"],
  "properties": {
    "id": { "type": "string", "pattern": "^cet[46]-(d[1-7]|20\\d{2}(06|12)-p[12])$" },
    "level": { "enum": ["CET-4", "CET-6"] },
    "collection": { "enum": ["daily", "papers"] },
    "day": { "type": ["integer", "null"], "minimum": 1, "maximum": 7 },
    "session": { "type": "string", "pattern": "^20\\d{2}-(06|12)$" },
    "passage": { "type": "integer", "minimum": 1, "maximum": 2 },
    "type": { "enum": ["真题改编", "原创故事", "新闻"] },
    "title": { "$ref": "#/$defs/nonempty" },
    "topic": { "enum": ["科技", "环境", "教育", "健康", "社会", "文化", "经济"] },
    "bodyEn": { "$ref": "#/$defs/paragraphs" },
    "translationZh": { "$ref": "#/$defs/paragraphs" },
    "glossary": {
      "type": "object",
      "minProperties": 1,
      "additionalProperties": { "$ref": "#/$defs/gloss" }
    },
    "questions": {
      "type": "array",
      "minItems": 3,
      "maxItems": 3,
      "items": { "$ref": "#/$defs/question" }
    },
    "coreVocabulary": {
      "type": "array",
      "minItems": 8,
      "maxItems": 10,
      "items": { "$ref": "#/$defs/coreWord" }
    },
    "source": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "examReference": { "$ref": "#/$defs/nonempty" },
        "name": { "$ref": "#/$defs/nonempty" },
        "date": { "type": "string", "format": "date" },
        "url": { "type": "string", "format": "uri", "pattern": "^https?://" }
      }
    }
  },
  "allOf": [
    {
      "if": { "properties": { "type": { "const": "真题改编" } } },
      "then": { "properties": { "source": { "required": ["examReference"], "maxProperties": 1 } } }
    },
    {
      "if": { "properties": { "type": { "const": "新闻" } } },
      "then": { "properties": { "source": { "required": ["name", "date", "url"], "maxProperties": 3 } } }
    },
    {
      "if": { "properties": { "type": { "const": "原创故事" } } },
      "then": { "properties": { "source": { "maxProperties": 0 } } }
    },
    {
      "if": { "properties": { "collection": { "const": "daily" } }, "required": ["collection"] },
      "then": { "required": ["day"] }
    },
    {
      "if": { "properties": { "collection": { "const": "papers" } }, "required": ["collection"] },
      "then": { "required": ["session", "passage"] }
    }
  ],
  "$defs": {
    "nonempty": { "type": "string", "minLength": 1 },
    "paragraphs": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/nonempty" } },
    "gloss": {
      "type": "object",
      "additionalProperties": false,
      "required": ["word", "pos", "ipa", "meaningZh", "definitionEn"],
      "properties": {
        "word": { "$ref": "#/$defs/nonempty" },
        "pos": { "$ref": "#/$defs/nonempty" },
        "ipa": { "$ref": "#/$defs/nonempty" },
        "meaningZh": { "$ref": "#/$defs/nonempty" },
        "definitionEn": { "$ref": "#/$defs/nonempty" }
      }
    },
    "question": {
      "type": "object",
      "additionalProperties": false,
      "required": ["prompt", "options", "answer", "explanation"],
      "properties": {
        "prompt": { "$ref": "#/$defs/nonempty" },
        "options": {
          "type": "array",
          "minItems": 4,
          "maxItems": 4,
          "uniqueItems": true,
          "items": { "$ref": "#/$defs/nonempty" }
        },
        "answer": { "type": "integer", "minimum": 0, "maximum": 3 },
        "explanation": { "$ref": "#/$defs/nonempty" }
      }
    },
    "coreWord": {
      "type": "object",
      "additionalProperties": false,
      "required": ["word", "pos", "meaningZh", "exampleEn"],
      "properties": {
        "word": { "$ref": "#/$defs/nonempty" },
        "pos": { "$ref": "#/$defs/nonempty" },
        "meaningZh": { "$ref": "#/$defs/nonempty" },
        "exampleEn": { "$ref": "#/$defs/nonempty" }
      }
    }
  }
}
```

微型数据实例仅用占位符演示字段、题量和核心词汇数量。示意正文与词表不用于生产内容，正式数据必须通过正文覆盖率和词数检查。`answer` 从 0 开始，对应 A–D。

```json
{
  "id": "cet4-d6",
  "level": "CET-4",
  "day": 6,
  "type": "原创故事",
  "title": "［标题占位］",
  "topic": "文化",
  "bodyEn": ["[BODY PLACEHOLDER]"],
  "translationZh": ["［译文占位］"],
  "glossary": {
    "placeholder": { "word": "placeholder", "pos": "名词", "ipa": "/ˈpleɪshəʊldə/", "meaningZh": "占位符", "definitionEn": "a temporary stand-in" }
  },
  "questions": [
    { "prompt": "［细节题占位］", "options": ["［选项 A］", "［选项 B］", "［选项 C］", "［选项 D］"], "answer": 0, "explanation": "［解析占位］" },
    { "prompt": "［主旨题占位］", "options": ["［选项 A］", "［选项 B］", "［选项 C］", "［选项 D］"], "answer": 1, "explanation": "［解析占位］" },
    { "prompt": "［推断题占位］", "options": ["［选项 A］", "［选项 B］", "［选项 C］", "［选项 D］"], "answer": 2, "explanation": "［解析占位］" }
  ],
  "coreVocabulary": [
    { "word": "[WORD A]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE A]" },
    { "word": "[WORD B]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE B]" },
    { "word": "[WORD C]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE C]" },
    { "word": "[WORD D]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE D]" },
    { "word": "[WORD E]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE E]" },
    { "word": "[WORD F]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE F]" },
    { "word": "[WORD G]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE G]" },
    { "word": "[WORD H]", "pos": "［词性］", "meaningZh": "［释义］", "exampleEn": "[EXAMPLE H]" }
  ],
  "source": {}
}
```

## 4. 技术与状态

- 交付 `index.html`，内嵌 CSS、原生 JS 和 application/json 数据。使用静态 HTTP(S) 服务，打开即可运行。页面导航使用站内视图，全站练习不依赖运行时联网查询。正文和释义作为文本写入页面，来源链接只允许 HTTP(S)。
- 逐段扫描英文正文，匹配连续英文字母及字母间的直撇号、弯撇号或连字符（含不换行连字符）。缩写里的点号、长短破折号、空格、数字和其他标点均分隔词，不计入词数。纯数字不算词。缩约词、所有格与连字符复合词均计 1 词。标题、译文、题目与例句不参与计数。各段匹配数求和，预计阅读时间为词数除以 100 后向上取整，最少 1 分钟。
- 匹配词渲染为可获焦的可点击 span，具备按钮语义，支持 Enter 和空格。其余字符及段落顺序原样呈现。查询键转小写，弯撇号转直撇号，不换行连字符转普通连字符。对每段匹配到的词从 1 开始编号，优先查询「归一化词形@段号.词号」，再查归一化词形。屈折形式和缩约词直接收录原词形键，词条的 `word` 可填原形。缺词时仍弹卡，显示原词和「暂无释义」，隐藏收藏按钮；内容验收要求正式语料零缺词。
- 首次成功打开时记录设备本地日期为 Day 1，四级和六级共用起始日。按本地日历日期差加 1 得到今日推荐，最小 Day 1，七天后保持 Day 7。跨月、跨年和夏令时按日历天计算。每次打开、页面重新获得焦点或跨过本地午夜时重算推荐；用户正在看的文章不自动跳转。
- 首次成功交卷即完成该篇，当天自动打卡一次；归档与今日推荐规则相同。提交不限正确率，重做同篇可用于当日打卡。已读文章数按唯一文章 ID 计，已读天数按打卡日期去重，全站共用日历。连续天数从今天向前数连续日期，今天尚未打卡则从昨天开始，昨天也未打卡时显示 0。
- 所有需跨刷新保留的状态存入以下 localStorage 键。选题、交卷反馈、卡片、当前文章、页面位置及自测揭晓状态仅在当前页面会话使用。读取缺失或损坏的键时使用该键默认值。存储不可用时在当前页面保留临时数据并提示「此设备暂时无法保存学习记录」。

| localStorage 键 | 数据结构与默认值 |
|---|---|
| `cet-reading:v1:settings` | 对象，`level` 为 CET-4 或 CET-6（默认 CET-4），`startedOn` 为首次本地日期（YYYY-MM-DD），`showTranslation` 为布尔值（默认 false，跨文章共用） |
| `cet-reading:v1:vocabulary` | 对象，默认空。以「文章 ID + 释义命中键」作为收藏标识，值含 `articleId`、`glossKey`、`word`、`pos`、`ipa`、`meaningZh`、`definitionEn`、`savedAt`（ISO 时间）。同一文章同一词义只存一次，不同语境释义可分别收藏 |
| `cet-reading:v1:progress` | 对象，含 `completedOn`，以文章 ID 映射首次完成日期，及 `checkInDates`，由去重的 YYYY-MM-DD 组成的数组。默认分别为空对象、空数组。一次交卷将两项合并为一次写入，显示数字从原始记录派生 |

## 5. 视觉与交互

- 页面按 320 px 起设计，单栏，手机左右留白 16 px，正文区最大宽度约 680 px。用暖白 #FAF9F6、深墨 #20262A、深青 #185E53 三个主色。标题 24 px，中文界面 16 px，英文正文 18 px、行高 1.7，反馈和辅助信息至少 14 px。导航、按钮和题目选项触区至少 44 px 高，正文词保持自然断行并显示清晰焦点。
- 顶部放级别切换、阅读和生词本入口。进度区显示「已读文章 n/7」（当前级）、「已读 n 天」和「连续打卡 n 天」（全站）。Day 列可横向滚动，用「今日」「已完成」文字区分状态。文章标题下显示类型、词数和预计阅读分钟数。
- 点词高亮被选词，底部弹出卡片并聚焦关闭按钮。卡片显示命中词、音标、词性、中文释义、英文简释和带文字标签的星标。支持点遮罩、关闭键与 Esc 关闭，关闭后焦点返回原词。弹层内可滚动，背景滚动锁定，底部预留手机安全区。
- 「显示全文翻译」按钮在文章下方展开译文并更新标签为「收起全文翻译」。每题使用单选，三题选齐才可交卷，按钮旁显示已选题数。交卷后锁定当次选择，显示分数、每题「正确／错误」、正确选项与解析，同时更新打卡区。提供「重做本篇」，清空选择与反馈，保留本地完成及打卡记录。
- 生词本按最近收藏排序，展示词、音标、词性、释义及取消收藏按钮。自测模式初始遮住全部中英文释义，每条可独立点按揭晓或再遮住，重新进入自测时恢复遮盖。列表为空时显示「点正文里的单词，再点星标即可收藏」。核心词汇在题目下方列出词性、中文释义和英文例句。

## 6. 交付验收清单

- [ ] 在无构建的静态服务访问唯一 HTML，加载完成后断网，切级、阅读、点词、交卷和复习仍能操作。
- [ ] 四级和六级各 7 篇，逐篇点击 Day 1–7，核查标题、段落、类型、来源、完整译文、三题及核心词汇均对应当前文章。核查 10／2／2 的总分配、每级 5／1／1 和七类题材各一次。
- [ ] 全部数据通过单篇 Schema 与跨篇检查，逐项核查真题改写、新闻出处、题目答案依据和译文。正文符合对应词数区间，180 词显示 2 分钟，220 词显示 3 分钟，100 词显示 1 分钟。
- [ ] 枚举 14 篇正文的分词结果并核查词典覆盖。抽测大小写、弯撇号、连字符和同形异义，验证词卡正确信息、键盘开关和焦点恢复。临时移除一个词条验证「暂无释义」降级。
- [ ] 每个级别至少验证一篇译文可展开、可收起，重载保留开关偏好，译文对应当前文章且英文仍可点词。
- [ ] 逐篇验证三题都有四个选项，至少用全对与混合答案两种路径核对反馈、分数和解析。确认未答齐不能交卷，重做清空本轮答案。
- [ ] 收藏后重载、切级并打开生词本，检查记录仍在，重复收藏同一词义不产生重复记录。验证自测遮盖、独立揭晓及再次遮盖，删除后刷新确认已移除。
- [ ] 模拟首次访问、跨午夜、跨月和第八天，确认推荐 Day 从 1 递进到 7 后保持。验证同日双级交卷只增加一个已读日、历史篇和重做可打卡、连续两日为 2、断一天后按规则重算。刷新后核对累计已读、连续打卡和已完成标签。
- [ ] 注入损坏的 localStorage 数据，并模拟存储被禁用，检查默认值恢复及临时状态提示。用一篇文章完成「打开、阅读、查词、交卷」走查，目标 5 分钟内。
- [ ] 以 320 px 及常见手机宽度检查无横向页面溢出、底部卡片可关闭；检查桌面布局和键盘操作。至少在移动端 Safari 或 Chrome 与桌面 Chrome 实测。从首次加载到完整走查均无控制台报错。

## 7. 真题库扩版（v2，2026-11-28）

- 范围：2021-06 至 2026-06 共 11 场 × CET-4/CET-6 × Section C 2 篇 = 44 篇，一对一改编，保留原真题题材、难度、篇幅、结构与出题角度，用自己的话重写，禁止全文照搬；每篇 source.examReference 格式为「CET-4 2021年6月 Section C Passage 1 改编」。
- 篇幅：CET-4 300–350 词，CET-6 400–460 词（调研核实：CET-6 Section C 原文约 441–454 词，任务书原写的 350–400 词与实际不符，已按实测修正）。
- 文件命名：cet4-YYYYMM-p1/p2.json、cet6-YYYYMM-p1/p2.json；字段与每日篇完全一致，另加 collection="papers"、session="YYYY-MM"、passage=1/2，day 为 null。
- 网站：保留每日阅读首页；新增「真题库」视图，按年份（2021–2026）、级别、场次（6月/12月）筛选，列出 44 篇并标明来源场次；篇章页功能与每日篇一致（点词翻译、全文翻译开关、做题反馈、生词本、打卡）。localStorage 键不变，progress.completedOn 以文章 ID 为键，真题库与每日共用打卡日历。
- 清单文件：papers-inventory.md（11 场 × 2 级 × 2 篇的题材/难度/出题角度核查表）。

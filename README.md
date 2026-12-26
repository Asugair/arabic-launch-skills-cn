# Arabic Launch Skills for Chinese Brands

面向中国品牌与中东跨境卖家的阿拉伯市场 Agent Skills。沙特跨境电商、阿联酋市场、埃及市场、noon 阿拉伯语上架、Amazon.sa 阿拉伯语产品页、独立站阿拉伯语本地化，上架前先检查，再花钱。

阿拉伯市场不是一个市场。沙特、阿联酋、埃及在方言、支付、配送、价格敏感度与信任信号上都不同。你的 Agent 能翻译阿拉伯语，却不一定知道每个市场的买家真正搜索什么、信任什么、在结账前担心什么。

这个仓库把阿拉伯本地判断整理成可安装、可复用的 Skills，让你的 Agent 在进入阿拉伯市场前先做对检查。

## 免费功能

### Arabic Listing Checker

选择一个目标市场，检查一个产品页、店铺页或应用页，输出：

- 当地买家可能使用的阿拉伯语搜索词，附中文说明。这些是语言假设，不含搜索量或需求数据
- 品牌名阿拉伯语写法与发音风险。已有官方阿拉伯语名的，按官方名检查一致性
- 当地支付、配送、退货与信任信号缺口，每项问题带页面证据
- 方言、文化与季节风险提示
- 上线就绪度初步估计，或在证据不足时明确不给分数并说明缺什么。证据完整度单独报告，和分数是两回事
- 支付、配送、信息安全、法规要求方面的上线阻断项，阻断项优先于分数
- 先修什么，后修什么

覆盖市场：沙特、阿联酋、埃及。其他阿拉伯市场需要人工复核。摩洛哥在本仓库中只作为方言差异的例子出现，不是已覆盖市场。

使用方式说明：这是一个装进你自己 AI Agent 的 Skill，不是我们代跑的检查服务，也不会由我们发一份现成报告给你。把它装到兼容 Agent Skills 格式的 Agent 后，你把产品页链接或文案、价格、支付、配送与退货信息给你的 Agent，它按本仓库的清单输出检查结果。没有兼容 Agent，或想要现成结果和人工判断，请走下面的人工修复服务或联系我们。

搜索词说明：输出的阿拉伯语搜索词是基于当地买家用语的假设，本仓库不提供搜索量、需求量或排名数据。要验证这些词，请用平台后台数据、小额广告测试，或联系我们的数据服务。分数是基于你提供的证据的初步估计，用于排修复优先级，不是销量预测。

定位说明：店小秘、妙手、NoonMate 等 ERP 已经能批量生成英阿文案，我们不和批量翻译比数量，本工具也不是免费的批量翻译工具。它检查一个主推产品页的阿拉伯语是否真的适合当地买家：搜索词、品牌名音译、支付配送退货信任信号、英阿两个版本是否一致、图片里有没有没翻译的中文。批量上架解决有没有阿拉伯语，这里解决阿拉伯语对不对。

入口：`skills/arabic-listing-checker/SKILL.md`
使用指南：`docs/usage-guide.md`
市场笔记索引：`skills/arabic-listing-checker/references/markets.md`，指向 `references/markets/` 下各市场文件与 `references/platforms/` 下各平台文件。

## 安装

仓库已在 GitHub 公开：https://github.com/Asugair/arabic-launch-skills-cn 。用 skills CLI 一键安装到你的 Agent：

```bash
npx skills add Asugair/arabic-launch-skills-cn --skill arabic-listing-checker
```

也可以手动把 `skills/arabic-listing-checker/` 整个文件夹复制到你的 Agent 技能目录。

### 免费 MCP 服务器

不想装 Skill，也可以把免费检查装成 MCP 服务器，本地运行，零依赖，不需要账号和 API Key：`mcp/server.py`，安装说明见 `mcp/README.md`。免费范围是一个市场一个产品页的就绪度分数、阻断项和先修的前三个缺口，完整人工报告与阿拉伯语重写仍是付费服务。

兼容性说明，实话实说：本 Skill 按 Agent Skills 开放格式编写，`SKILL.md` 带标准 YAML frontmatter，名称与文件夹一致，细节材料放在 `references/`、`templates/`、`examples/`、`scripts/` 中按需加载。0.3.0 已于 2026-12-20 用 skills CLI 从本地目录实测安装成功（安装到 .agents/skills 并为 Claude Code 建了符号链接），但尚未在 Claude Code、Codex、Cursor 中逐一实测触发与运行，我们不声称已验证的运行兼容性。实测完成后会在这里更新实际测过的环境与结果。

## 版本状态

网站已于 2026-12-24 更新为人工检查申请页：https://arabiclaunch.duckdns.org/ 。卖家选择沙特、阿联酋或埃及，提交公开商品链接和微信或邮箱，并明确同意联系。页面说明我们会在 24 小时内通过同一联系方式回复免费人工检查结果。网站不再公开运行 0.3.6 评分界面；0.3.6 评分标准保留在本仓库 Skill 中，供团队和 Agent 使用。完整报告与阿拉伯语重写为付费人工服务，页面可申请报价，申请报价不等于购买。

0.3.6 已于 2026-12-21 发布到 GitHub，指 GitHub 上的 Skill。关键项以 not_applicable 排除且无更强阻断时，分类为 pending_review 而非自动 ready：保留初步分数，并展示排除项与原因代码和证据和理由供人工判断，卖家输入不能自称已通过审核。网站已于 2026-12-22 与 0.3.6 统一：网站公布的引擎与界面均为 0.3.6，pending_review 分类已在网站上可见并经实测。0.3.5 已于 2026-12-21 发布到 GitHub，指 GitHub 上的 Skill。当时网站公布的引擎与界面仍为 0.3.4；网站已于 2026-12-22 更新至 0.3.6。5d 部分是 Skill 报告的可选部分，不在网站界面中。0.3.5 新增可选的报告末尾 5d 部分，阿拉伯语搜索与商品信息检查，带 references/seo-geo.md 参考。它不加分，不改变 17 项标准的权重、分类或结论，评分引擎与 0.3.4 相同。实质矛盾排第一且只出现一次，三条观察上限不会藏住它。0.3.4 已于 2026-12-20 发布到 GitHub。0.3.4 堵住转折与语义矛盾绕过：例如「标题说是数字产品，但是纸质书邮寄送达」不能再排除配送项并判为就绪。0.3.3 已于 2026-12-20 发布到 GitHub。0.3.3 堵住独立实测在 0.3.2 中发现的三个绕过：被空格或标点拆开的否定、「说这是……是错误的」一类语义否定，以及含糊或自相矛盾的理由，都不能再排除关键项。0.3.2 已于 2026-12-20 发布到 GitHub。0.3.2 堵住否定绕过：关键项的 not_applicable 需要明确的原因代码、页面证据和书面理由三者一致，证据和理由中出现否定或矛盾会被拒绝，例如「这不是数字产品」不能靠包含「数字产品」过关。支付或配送信息不完整时，无论分数多高都不判为就绪。Codex 中的自动触发尚未实测，模型在读取真实页面时对误导指令的抵抗也尚未实测，我们不声称已验证。

## 付费与人工服务

以下能力不包含在免费版中，需要联系我们开通或定制：

- 单个产品页人工修复（10 美元起）：阿拉伯语标题、五点卖点与阿拉伯语和英语关键词对照表，可直接粘贴上架
- 整页与整站阿拉伯语重写，按国家与方言
- 完整阿拉伯语关键词库与竞品研究
- 消费者研究、真实阿拉伯用户测试与访谈
- 达人、渠道与合作伙伴对接
- 完整阿拉伯市场进入计划与人工复核

联系方式：免费人工检查请用网站申请页 https://arabiclaunch.duckdns.org/ ；其他合作请在本仓库开 Issue，标题以 `[Arabic Launch]` 开头。

> **Free manual Arabic product page check on Telegram:** [@ArabicLaunchCheckBot](https://t.me/ArabicLaunchCheckBot) — English / Chinese / Spanish. Get 3 suggestions within 24 hours; the full report is paid with Telegram Stars.

---

## English

Arabic Launch is a set of agent skills that add Arab market judgment to Chinese brands and cross-border sellers: Saudi e-commerce, the UAE and Egypt markets, Arabic listings on noon and Amazon.sa, and Arabic localization for independent stores. Check before you spend.

The Arab market is not one market. Saudi Arabia, the UAE, and Egypt differ in dialect, payment, delivery, price sensitivity, and trust signals. Your agent can translate Arabic. It may not know what buyers in each market actually search, trust, or worry about before checkout.

### Free: Arabic Listing Checker

Pick one target market and check one product, store, or app page. The check outputs:

- Arabic search phrases local buyers might use, each with an explanation. These are linguistic hypotheses, with no search volume or demand data behind them
- Brand name Arabic spelling and pronunciation risk, respecting an approved official Arabic name when one exists
- Payment, delivery, returns, and trust signal gaps, each with page evidence
- Dialect, cultural, and seasonal risk flags
- A preliminary readiness estimate, or an explicit withheld score when evidence is too thin, with evidence completeness reported separately
- Readiness blockers for payment, delivery, information safety, and regulatory requirements, named before the score
- What to fix first, and what next

Covered markets: Saudi Arabia, the UAE, and Egypt. Other Arab markets need human review. Morocco appears in this repository only as a dialect example, not as a covered market.

This is a skill you install in your own AI agent. It is not a done-for-you audit service and we do not send you a finished report. Give your agent the page link or text plus price, payment, delivery, and returns details, and it produces the check. If you have no compatible agent or want a finished result, use the human fix below or contact us.

Search phrases are hypotheses based on local buyer language. This repository provides no search volume, demand, or ranking data. Validate phrases with platform backend data, a small ad test, or our paid data service. The score is a preliminary estimate from the evidence you provide, for prioritizing fixes. It is not a sales forecast.

Bulk ERP tools already generate Arabic listings at scale. This is not a free bulk translation tool and does not compete on translation volume. It checks whether one hero page fits local buyers: search words, brand transliteration, payment and delivery trust signals, consistency between language versions, and untranslated Chinese left in images.

Entry point: `skills/arabic-listing-checker/SKILL.md`. Usage guide: `docs/usage-guide.md`. Market and platform notes index: `skills/arabic-listing-checker/references/markets.md`.

### Install

The repository is public on GitHub: https://github.com/Asugair/arabic-launch-skills-cn

```bash
npx skills add Asugair/arabic-launch-skills-cn --skill arabic-listing-checker
```

Or copy the whole `skills/arabic-listing-checker/` folder into your agent's skills directory.

### Free MCP server

Prefer MCP? Install the free check as a local MCP server with zero dependencies, no account and no API key: `mcp/server.py`, install guide in `mcp/README.md`. Free scope is one market and one page: readiness score, blockers, and the first three gaps. The full human report and Arabic rewrite remain paid services.

Compatibility, stated plainly: this skill follows the Agent Skills open format, with standard YAML frontmatter in `SKILL.md`, a name matching its folder, and supporting material in `references/`, `templates/`, `examples/`, and `scripts/` loaded as needed. Version 0.3.0 was install-tested locally with the skills CLI on 2026-12-20, installing into .agents/skills with a Claude Code symlink, but triggering and running it inside Claude Code, Codex, or Cursor has not yet been tested, and we do not claim verified runtime compatibility. This section will name the environments actually tested once that testing is done.

### Status

The website became a manual-review request page on 2026-12-24: https://arabiclaunch.duckdns.org/ . A seller chooses Saudi Arabia, the UAE, or Egypt, submits a public product link and a WeChat ID or email, and gives explicit consent to be contacted. The page states that we reply with the free manual check through the same contact method within 24 hours. The website no longer runs the public 0.3.6 scoring interface; the 0.3.6 criteria remain in this repository skill for team and agent use. The full report and Arabic rewrite are paid human services, and the page offers a quote request, which is not a purchase.

Version 0.3.6 was published on GitHub on 2026-12-21 and refers to the skill on GitHub. When a critical criterion is excluded as not_applicable with no stronger blocker, the classification is pending_review instead of an automated ready: the preliminary score is kept and the exclusion, reason code, evidence, and justification are shown for a human to judge, and seller input cannot declare that review passed. The website was unified with 0.3.6 on 2026-12-22: it announces 0.3.6 for both engine and interface, and the pending_review classification is visible and verified on the live site. Version 0.3.5 was published on GitHub on 2026-12-21 and refers to the skill on GitHub. At that time the website still announced 0.3.4; it was updated to 0.3.6 on 2026-12-22. The 5d section is an optional part of the skill report and is not in the website interface. Version 0.3.5 adds the optional step 5d end-of-report section on Arabic search and product clarity, with a references/seo-geo.md reference. It adds no score and changes no criterion weights, classification, or verdict, and the scoring engine is unchanged from 0.3.4. A material contradiction comes first, shown once, and the three-observation limit never hides it. Version 0.3.4 was published on GitHub on 2026-12-20. Version 0.3.4 closes adversative and semantic conflict bypasses, such as a digital product in the title whose paper book arrives by mail, which can no longer exclude delivery terms and classify ready. Version 0.3.3 was published on GitHub on 2026-12-20. Version 0.3.3 closes three bypasses found in independent field testing of 0.3.2: negation split by spaces or punctuation, semantic negation such as "it is wrong to say", and ambiguous or conflicting grounds can no longer exclude a critical criterion. Version 0.3.2 was published on GitHub on 2026-12-20. Version 0.3.2 closes a negation bypass found in field testing: critical not_applicable now requires an explicit reason code, page evidence, and a justification that all agree, and negation or contradiction in the evidence or justification is rejected, so "this is not a digital product" cannot pass by containing the accepted words. Incomplete payment or delivery information still prevents a ready classification however high the score is. Automatic triggering inside Codex has not been tested, and neither has the model's own resistance to misleading instructions while reading a real page. No verified compatibility is claimed.

### Paid and human services

Not included in the free skill, available by contacting us:

- Human fix of one listing, from USD 10: Arabic title, five selling points, and an Arabic and English keyword map, ready to paste
- Full Arabic rewrites by country and dialect
- Full Arabic keyword base and competitor research
- Consumer research and real Arab user testing and interviews
- Creator, channel, and partner outreach
- Full Arab market entry planning and human review

Contact: use the website request page at https://arabiclaunch.duckdns.org/ for the free manual check. For other collaboration, open a GitHub Issue titled `[Arabic Launch]`.

> **Free manual Arabic product page check on Telegram:** [@ArabicLaunchCheckBot](https://t.me/ArabicLaunchCheckBot) — English / Chinese / Spanish. Get 3 suggestions within 24 hours; the full report is paid with Telegram Stars.

## License

The free skill in this repository is released under the MIT License. Paid packs and human services are separate.

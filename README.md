# Arabic Launch Skills for Chinese Brands

面向中国品牌与卖家的阿拉伯市场 Agent Skills。

阿拉伯市场不是一个市场。沙特、阿联酋、埃及、科威特、卡塔尔与摩洛哥在方言、支付、配送、价格敏感度与信任信号上都不同。你的 Agent 能翻译阿拉伯语，却不一定知道每个市场的买家真正搜索什么、信任什么、在结账前担心什么。

这个仓库把阿拉伯本地判断整理成可安装、可复用的 Skills，让你的 Agent 在进入阿拉伯市场前先做对检查。

## 免费功能

### Arabic Listing Checker

选择一个目标市场，检查一个产品页、店铺页或应用页，输出：

- 当地买家可能使用的阿拉伯语搜索词
- 品牌名阿拉伯语写法与发音风险
- 当地支付、配送、退货与信任信号缺口
- 方言、文化与季节风险
- 0 到 100 的上线就绪度评分
- 先修什么，后修什么

首批市场：沙特、阿联酋、埃及。随后扩展科威特、卡塔尔与摩洛哥。

入口：`skills/arabic-listing-checker/SKILL.md`

定位说明：店小秘、妙手、NoonMate 等 ERP 已经能批量生成英阿文案，我们不和批量翻译比数量。本工具检查一个主推产品页的阿拉伯语是否真的适合当地买家：搜索词、品牌名音译、支付配送退货信任信号，以及英阿两个版本是否一致。批量上架解决有没有阿拉伯语，这里解决阿拉伯语对不对。

## 安装

本仓库发布到 GitHub 后，可用 skills CLI 一键安装到 Claude Code、Codex、Cursor 等 Agent：

```bash
npx skills add Asugair/arabic-launch-skills-cn --skill arabic-listing-checker
```

也可以手动把 `skills/arabic-listing-checker/` 整个文件夹复制到你的 Agent 技能目录，例如 Claude Code 的 `~/.claude/skills/`。

## 付费与人工服务

以下能力不包含在免费版中，需要联系我们开通或定制：

- 单个产品页人工修复（10 美元起）：阿拉伯语标题、五点卖点与阿拉伯语和英语关键词对照表，可直接粘贴上架
- 完整阿拉伯语关键词库与竞品价格追踪
- 按国家与方言重写广告和产品页
- 真实阿拉伯用户测试与访谈
- 达人、渠道与合作伙伴对接
- 完整阿拉伯市场上线计划与人工复核

联系方式：请在本仓库开 Issue，标题以 `[Arabic Launch]` 开头。

## English

Arabic Launch is a set of agent skills that add Arab market judgment to Chinese brands and sellers. The Arab market is not one market: Saudi Arabia, the UAE, Egypt, Kuwait, Qatar, and Morocco differ in dialect, payment, delivery, price sensitivity, and trust signals.

The free Arabic Listing Checker audits one product, store, or app page for one chosen market. First markets are Saudi Arabia, the UAE, and Egypt.

A human fix of one listing (Arabic title, five selling points, and an Arabic and English keyword map, ready to paste) is the entry paid service at USD 10. Paid data packs, country-specific Arabic copywriting, real Arab user testing, creator and partner outreach, and full launch planning are available by contacting us through a GitHub Issue titled `[Arabic Launch]`.

## Status

Version 0.2.3, early and actively improved. Feedback from Chinese sellers entering Arab markets is welcome.

## License

The free skill in this repository is released under the MIT License. Paid packs and human services are separate.

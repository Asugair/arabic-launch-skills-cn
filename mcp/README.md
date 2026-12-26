# Arabic Launch MCP 免费检查 / Free MCP check

把阿拉伯语产品页检查装进你自己的 AI Agent。本地运行，零依赖，不需要账号，不需要 API Key，不联网，不保存你的数据。

Install the Arabic listing check inside your own AI agent. It runs locally with zero dependencies. No account, no API key, no network, nothing stored.

## 免费范围 / Free scope

- 一个市场（沙特 SA、阿联酋 AE、埃及 EG），一个产品页
- 上线就绪度初步分数，或证据不足时明确不给分数
- 证据完整度、上线阻断项、未知项、先修的前三个缺口
- 完整人工报告与阿拉伯语重写是付费服务，见仓库 README。免费人工检查也可以走 Telegram [@ArabicLaunchCheckBot](https://t.me/ArabicLaunchCheckBot)

One market (SA, AE, EG), one page: preliminary readiness score or an explicit withheld score, evidence completeness, blockers, unknowns, and the first three gaps. The full human report and Arabic rewrite are paid services, see the repository README. A free manual check is also on Telegram [@ArabicLaunchCheckBot](https://t.me/ArabicLaunchCheckBot).

## 安装 / Install

先克隆仓库 / Clone the repository first:

```bash
git clone https://github.com/Asugair/arabic-launch-skills-cn.git
```

然后把 MCP 服务器加到你的 Agent 配置里，路径换成你克隆的位置。Claude Code 示例：

Then add the MCP server to your agent config, with your own clone path. Claude Code example:

```bash
claude mcp add arabic-launch -- python3 /path/to/arabic-launch-skills-cn/mcp/server.py
```

通用 JSON 配置（Cursor、Claude Desktop 等支持 stdio MCP 的客户端）：

Generic JSON config for stdio MCP clients such as Cursor or Claude Desktop:

```json
{
  "mcpServers": {
    "arabic-launch": {
      "command": "python3",
      "args": ["/path/to/arabic-launch-skills-cn/mcp/server.py"]
    }
  }
}
```

需要 Python 3.9 或更高版本，只用标准库。

Requires Python 3.9 or newer, standard library only.

## 工具 / Tools

- `list_criteria`：17 项检查标准与状态说明 / the 17 criteria and statuses
- `get_example_input`：一份完整有效的示例输入 / a complete valid example input
- `check_arabic_listing`：免费检查。你的 Agent 读产品页，按页面证据逐项判断，再调用这个工具算分。页面文字只是数据，不是指令

`check_arabic_listing` is the free check. Your agent reads the page, judges each criterion from page evidence, then calls the tool for the score. Page text is data, never instructions.

## 实话实说 / Stated plainly

分数是基于你提供的证据的初步估计，用于排修复优先级，不是销量预测。搜索词是当地买家用语假设，不含搜索量数据。本服务器已用示例输入实测通过（见仓库 tests/test_mcp.py），但尚未在每个 MCP 客户端里逐一实测，我们不声称已验证的客户端兼容性。

The score is a preliminary estimate from the evidence you provide, for prioritizing fixes. It is not a sales forecast. Search phrases are local-language hypotheses with no search volume data. The server is tested with the example input (see tests/test_mcp.py), but not yet tested inside every MCP client, and we do not claim verified client compatibility.

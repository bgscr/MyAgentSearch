# A 股行情卡片交付与待办

## 本次交付目标

在干净的 Python 环境安装发行包后，用同一条命令查询沪、深、北交易所的 A 股。调用方能从单份 JSON 取出证券名称、价格、行情时间、证据和质量状态，并用退出码区分输入错误、拿不到行情和程序错误。

## 使用

在仓库根目录运行以下命令。Windows PowerShell 可用 `py -m pip` 替代 `python -m pip`。

```shell
python -m pip install -c constraints.txt .
agent-reach stock-card 600519
agent-reach stock-card SZ000001
agent-reach stock-card BJ920002
```

默认使用腾讯财经公开行情，无需配置账户。传入六位代码时，CLI 会根据代码范围确定候选交易所。数据源还会核对返回证券的身份。可以用 `agent-reach stock-card 600519 --provider xueqiu` 单独检查雪球路径。

在 PowerShell 中可直接读取结构化字段。

```powershell
$card = agent-reach stock-card 600519 | ConvertFrom-Json
$market = $card.quote.data.market_snapshot
$card.identity.data.name.value
$market.current.value
$market.market_time.value
$card.data_quality.data.sources | Select-Object provider, publisher
```

| 退出码 | 调用方可见结果 |
| --- | --- |
| 0 | 卡片包含可用行情。`quote.status=partial` 时按字段读取缺口和时间。 |
| 1 | 程序内部错误，返回错误对象。 |
| 2 | 参数、输出格式或股票代码有误，返回错误对象。 |
| 3 | 已生成卡片，行情来源未提供可选用的核心数据。 |
| 4 | 卡片未通过结构或语义校验，返回错误对象。 |

### 在本机使用已获授权的雪球会话

Windows 用户可在本地 PowerShell 窗口运行以下命令，在隐藏输入提示中输入已获授权的 `xq_a_token` 值。当前 Windows 用户在本机启动的其他进程（包括已打开的 Codex）可以读取这项专用凭据。配置成功后可以关闭终端。[Windows 凭据存储](https://learn.microsoft.com/en-us/windows/win32/api/wincred/ns-wincred-credentialw)

```powershell
agent-reach configure xueqiu-session
agent-reach configure xueqiu-session --status
```

`--status` 仅在本地检查是否已有配置，输出 `{"configured": true}` 或 `{"configured": false}`。授权到期时重新运行配置命令可更换令牌。采样结束后用 `agent-reach configure xueqiu-session --clear` 移除这个 Windows 凭据。若此前设置过环境变量或旧配置文件中的 `xueqiu_cookie`，这些独立来源仍需在原处管理。

仅在一个临时终端使用时，也可以使用 PowerShell 7.1 或更高版本的掩码输入。查询按顺序使用当前进程的 `XUEQIU_COOKIE`、Windows 专用凭据及 `~/.agent-reach/config.yaml` 中的旧配置。

```powershell
try {
    $env:XUEQIU_COOKIE = 'xq_a_token=' + (Read-Host '雪球 xq_a_token' -MaskInput)
    if ($env:XUEQIU_COOKIE -eq 'xq_a_token=') { throw '没有输入会话令牌' }
    agent-reach stock-card SH600519 --provider xueqiu
} finally {
    Remove-Item -LiteralPath Env:XUEQIU_COOKIE -ErrorAction SilentlyContinue
}
```

采样命令也需要在同一个 `try` 块内运行，以便继承该会话。请只分享脱敏采样结果，令牌留在本机。

## 交付记录和验收入口

| 工作 | 验收入口与状态 |
| --- | --- |
| CLI、代码解析和错误输出 · #2 | `tests/test_stock_card_cli.py` 覆盖有效范围、北交所旧代码、错误前缀和退出码。 |
| 证据采集 · #3 | 生产适配器检测响应证券，记录来源和摘要。雪球的未核验单位与估值保留为候选。 |
| 重试与候选选择 · #4 | 合成测试覆盖超时预算、一次重试、限流和相互冲突的返回。腾讯与雪球分别调用。 |
| 交易时段 · #5 | 内置沪深北规则自 2026-07-06 起生效。休市表覆盖 2026 年，超出已知日历返回 `unknown`。[规则和休市来源](research/phase1-quote-vertical-slice-facts.md) |
| 规范 JSON 与安装验收 · #6 | 构建并安装 wheel；验证打包的 schema、逐字段证据关联、错误输出以及真实 CLI。 |
| 沪深北公开行情 | 2026-11-28 休市期间，腾讯分别返回 SH600519、SZ000001、BJ920002 的 11 月 27 日行情。收盘后的来源快照时间不能证明成交发生于该时刻。[来源决策](adr/0007-public-tencent-stock-quotes.md) |

2026-11-28 在 Windows 上验证了发行包 `1.5.0+myagentsearch.1`。Python 3.12 全套测试 551 项通过、30 项平台或权限相关用例跳过，Ruff 和 mypy 通过。Python 3.10 与 3.12 的独立安装环境各通过 152 项股票测试。安装版还通过了三市场实网查询、空标准错误和错配代码退出码检查。

开发环境使用 Graphify 0.9.123、RTK 1.2.1、pytest 9.2.0、Ruff 0.17.6 和 mypy 2.4.1。Python 开发工具及类型声明的精确版本见 [constraints.txt](../constraints.txt)。

## 留待后续的工作

雪球两项实测的准备状态、下一交易窗口、脱敏记录位置和判断标准见[雪球验收记录](research/xueqiu-live-acceptance.md)。

- **雪球正常交易时段**。需要用获准会话在沪、深、北三个市场记录脱敏观测，确认时间、单位和北交所返回代码。完成条件是三条雪球命令均取得可复核的实际结果。[#7](https://github.com/bgscr/MyAgentSearch/issues/7)
- **雪球盘后口径**。正常时段验收通过后，再比较沪深 15:00–15:05、15:05–15:30、15:30 后的数据及北交所 15:00 后的表现。确认价格、量和额各自覆盖的阶段后再调整适配器。[#8](https://github.com/bgscr/MyAgentSearch/issues/8)
- **年度维护**。三所正式公布下一年度休市表或新交易规则后，更新有来源的规则表和边界用例。腾讯成交量、成交额及估值只有取得可复核口径后才进入卡片对应字段。
- **后续产品阶段**。基本面、市场讨论和信号区段在当前卡片中显示为 `skipped`。启动这些阶段前分别确定披露来源、证据结构和验收样本。[原始规格与范围](https://github.com/bgscr/MyAgentSearch/issues/1)

GitHub 的 #1–#8 记录原雪球规格。此清单区分 fork 的可交付行情与仍需观察的原规格条件。开发和集成在本 fork 的 `main` 和一个工作树中进行。

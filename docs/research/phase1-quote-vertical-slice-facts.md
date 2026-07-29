# Phase 1 A 股行情纵切事实核验

核验日期：2026-07-29。范围仅限 Phase 1 的代码解析、行情、交易时段与仓库现有雪球采集能力。交易所事实只采用交易所官方材料；仓库行为以源码和测试为准。

## 已确认事实

### 证券代码与交易所识别

- 上交所现行《证券代码段分配指南》（2026 年第 2 次修订）把 `600`、`601`、`603`、`605` 列为主板 A 股股票，`688` 列为科创板 A 股股票；`689` 是科创板存托凭证，不应仅因以 `6` 开头而视作 A 股股票。[上交所发布通知及附件](https://www.sse.com.cn/lawandrules/guide/stock/jyglywznylc/zn/c/c_20260713_10825354.shtml)
- 深交所《证券代码区间表》（2024 年 4 月修订）将 `000***`、`001200–001999`、`002***–004***` 列为主板 A 股，将 `300000–309799` 列为创业板股票；`001001–001199` 是主板存托凭证，`309800–309999` 是创业板存托凭证。因此，三位前缀只能做候选路由，不能证明标的是 A 股或仍然上市。[深交所代码区间表](https://www.szse.cn/marketServices/technicalservice/doc/P020240510623040090566.pdf)；[当前技术服务页](https://www.szse.cn/marketServices/technicalservice/index.html)已列出 2026 年 3 月修订版，实施时应固定并复核届时最新版。
- 北交所于 2024-04-22 先为新增上市公司启用 `920000–920999` 号段，并于 2025-10-09 为存量股票启用新代码；官方通知规定，切换后交易委托、行情查询和业务办理均使用新代码。以本次核验日期为准，当前北交所股票的规范代码应为 `920***`。[北交所代码管理指南公告](https://www.bse.cn/jygl_list/200021626.html)、[存量切换上线通知](https://www.bse.cn/important_news/200026735.html)、[官方新旧代码对照表](https://www.bse.cn/service/code_mapping.html)
- 交易所官方代码材料使用六位数字证券代码；`SH`、`SZ`、`BJ` 是 CLI/数据商层的命名约定，不是上述交易所材料定义的证券代码组成部分。仓库现有雪球方法明确举例 `SH600519`、`SZ000858`，但没有 `BJ` 示例或测试。[仓库源码](../../agent_reach/channels/xueqiu.py#L161-L176)

### 交易日、交易阶段与停牌

- 沪、深、北三所现行交易规则一致规定：交易日原则上为周一至周五，法定节假日和交易所公告休市日休市；竞价交易阶段为 09:15–09:25 开盘集合竞价、09:30–11:30 与 13:00–14:57 连续竞价、14:57–15:00 收盘集合竞价。[上交所 2026 交易规则](https://www.sse.com.cn/lawandrules/sselawsrules2025/fund/trading/c/c_20260424_10817739.shtml)、[深交所 2026 交易规则](https://docs.static.szse.cn/www/lawrules/rule/trade/current/W020260424690713155663.pdf)、[北交所 2026 交易规则](https://www.bse.cn/jygl_list/200028217.html)
- 周末规则本身不足以构造交易日历；交易所另行公布年度休市安排。例如三所都发布了 2026 年节假日休市表。[上交所休市安排](https://www.sse.com.cn/disclosure/dealinstruc/closed/)、[深交所 2026 休市通知](https://www.szse.cn/disclosure/notice/t20251222_618087.html)、[北交所 2026 休市公告](https://www.bse.cn/important_news/200027428.html)
- 停牌是证券级状态，不是交易日历状态。沪深规则要求具体停复牌时间以公告为准，并明确停牌证券仍可出现在行情中；北交所规则也要求盘中临时停牌时间以公告为准。因此不能从“行情中存在”“价格未变”或旧时间戳单独推断停牌。[上交所规则停牌条款](https://www.sse.com.cn/lawandrules/sselawsrules2025/fund/trading/c/c_20260424_10817739.shtml)、[深交所规则停牌条款](https://docs.static.szse.cn/www/lawrules/rule/trade/current/W020260424690713155663.pdf)、[北交所规则停牌条款](https://www.bse.cn/jygl_list/200028217.html)

### 盘后固定价格交易

- 上交所《交易规则（2026 年修订）》发布于 2026-04-24，自 2026-07-06 施行；同日正式实施的调整把盘后固定价格交易从科创板股票扩展至全部 A 股和交易型开放式基金。交易时间为 15:05–15:30，收盘定价申报在 09:30–11:30、13:00–15:30 接受；09:30–15:05 的申报不纳入即时行情，15:05 后申报及成交才纳入。因此 15:00–15:05 是仍可接受该类申报、但尚未开始盘后撮合且不揭示该类即时行情的间隔，不是连续竞价。[规则正文及发布/生效日期](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml)、[上交所关于正式实施与扩围的说明](https://www.sse.com.cn/aboutus/mediacenter/hotandd/c/c_20260424_10816474.shtml)
- 上交所发布通知另有“此前未实施内容继续暂缓”的保留，但官方附件 3 只暂缓大宗交易部分时段和成交价安排，没有暂缓第 3.7 节盘后固定价格交易；不能把该保留误读为盘后交易仍只适用于科创板。[发布通知及附件 3](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml)
- 深交所《交易规则（2026 年修订）》同样发布于 2026-04-24，自 2026-07-06 施行；第 3.6 节将盘后固定价格交易适用范围扩为 A 股和交易型开放式基金。交易时间为 15:05–15:30，申报在 09:15–11:30、13:00–15:30 接受；09:15–15:05 的申报不纳入即时行情。因此深市 15:00–15:05 的性质与沪市相同，但上午申报起点不同。技术准备通知进一步列明主板 A 股、创业板股票和各类 ETF，并要求参与者在 2026-06-05 前完成准备。[规则正文及发布/生效通知](https://investor.szse.cn/lawrules/rule/trade/t20260424_620190.html)、[规则 PDF](https://docs.static.szse.cn/www/lawrules/rule/trade/current/W020260424690713155663.pdf)、[技术准备通知](https://www.szse.cn/marketServices/technicalservice/notice/t20260424_620199.html)
- 深交所官方材料未另列一个晚于规则生效日的“业务启用日”，也未对第 3.6 节作暂缓说明。基于现行规则和技术准备通知，可确认截至核验日该业务当前适用；把 2026-07-06 记作 `effective_from`，但若数据模型另设“独立上线公告日期”，该字段应为 `null`，不得虚构第二个日期。
- 北交所《交易规则》发布于 2026-04-24，除特别说明条款外自 2026-07-06 施行。规则文本虽写有股票盘后固定价格交易（拟定交易时间 15:05–15:30、申报时间 09:15–11:30 与 13:00–15:30），发布公告却明确第 3.7.1–3.7.10 条的具体施行时间另行通知。截至 2026-07-29 未核验到后续启用公告，故当前北交所盘后固定价格交易状态是“尚未实施”，其业务 `effective_from=null`；不能将规则文本中的拟定时段加入当前运行日历。[北证公告〔2026〕17 号及规则正文](https://www.bse.cn/jygl_list/200028217.html)

### 建议固定的交易时段 rule set 元数据

这些标识是本项目建议的稳定 ID，不是交易所官方编号；日期与 URL 才是所引官方事实。

| rule_set_id | 规则发布日期 | effective_from | effective_until | 当前竞价时段来源 | 盘后状态 |
|---|---|---|---|---|---|
| `sse_stock_sessions_2026_07_06` | 2026-04-24 | 2026-07-06 | `null`（未知） | [上交所规则第 2.4.1–2.4.3 条](https://www.sse.com.cn/lawandrules/sselawsrules2025/stocks/exchange/c/c_20260424_10816482.shtml) | 全部 A 股及 ETF 已实施，15:05–15:30 |
| `szse_stock_sessions_2026_07_06` | 2026-04-24 | 2026-07-06 | `null`（未知） | [深交所规则第 2.3.1–2.3.3 条](https://docs.static.szse.cn/www/lawrules/rule/trade/current/W020260424690713155663.pdf) | A 股及 ETF 当前适用，15:05–15:30 |
| `bse_stock_sessions_2026_07_06` | 2026-04-24 | 2026-07-06 | `null`（未知） | [北交所规则第 2.3.1–2.3.2 条](https://www.bse.cn/jygl_list/200028217.html) | 第 3.7.1–3.7.10 条暂未实施；启用日未知 |

### 仓库中的候选真实 QuoteProvider

- 唯一现成的真实行情候选是 `XueqiuChannel.get_stock_quote()`。它调用未文档化的 `GET https://stock.xueqiu.com/v5/stock/quote.json?symbol={symbol}&extend=detail`，并从 `data.quote` 映射字段。[实现](../../agent_reach/channels/xueqiu.py#L161-L197)
- 可直接支撑 `market_snapshot` 的现有映射为：`current`、`chg`、`percent`、`last_close`、`open`、`high`、`low`、`volume`、`amount`、`timestamp`。可支撑 `valuation_snapshot` 的映射为：`market_capital`、`pe_ttm`、`pb`、`eps`；另有 `turnover_rate` 和 `pe_forecast`。身份只返回 `symbol` 与 `name`，不返回交易所、板块或行业。[实现](../../agent_reach/channels/xueqiu.py#L177-L197)
- 当前实现把超时固定为 10 秒，使用全局 CookieJar；优先读取只读配置中的 `xueqiu_cookie`，没有配置时先访问首页获取公开会话 Cookie。实现没有重试、绝对 deadline、结构验证、延迟标志、停牌标志或 Provider 结果分类。[HTTP 与 Cookie 实现](../../agent_reach/channels/xueqiu.py#L19-L103)
- 现有行情测试全部替换 `_get_json`，只证明 URL 拼接和字段映射；没有真实网络契约测试，也没有覆盖北交所符号、时间戳单位、停牌、延迟或字段单位。[测试](../../tests/test_xueqiu_channel.py#L40-L56)、[行情映射测试](../../tests/test_xueqiu_channel.py#L109-L145)
- 2026-07-29 在当前无已验证登录会话的环境中对 `SH600519` 做了一次只读实网探测，端点返回 HTTP 400。该观测不能证明端点永久不可用，但说明 Phase 1 不能把离线 mock 测试等同于“真实 Provider 已验收”，并且必须把 Cookie 前置条件与失败路径纳入验收。

## 缺口与不确定性

- 没有交易所官方材料定义 CLI 应接受 `SH600519`、`SZ000001` 或 `BJ920xxx`；这些是产品输入契约。仓库只为雪球示例和测试确认了 `SH`、`SZ`。
- 代码区间不能确认某个具体代码当前存在、仍上市或确属普通 A 股。权威“存在性解析”的数据源及接口尚未确认；单个雪球 404/空结果不能承担该判定。
- 雪球端点没有仓库内或官方文档证明其授权范围、延迟、字段单位、估值口径、时间戳单位或北交所 `BJ` 符号格式；它只能按已冻结政策标为 `secondary_aggregator + approved_unofficial`。
- `pre_open`、`opening_intermission`、`midday_break`、`post_close_intermission` 等是本产品的归一化词汇，不是三所规则共同定义的官方枚举。已冻结契约分别表达开盘集合竞价、09:25–09:30 间隔、连续竞价、午间休市、收盘集合竞价和盘后阶段，不把这些阶段默认为“连续交易”。
- 沪深市场 15:00–15:05 的盘后申报等待阶段和 15:05–15:30 的盘后固定价格交易阶段，与北交所当前未启用对应业务的状态不同；已冻结契约要求按交易所和 rule set 版本化判断。
- 仅有日历不能判断 `suspended`；雪球现有映射也没有停牌字段。Phase 1 若没有证券级权威停牌输入，应返回 `unknown`，不能猜测。
- 没有高可信材料可据以确定雪球行情的 soft-stale/hard-stale 秒数。阈值只能作为待实测校准的初始产品策略，不能宣称为交易所事实。

## 对已冻结 Phase 1 验收契约的约束

- 语法层可接受六位数字及明确批准的供应商式前缀；语义层必须把“代码段可路由”和“权威确认标的存在”分开。至少覆盖 `600/601/603/605/688`、深市主板与创业板、当前北交所 `920`，并用存托凭证区间和不存在代码验证不得只靠前缀判真。
- 若 Phase 1 选择雪球作为首个真实 QuoteProvider，验收对象应是新的 Provider 适配契约，而不是把 `XueqiuChannel` 现状当成已满足契约。真实验收须证明至少一个沪市、一个深市和一个北交所当前代码的实际响应；北交所 `BJ` 格式在实测确认前应列为阻塞性未知。
- 与现有端点能力匹配的最小身份必填事实只能是规范代码、名称和交易所；“行业”无法由当前行情端点提供。`market_snapshot` 的九个数值字段加 `market_time` 都有映射候选，但单位、时间戳和空值必须先由 fixture/实网响应锁定。估值字段应保持可选，因为它们与成交快照不同组且口径未获文档确认。
- `TradingSessionClock` 的最小可验收行为应使用可注入时钟和交易日历，覆盖交易日、官方休市日、开盘集合竞价、上午连续竞价、午间休市、下午连续竞价、收盘集合竞价，以及沪深的 15:00–15:05 盘后申报等待和 15:05–15:30 盘后固定价格交易；北交所在对应时段应按当前 rule set 判为未启用。找不到适用 rule set 时必须输出 `unknown`。
- freshness 测试必须至少区分连续竞价、集合竞价、沪深盘后申报等待、沪深盘后固定价格撮合、正常收市后、周末/官方休市日和停牌未知；在没有供应商延迟承诺前，不应把“实时报价”或任何具体秒级阈值写成已确认事实。
- CLI 验收必须同时覆盖：成功时 stdout 恰为一个规范 JSON 文档且 stderr 为空；Provider 无数据/404 继续走能力失败语义而非退出码 2；全部行情失败输出 `quote.status=unavailable` 的 StockCard 并退出 3；输入语法错或经权威解析确认不存在才退出 2；验证失败输出 ErrorEnvelope 并退出 4。

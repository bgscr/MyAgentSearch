---
status: accepted
---

# 使用确定性 Provider 降级并冻结 Phase 1 基础设施

## 背景

Provider 的 404、超时、部分数据和冲突具有不同语义。如果边调用边覆盖卡片、累计彼此独立的 timeout，或让 LLM 决定重试和降级，结果将不可测试，也可能把单一数据源缺失误报成无效 A 股标的。

## 决定

每次只读 Provider 调用必须返回一个明确的 Provider Outcome。只有 `SymbolResolver` 可以认定输入语法错误或经权威解析确认标的不存在；Provider 的 `not_found`、404 或不支持只触发 fallback，不得直接产生退出码 2。

只对连接失败、连接重置、connect/read timeout、HTTP 408、429、500、502、503 和 504 最多重试一次。其余指定 4xx/5xx、认证权限错误、不支持、解析错误、Schema 错误和语义验证错误不重试。重试、clock、sleep 和退避策略必须可注入，LLM 不参与判断。

每个 capability 使用一个绝对 `capability_deadline`。connect、read、退避和重试共享剩余预算；剩余预算不足时不启动新尝试，整链 deadline 始终优先于单 Provider timeout。默认时限是可校准运行配置，不属于永久产品语义。

`data_quality.data.provider_attempts[]` 记录每次尝试的 capability、Provider、序号、起止时间、耗时、结果、HTTP 状态、重试与 fallback 原因、剩余预算和 Issue 引用。该记录不得包含 Cookie、token、API key、Authorization header、未清理请求 URL 或完整响应正文。

Quote 分为 `market_snapshot` 与 `valuation_snapshot` 两个 coherence group。组内不得跨 Provider 拼接；两组可以来自不同 Provider，但必须各自追踪来源，且默认使 `quote.status` 至少为 `partial`。Provider 部分结果先成为候选证据；整条链结束后统一选择，未选候选以 `selected`、`rejected`、`superseded` 或 `conflicting` 记录状态和理由。

行情 freshness 由可替换、可测试的 `TradingSessionClock` 判断，必须考虑交易日、开闭市、午间休市和停牌；无法确认日历或市场状态时返回 `unknown`。冲突容差按字段定义比较基础、单位、精度、绝对/相对容差和时间容差；冲突或无效字段默认不能进入信号，不得对冲突值取平均。

规范卡片增加 `overall_status`。JSON 模式的 stdout 最多输出一个文档：退出码 0 或 3 输出规范 StockCard，退出码 4 或 1 输出 CLI 自有的 Error Envelope；stderr 只承载不破坏管道的人类诊断与日志。退出码固定为 0 可用、2 输入或经权威解析确认不存在、3 请求区段不可用、4 规范对象验证失败、1 未分类内部错误。

## 边界

Phase 1 基础设施设计和第一条真实 Quote vertical slice 的验收边界均已冻结。交易所特定、版本化的交易阶段及行情口径由 ADR 0006 补充。下一步只把已确认上下文转化为 Phase 1 规格；不得继续扩展 Fundamentals、Discussion、Claim、Signal、Markdown、缓存或完整多 Provider 生产链。

## 被拒绝的方案

- 将单个 Provider 的 404 当成不存在的 A 股标的。
- 为每次 Provider 调用累计互不相关的 timeout。
- 采集过程中直接覆盖规范对象或机会主义拼接快照。
- 用全局冲突容差或墙上时钟判断所有行情 freshness。
- 让 LLM 决定重试、fallback、冲突选值或退出码。
- 在 Phase 1 继续扩展通用框架能力。

## 后果

Phase 1 需要明确的 ProviderAttempt、候选选择、两类 Quote 快照、版本化 TradingSessionClock、结构化输出和退出码测试。基础设施只能为首条真实 Quote vertical slice 服务；后续能力必须进入独立 Phase 规格。

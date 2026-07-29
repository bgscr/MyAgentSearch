# Agent Reach

Agent Reach 为 AI Agent 提供外部信息能力，并且只拥有经过明确批准的端到端用户产物。本词汇表统一能力层与受限一方工作流之间的产品语言。

## Language

**渠道（Channel）**:
Agent Reach 所支持的一类外部信息来源。渠道是能力来源，不是面向用户的研究结论。
_Avoid_: 研究工作流、投研卡片

**一方工作流（First-party Workflow）**:
由 Agent Reach 自身对最终用户产物负责的、经过明确批准的端到端任务。它是有边界的产品例外，不是任意分析任务的统称。
_Avoid_: 通用工作流、通用分析框架、wrapper

**A 股投研卡片（`stock-card`）**:
面向单一 A 股标的形成研究产物的一方工作流。
_Avoid_: 股票数据 SDK、通用投研框架

**规范卡片（Canonical Stock Card）**:
A 股投研卡片的唯一事实载体。其他展示形式只是规范卡片的投影，不具有独立的事实含义。
_Avoid_: Markdown 报告、展示结果

**卡片区段（Card Section）**:
规范卡片中具有独立可用性状态的一类研究信息。每个区段始终存在，并分别携带数据与问题。
_Avoid_: 可选模块

**完整（Complete）**:
卡片区段约定的数据已经全部可用。

**部分可用（Partial）**:
卡片区段包含可用数据，但未达到完整状态。

**不可用（Unavailable）**:
已经尝试取得卡片区段的数据，但没有可用结果。

**已跳过（Skipped）**:
本次生成过程有意不采集或不生成该卡片区段。

## Source Language

**来源权威性（`provenance_tier`）**:
描述信息内容及其上游出处的权威程度。它不表示当前访问方式是否获得许可。
_Avoid_: 同时表达权威性和访问合规性的 primary/secondary 等级

**权威披露（`authoritative_disclosure`）**:
上市公司通过交易所或其他法定信息披露渠道发布的原始公告与报告。

**授权行情（`licensed_market_data`）**:
来自可核验供应商、产品及授权范围的正式行情分发数据。仅仅源自交易所或展示在交易所网页上并不足以取得该资格。

**二级聚合（`secondary_aggregator`）**:
由第三方汇集、整理或再表达的数据，且不满足权威披露或授权行情的资格。

**媒体（`media`）**:
由新闻或财经媒体发布的编辑性内容。

**社区（`community`）**:
由社区用户发布的讨论内容。

**访问类别（`access_class`）**:
描述取得信息所使用路径的许可与合规属性。它不表示信息内容本身的权威程度。
_Avoid_: 用 provenance_tier 推断访问许可

**官方公开访问（`official_public`）**:
来源方公开提供并正式记录的访问路径；公开访问本身不自动授予缓存或再分发权利。

**授权访问（`licensed`）**:
在可核验的供应商、产品及授权范围内取得数据的访问路径。

**获准的非官方访问（`approved_unofficial`）**:
经过明确批准的非官方只读访问路径。该资格不得被描述成官方或已授权访问。

**用户提供（`user_supplied`）**:
由用户直接提供或明确授权使用的数据。

**授权状态（`authorization_status`）**:
描述来源授权关系的核验结果，取值为 `verified`、`unverified` 或 `not_applicable`。它不是布尔值，未知状态不得伪装成否定结论。
_Avoid_: authorization_verified

**来源家族（`source_family`）**:
共享同一平台或信息生态的一组来源角色。

**发布者（`publisher`）**:
直接发布当前文档、数据或讨论内容的主体。

**上游提供者（`upstream_provider`）**:
当前来源所依赖或转载的数据提供者。

**独立性组（`independence_group`）**:
共享同一事实起源的一组来源。只有属于不同独立性组的证据才构成独立交叉验证。

**事实主张（Claim）**:
从讨论内容中识别出的、可以由外部证据检验的陈述。事实主张在获得独立权威证据前不视为已证实事实。
_Avoid_: 把帖子原文直接当作事实

**已验证（`verified`）**:
获得适合该事实类型的独立权威证据支持的事实主张。

**已反驳（`contradicted`）**:
与适合该事实类型的独立权威证据冲突的事实主张。

**未验证（`unverified`）**:
尚无足够独立证据支持或反驳的事实主张。

**观点（`opinion`）**:
表达判断、预期或立场，而不是可直接验证的事实。

**传闻（`rumor`）**:
以未经证实的转述或消息形式传播的事实主张。

**证据（Evidence）**:
支撑卡片事实或 claim 的可追溯外部材料。证据具有明确类型，例如行情快照、披露文件、讨论帖子、媒体文章或用户提供文件。
_Avoid_: 无类型的通用来源对象

**字段观察（Field Observation）**:
规范卡片中一个事实字段的值及其证据、派生过程、时点、新鲜度和问题状态的整体记录。
_Avoid_: 裸值

**已观察（`observed`）**:
由至少一条有效外部证据直接支持的字段观察。

**已派生（`derived`）**:
由至少一条可追溯派生过程生成的字段观察。

**观察不可用（`unavailable`）**:
尝试取得字段值但未获得可用结果的字段观察。

**观察已跳过（`skipped`）**:
本次生成过程有意不取得该字段值的字段观察。

**观察无效（`invalid`）**:
取得了候选值，但该值未通过契约或语义验证的字段观察。

**派生过程（Derivation）**:
通过明确输入、公式或规则和版本生成新字段或研究信号的可审计过程。

**问题（Issue）**:
解释缺失、无效、冲突、过期或验证失败的结构化记录。

**佐证状态（`corroboration_status`）**:
描述字段观察是否获得独立支持，取值为 `independently_verified`、`single_source`、`conflicted` 或 `unverifiable`。

**新鲜度（Freshness）**:
字段观察的数据时点相对于适用交易阶段、行情口径和明确时效阈值的状态。价格、成交量和成交额可以具有不同的新鲜度；未知时点或口径必须表示为未知，不得推测。

## Acquisition Language

**Provider 调用结果（Provider Outcome）**:
一次只读 Provider 调用的互斥结果分类，取值为 `complete`、`partial`、`unsupported`、`not_found`、`authentication_failed`、`permission_denied`、`rate_limited`、`transient_failure`、`permanent_failure`、`invalid_payload` 或 `deadline_exceeded`。

**Provider 尝试（Provider Attempt）**:
在 capability 的时间预算内对一个 Provider 进行的一次可审计只读调用。它记录结果与降级原因，但不保存凭据、未清理 URL 或完整响应正文。

**候选观察（Candidate Observation）**:
Provider 已取得但尚未经过整条候选链统一选择的字段观察。候选观察保留为证据，不会在采集过程中直接覆盖规范卡片。

**选择状态（`selection_status`）**:
候选观察在统一选择后的处置，取值为 `selected`、`rejected`、`superseded` 或 `conflicting`。

**市场快照（Market Snapshot）**:
在同一 Provider 响应和市场时点下形成的价格、涨跌、成交量额等相互一致的行情观察集合。不同交易阶段或统计口径的数据不得被伪装成同一快照。
_Avoid_: 估值快照

**估值快照（Valuation Snapshot）**:
在一致时点和计算口径下形成的市值、PE、PB、EPS 等估值观察集合。
_Avoid_: 市场快照

**交易规则集（Trading Rule Set）**:
某一交易所在明确生效期间内适用的一组可追溯交易阶段规则。规则集具有稳定标识、生效区间和官方来源；找不到适用版本时不得回退到未经确认的默认规则。
_Avoid_: 永久硬编码交易时间、所有交易所共用的默认时段

**交易阶段（`session_phase`）**:
根据交易所、交易日历和适用交易规则集判定的市场阶段，取值为 `pre_open`、`opening_auction`、`opening_intermission`、`continuous_trading`、`midday_break`、`closing_auction`、`post_close_intermission`、`post_close_fixed_price`、`closed` 或 `unknown`。

**交易时段时钟（Trading Session Clock）**:
结合交易所、时间戳、交易日历和版本化交易规则集判断交易阶段的领域服务。交易日、交易阶段和证券停牌状态是独立维度，不得仅凭 `Asia/Shanghai` 时间或价格不变推断。

**价格口径（`price_scope`）**:
说明行情价格对应的交易阶段口径，取值为 `auction_and_continuous`、`official_close`、`post_close_fixed_price` 或 `unknown`。

**成交量口径（`volume_scope`）**:
说明成交量覆盖的交易阶段范围，取值为 `auction_and_continuous`、`post_close_fixed_price`、`consolidated_day` 或 `unknown`。

**成交额口径（`amount_scope`）**:
说明成交额覆盖的交易阶段范围，取值为 `auction_and_continuous`、`post_close_fixed_price`、`consolidated_day` 或 `unknown`。

**北交所旧代码（`legacy_bse_symbol`）**:
北交所全面使用 `920***` 之前的股票代码。它是可机器识别的无效 Phase 1 输入，但不会被查询或自动映射为现行代码。

**卡片整体状态（`overall_status`）**:
规范卡片对整体可用性的总结，取值为 `complete`、`degraded`、`unavailable` 或 `invalid`。

**错误信封（Error Envelope）**:
规范卡片无法安全生成时返回的结构化 CLI 错误产物。它不是成功卡片，也不宣称实现 HTTP Problem Details。

## Delivery Language

**契约切片（Contract Slice / Walking Skeleton）**:
使用测试替身贯通输入、领域契约与输出边界的内部里程碑，不证明真实外部数据链路可用。
_Avoid_: Vertical Slice、MVP

**纵向切片（Vertical Slice）**:
至少接入一个真实行情来源，并能通过用户入口为真实 A 股标的生成可验证结果的端到端能力。
_Avoid_: Contract Slice、Walking Skeleton

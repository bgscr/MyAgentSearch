---
status: accepted
---

# 分离来源权威性、访问类别与来源独立性

## 背景

单一的 primary/secondary 等级会混淆三个不同问题：内容是否权威、访问路径是否合规、多个证据是否真正独立。交易所产生的数据可能通过未经授权的接口取得，准确的非官方接口也不能因此被描述为官方，而转载同一上游数据的多个网站不能形成交叉验证。

## 决定

每个来源独立记录 `provenance_tier` 与 `access_class`。前者只能是 `authoritative_disclosure`、`licensed_market_data`、`secondary_aggregator`、`media` 或 `community`；后者只能是 `official_public`、`licensed`、`approved_unofficial` 或 `user_supplied`。同时记录 `source_family`、`publisher`、`upstream_provider` 和 `independence_group`，只有不同 `independence_group` 的证据才能计入独立交叉验证。

行情只有来自交易所正式数据接口，或来自能够核验具体供应商、产品和授权范围的正式行情分发源，才能取得最高资格。抓取交易所网页或调用未文档化接口不会自动获得 `official_public` 或 `licensed_market_data` 资格。现阶段雪球行情固定归类为 `provenance_tier=secondary_aggregator`、`access_class=approved_unofficial`；雪球可以分别承担行情与讨论角色，但两者属于同一平台来源，不能互相提升等级或构成交叉验证。

基本面中的 `authoritative_disclosure` 只指通过交易所或法定信息披露渠道发布的原始公告与报告。第三方整理指标和程序计算指标属于加工结果，必须保留原始披露定位、输入和计算过程，不能继承原始文档的权威性标签。社区事实陈述统一建模为 claim，状态只能是 `verified`、`contradicted`、`unverified`、`opinion` 或 `rumor`；只有关联适合该事实类型且来源独立的权威证据后才能标记为 `verified`。

## 被拒绝的方案

- 用单一 primary/secondary 字段同时表示内容权威性和访问许可。
- 因数据最初由交易所产生，就把当前接口称为官方或已授权。
- 让第三方加工指标直接继承原始财报的权威披露资格。
- 把同一平台的行情与讨论、或转载同一上游的多个网站，计作独立证据。

## 后果

Provider 必须显式披露实际提供者、接口类型、官方性、授权核验、抓取时间、数据时间、延迟、freshness 和当前不可独立验证的字段。规范卡片的逐字段契约必须把来源记录与每个行情字段、基本面字段、讨论 claim 和派生信号关联起来；具体关联结构由后续契约决定。

---
status: accepted
---

# 以规范 JSON 表示 A 股投研卡片

## 背景

`stock-card` 需要同时服务机器消费和人类阅读。如果 JSON 与 Markdown 各自形成事实，或在失败时省略区段，两种输出会发生不可审计的语义漂移，消费者也无法稳定区分失败、无数据和未执行。

## 决定

JSON 是 A 股投研卡片的规范领域模型，Markdown 只是同一对象的确定性投影，不得增加、删除或重新推断事实。完整卡片始终包含 `identity`、`quote`、`fundamentals`、`discussions`、`signal` 和 `data_quality`；每个区段始终包含 `status`、`data` 和 `issues`，其中 `status` 只能是 `complete`、`partial`、`unavailable` 或 `skipped`。顶层始终包含 `schema_version`、`generated_at`、`input_symbol` 和 `normalized_symbol`。

规范模型必须由 Draft 2020-12 JSON Schema 定义，明确必填字段、枚举和可空字段；默认禁止未声明字段，只有存在明确的向前兼容理由时才能例外。Markdown Renderer 只接收已经通过该 Schema 验证的规范对象。

## 被拒绝的方案

- 让 JSON 与 Markdown 分别组织或推断事实。
- 用省略区段表达失败、未实现或无数据。
- 依赖未版本化、允许任意字段的宽松字典。
- 将只使用测试替身的契约贯通称为完整 vertical slice。

## 后果

Schema 变更需要显式版本治理，严格字段约束会增加演进成本，但能够及早暴露 Provider、Service 和 Renderer 之间的契约漂移。第一阶段是使用测试替身的 contract slice；真正的第一条 vertical slice 必须接入至少一个真实 QuoteProvider，并由 CLI 为真实 A 股代码输出可验证结果。

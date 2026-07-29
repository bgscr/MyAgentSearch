---
status: accepted
---

# 使用带类型证据和逐字段语义验证

## 背景

规范卡片需要追溯每个事实字段、claim 和信号，而不是只给整个 section 标记来源。把所有证据塞进一个充满可选字段的对象会隐藏类型错误；只依靠 JSON Schema 又无法验证跨对象引用、独立性、时间关系和派生循环。

## 决定

`data_quality.data` 统一登记 `sources[]`、`evidence[]`、`derivations[]` 和 `issues[]`。事实字段使用 `FieldObservation`，固定包含 `value`、`unit`、`as_of`、`evidence_refs`、`derivation_refs`、`corroboration_status`、`freshness`、`issue_refs` 和 `observation_status`；引用数组即使为空也不得省略，`null` 值不自动等同于不可用。

`SourceRecord` 必须记录来源身份、权威性、访问类别、独立性和授权状态。`authorization_status` 使用 `verified`、`unverified`、`not_applicable`，不使用会混淆“否定”和“未知”的布尔字段。任何 endpoint 标识只能保存移除凭据、查询参数、fragment 和用户身份信息后的规范位置；不得复制实际请求日志或本地凭据路径。

证据采用以 `evidence_type` 判别的联合模型：`quote_snapshot`、`disclosure_document`、`discussion_post`、`media_article` 和 `user_supplied_document`。各类型只包含共享身份字段和自身专有字段；披露证据保留公告、报告期、原始定位、原值、归一化值与提取方式，行情证据保留行情时点、延迟状态和载荷哈希，讨论证据保留作者、发布时间、摘要与互动数据。

派生过程使用 `input_refs`，每个引用包含 RFC 6901 `path`、`expected_type` 和 `role`。语义验证必须保证指针可解析、不能指向根对象、不能产生自引用或循环、只能引用规则允许的事实或 claim，且 Schema 升级造成的失效必须报错。claim 额外记录分类版本和时间；`verified`、`contradicted` 及独立性规则按 ADR-0003 执行，未经核实的 claim 不得直接提高信号分数。

JSON Schema 负责局部结构、类型、必填字段、枚举、可空性、联合类型判别和未声明字段限制。语义验证器负责全局 ID、引用、循环、claim 资格、独立性、时间逻辑、观察状态及 section 一致性。语义验证失败时不得生成 signal，也不得渲染为成功卡片；必须返回结构化 validation issues。

## 被拒绝的方案

- 直接输出无法逐字段追溯的裸值。
- 使用包含所有证据可选字段的单一巨大对象。
- 使用布尔授权字段表达已验证、未验证和不适用三种状态。
- 保存未经清理的实际请求 URL 或请求日志。
- 只用 JSON Schema 处理跨引用和派生循环。
- 要求第一条 contract slice 同时实现全部证据与派生类型。

## 后果

完整 MVP 获得可审计的字段级证据链，但实现需要 JSON Schema 之外的确定性语义验证器。第一条 contract slice 只实现 `SourceRecord`、行情快照证据、`FieldObservation`、`IssueRecord`、`identity`、`quote`、`data_quality` 和 JSON Pointer 基础验证；披露、讨论、claim、复杂派生、signal 和 Markdown 留在后续切片。

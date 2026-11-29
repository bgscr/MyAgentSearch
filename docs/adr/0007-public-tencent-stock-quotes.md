---
status: accepted
date: 2026-11-28
---

# 公开行情默认使用腾讯财经，雪球保留独立验收入口

本 fork 需要让用户装好后就能查询 A 股。原规格把雪球设为唯一生产来源，并把登录会话、单位和盘后口径列为发布门槛。2026-11-28 的匿名请求仍收到雪球 HTTP 400。上游已经把雪球渠道中的股票报价改为请求腾讯财经的公开端点，并为现行北交所代码增加了专门路由。[原规格](https://github.com/bgscr/MyAgentSearch/issues/1) · [上游报价实现](https://github.com/Panniantong/Agent-Reach/blob/8d9ecc1f5521fe7d223cde782aaa4005695e2671/agent_reach/channels/xueqiu.py) · [北交所路由修复](https://github.com/Panniantong/Agent-Reach/commit/566ab32)

本版本接受腾讯财经作为独立的非官方行情来源。`stock-card` 默认使用它，`--provider xueqiu` 明确选择原接口。每次命令使用指定来源，输出记录实际发布方、数据源、采集时间、行情时间、请求结果和证据摘要。腾讯实测成功只能计入腾讯路径的验收。[雪球正常交易时段验收](https://github.com/bgscr/MyAgentSearch/issues/7) · [雪球盘后验收](https://github.com/bgscr/MyAgentSearch/issues/8)

映射限于上游使用的人民币报价、涨跌、百分比和行情时间。腾讯的时间字段表示该来源给出的快照时刻，精确逐笔成交时间、延迟秒数、盘后成交量和成交额口径仍未知。获取到可用价格但缺少这些数据时，命令返回部分行情，并逐项标记缺口。缓存原始返回、批量分发和提供交易建议均在本版本范围之外。

上游主线比共同基点多 204 个提交，重写了 CLI、浏览器会话和渠道接口。本次移植报价映射、北交所路由及旧编码终端的 JSON 输出处理；保留本 fork 已有 CLI、凭证配置和股票卡片契约。后续运行时迁移需逐项验证这些兼容面。[本次比对的上游版本](https://github.com/Panniantong/Agent-Reach/tree/8d9ecc1f5521fe7d223cde782aaa4005695e2671)

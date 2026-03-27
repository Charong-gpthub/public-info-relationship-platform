# 启动前门槛状态 v0

## 1. 文档目标

本文件用于把启动前必要条件从“清单”推进到“状态面板”。  
它回答三个问题：

- 哪些门槛已经有支撑文档
- 哪些门槛还没冻结
- 当前离启动还差哪几步

时间基线：

- `last_reviewed`: `2026-03-21`

## 2. 当前状态总览

| 组别 | 名称 | 当前状态 | 说明 |
| --- | --- | --- | --- |
| A | 技术选型冻结 | `frozen` | 已完成最终确认 |
| B | 首批种子策略冻结 | `frozen` | 已完成最终确认 |
| C | 来源白名单与优先级冻结 | `frozen` | 已完成最终确认 |
| D | 首批标准项字典冻结 | `frozen` | 已完成最终确认 |
| E | 首批真值样本准备 | `completed_mvp_ready` | 已满足 MVP 联调与启动前门槛 |
| F | 规则治理前置条件 | `frozen` | 已完成最终确认 |
| G | 页面与数据映射前置条件 | `completed_start_ready` | 已满足最小实现骨架启动前门槛 |
| H | 运行边界与留痕要求 | `frozen` | 已完成最终确认 |

## 3. 支撑文档映射

### A 技术选型冻结

- `docs/technology-selection-freeze.md`

### B 首批种子策略冻结

- `docs/seed-strategy-freeze.md`
- `docs/zhejiang-sample-slots-v0.md`

### C 来源白名单与优先级冻结

- `docs/source-whitelist-freeze.md`

### D 首批标准项字典冻结

- `docs/standard-dictionary-freeze.md`
- `docs/enum-dictionary-v0.md`

### E 首批真值样本准备

- `docs/truth-sample-preparation-plan.md`
- `docs/zhejiang-truth-sample-roster-v0.md`
- `data/truth-samples/zhejiang-v0/sample-index.md`
- `data/truth-samples/zhejiang-v0/ZJ-M-01/*` 到 `ZJ-M-08/*`

### F 规则治理前置条件

- `docs/rule-governance-v0.md`
- `docs/rule-conflict-and-boundary-test-cases-v0.md`
- `docs/time-model-and-temporal-rules.md`

### G 页面与数据映射前置条件

- `docs/page-field-matrix.md`
- `docs/page-data-mapping-v0.md`
- `docs/data-model-draft.md`

### H 运行边界与留痕要求

- `docs/runtime-boundaries-v0.md`
- `docs/snapshot-and-log-spec-v0.md`

## 4. 当前关键缺口

当前距离“可以启动实现”还差 4 类关键缺口：

1. 若干主样本仍缺更直接的简历页或任命公告来源
2. 仍需把测试样例和日志样例扩充到更完整覆盖面
3. 部分备选样本仍缺补充来源
4. 代码仓骨架和数据库落表尚未开始

## 5. 启动前最小完成线

如果要进入“可以启动最小实现骨架”，建议至少满足：

- A 到 D 明确冻结
- E 的 8 个主样本都完成本地快照
- F 的核心治理规则确认
- H 的快照和日志规范确认

## 6. 当前结论

项目已经从“纯方案阶段”进入“可启动前整备阶段”。  
当前最缺的不是启动门槛，而是启动后的实现准备工作：

- 补更直接的正式来源
- 继续完善真值样本包
- 把测试样例和日志样例继续扩充

# 快照与日志规范 v0

## 1. 文档目标

本文件用于进一步细化运行边界中的两块基础设施：

- 快照目录与命名规范
- 任务日志与重算日志字段规范

目标是让后续即使在本地轻量实现，也能保持可追溯、可定位、可回放。

## 2. 快照目录规范

### 2.1 首期目录建议

```text
data/
└── snapshots/
    └── zhejiang/
        ├── web/
        ├── pdf/
        ├── attachment/
        └── index/
```

### 2.2 命名建议

首期快照文件名建议采用：

```text
{capture_date}_{source_kind}_{seed_code}_{hash8}.{ext}
```

示例：

```text
20260320_web_ZJ-M-02_a1b2c3d4.html
20260320_pdf_ZJ-M-03_f5e6d7c8.pdf
```

### 2.3 命名字段说明

- `capture_date`
  - 系统抓取日期
- `source_kind`
  - `web`
  - `pdf`
  - `attachment`
- `seed_code`
  - 如 `ZJ-M-02`
- `hash8`
  - 内容哈希前 8 位

## 3. 快照索引要求

每个快照至少应能回指：

- `seed_target`
- 原始 URL
- `published_at`
- `captured_at`
- `content_hash`
- `version_no`
- 本地路径

首期可通过数据库表或本地索引文件维护，不强制双写复杂索引。

## 4. 日志类型规范

首期建议保留 5 类日志：

- 抓取日志
- 抽取日志
- 规则生成日志
- 重算日志
- 批量修改日志

## 5. 通用日志字段

所有日志至少包含：

- `log_id`
- `log_type`
- `object_type`
- `object_id`
- `status`
- `started_at`
- `ended_at`
- `message`
- `error_message`
- `trigger_source`

## 6. 抓取日志字段建议

- `url`
- `http_status`
- `capture_status`
- `retry_count`
- `snapshot_path`
- `content_hash`

## 7. 抽取日志字段建议

- `source_snapshot_id`
- `claim_count`
- `fact_count`
- `term_count`
- `parser_name`
- `extract_status`

## 8. 重算日志字段建议

- `recompute_scope`
- `trigger_change_set_id`
- `affected_term_count`
- `affected_fact_count`
- `affected_relation_count`
- `affected_timeline_count`
- `recompute_status`

## 9. 批量修改日志字段建议

- `change_set_id`
- `change_type`
- `affected_object_count`
- `needs_recompute`
- `reason`

## 10. 首期保留策略

- 错误日志必须保留
- 重算日志必须保留
- 抓取失败日志必须保留
- 成功日志可保留摘要，不必保存过多冗长明细

## 11. 首期不做的部分

- 复杂可视化监控
- 长期归档与冷热分层
- 多级告警
- 分布式日志汇聚

## 12. 当前结论

快照与日志规范已经足以支撑首期本地轻量实现。  
下一步可继续补：

- `data/snapshots/` 的实际目录骨架
- 日志样例 JSON
- 重算任务对象清单

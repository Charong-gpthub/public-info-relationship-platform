# 浙江主样本快照批次 v0

## 1. 批次目标

本批次用于为浙江省首批 `8` 个主样本抓取首轮本地快照。

## 2. 当前状态

- 目录骨架已建立
- 文件命名规范已确定
- 首轮主样本快照已完成

## 3. 首轮抓取对象

- `ZJ-M-01`
- `ZJ-M-02`
- `ZJ-M-03`
- `ZJ-M-04`
- `ZJ-M-05`
- `ZJ-M-06`
- `ZJ-M-07`
- `ZJ-M-08`

## 4. 文件命名规则

- `{capture_date}_{source_kind}_{seed_code}_{hash8}.{ext}`

## 5. 结果记录

### 2026-03-20 首轮抓取结果

| 样本 | 来源 URL | 本地文件 | 结果 | 备注 |
| --- | --- | --- | --- | --- |
| ZJ-M-01 | https://ct.zj.gov.cn/art/2025/7/28/art_1688014_59027323.html | `20260320_web_ZJ-M-01_s1.html` | 成功 | 同时保留一份 probe 文件，可后续清理 |
| ZJ-M-02 | https://jtyst.zj.gov.cn/art/2025/4/25/art_1229304975_59041300.html | `20260320_web_ZJ-M-02_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-03 | https://fzggw.zj.gov.cn/art/2025/3/5/art_1599545_58940478.html | `20260320_web_ZJ-M-03_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-04 | https://jxt.zj.gov.cn/art/2025/3/10/art_1229567690_58934456.html | `20260320_web_ZJ-M-04_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-05 | https://www.hangzhou.gov.cn/art/2025/6/3/art_1229868773_59113596.html | `20260320_web_ZJ-M-05_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-06 | https://www.hangzhou.gov.cn/art/2025/6/9/art_812259_59113764.html | `20260320_web_ZJ-M-06_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-07 | https://dsjj.ningbo.gov.cn/art/2025/3/11/art_1229053029_58946684.html | `20260320_web_ZJ-M-07_s1.html` | 成功 | 需浏览器态请求头 |
| ZJ-M-08 | https://dsjj.ningbo.gov.cn/art/2025/5/26/art_1229053029_58947202.html | `20260320_web_ZJ-M-08_s1.html` | 成功 | 需浏览器态请求头 |

### 2026-03-20 第二轮抓取结果

| 样本 | 来源 URL | 本地文件 | 结果 | 备注 |
| --- | --- | --- | --- | --- |
| ZJ-M-01 | https://www.zjsjw.gov.cn/toutiao/202603/t20260306_23976864.shtml | `20260320_web_ZJ-M-01_s2.html` | 成功 | 省级联合出席来源 |
| ZJ-M-02 | https://www.zjsjw.gov.cn/toutiao/202603/t20260306_23976864.shtml | `20260320_web_ZJ-M-02_s2_shared.html` | 成功 | 与 ZJ-M-01 共享同一官方来源内容 |
| ZJ-M-03 | https://www.zjda.gov.cn/art/2025/2/25/art_1229005493_58924069.html | `20260320_web_ZJ-M-03_s2.html` | 成功 | 当前角色补强页 |
| ZJ-M-04 | https://jst.zj.gov.cn/art/2025/4/14/art_1569971_58937856.html | `20260320_web_ZJ-M-04_s2.html` | 成功 | 办公线补强页 |
| ZJ-M-05 | https://www.hangzhou.gov.cn/art/2025/7/31/art_1229868773_59115712.html | `20260320_web_ZJ-M-05_s2.html` | 成功 | 杭州主轴补强页 |
| ZJ-M-06 | https://www.hangzhou.gov.cn/art/2025/6/30/art_1229702060_59114561.html | `20260320_web_ZJ-M-06_s2.html` | 成功 | 政府主轴补强页 |
| ZJ-M-06 | https://www.hangzhou.gov.cn/art/2025/5/25/art_1229878891_59113198.html | `20260320_web_ZJ-M-06_s3.html` | 成功 | 同班子上下文页 |
| ZJ-M-07 | https://kjj.ningbo.gov.cn/art/2025/6/13/art_1229589471_58963164.html | `20260320_web_ZJ-M-07_s2.html` | 成功 | 宁波主轴补强页 |
| ZJ-M-08 | https://dsjj.ningbo.gov.cn/art/2025/8/19/art_1229578994_58947735.html | `20260320_web_ZJ-M-08_s2.html` | 成功 | 政府主轴补强页 |
| ZJ-M-08 | https://kjj.ningbo.gov.cn/art/2025/6/13/art_1229589471_58963163.html | `20260320_web_ZJ-M-08_s3.html` | 成功 | 同班子上下文页 |

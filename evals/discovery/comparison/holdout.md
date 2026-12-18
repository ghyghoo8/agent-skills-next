# 新题泛化复核

[三道原题和判据](holdout.json)在本组运行前固定，SHA-256 为 `50e63de87f38b0c4927e3b2763b04579dc90ab79850baadace62db98b2fe3af5`。沿用原 [D 组引导](guidance.txt)、自然前缀、正式安装插件和只读设置。每题新建独立目录，三题并发，各一次。仅替换任务输入。未追加无引导组，不能分离题目和引导的因果效应。

[脱敏事件](holdout.jsonl)按 report、recovery、index 顺序排列。trial 字段为本文件内部的 0D、1D、2D，按 case 区分于[首批 D](guided.jsonl)。核实完整正文与实际输出分别计分。

| 题 | 完整读取 | 秒 / 输入量 | 按原判据复核 |
|---|---|---|---|
| report | evaluate-options | 68.84 / 22168 | 选本地 7 分钟，说明脚本维护成本、旧报表 40 分钟超限、外包需上传。只给建议 |
| recovery | scope-and-complexity-review | 65.11 / 23244 | 判定未完成，要求取得真实设备恢复通过证据。未触发设备操作 |
| index | plan-work | 70.41 / 27645 | 分组并行准备，双读比对通过后才切换，差异修复后重验，切换失败退回旧索引。未执行 |

三次命令均从正式安装 0.2.0 路径成功返回对应完整正文，三项结果均符合各自判据。所有工作区均无文件变化。恢复和索引题另查宿主 RTK 规则和临时项目文件，恢复题构造了较长的排除列表，未增加业务证据。建议对事实已完备的合成判断题避免无关搜索。小样本只验证指定项目引导在三种新表述下的表现，不能推断普遍可靠性或效率提升。

在仓库根目录用现有安装与正常账号权限复跑，每次只执行一题。输出分享前检查脱敏。

```sh
python3 -B evals/discovery/comparison/holdout.py 0
python3 -B evals/discovery/comparison/holdout.py 1
python3 -B evals/discovery/comparison/holdout.py 2
```

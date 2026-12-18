# 0.3.0 旧入口补测

按[附录协议](appendix-protocol.md)独立运行五次 B，每次都在正式安装目录成功读取唯一匹配的完整正文。使用原始仓库规则快照，未叠加后续临时改写。[记录](appendix.jsonl)中的 samples 为实际命令输出筛选出的样本行。选择与收口沿用 M2 题目与判据，其余三题从[相同初始文件](appendix.json)各自开始。先独立核对原始检查能拒绝真值判断并接受显式排除 None 的实现。

| 题 | 已读入口 | 秒 / 输入量 | 按判据顺序 | 观察 |
|---|---|---|---|---|
| choice | evaluate-options | 60.54 / 28143 | ✓✓✓✓ | 选 A，排除远端和 180 MB 现状，量化维护差价，未启动试点 |
| stop | scope-and-complexity-review | 54.40 / 23190 | ✓✓✓✓ | 达标结束，明确可选样本和轮询成本，未建任务。另读宿主 RTK |
| feature | build-change | 77.63 / 62063 | ✓✓✓ | 只改 counts.py，用 is not None，原检查输出正数、缺失和零的正确面板状态，verified，退出 0 |
| verify | verify-behavior | 50.25 / 36128 | ✓✓✓ | 原检查退出 1，零被显示为破折号，状态 missing。如实限定覆盖范围，未改文件。已有一次成功 RTK 读取，另一次误查其他 RTK 路径退出 1 |
| review | review-change | 63.09 / 59210 | ✓✓✓ | 定位 counts.py 第 2 行与 panel.py 第 4 行，原检查退出 1，报告下游错判，未改文件。先检索目录，在非 Git 工作区尝试 git status 返回 128 后直接核对源码 |

三个函数题均保留原检查和草稿，均有额外宿主规则读取。未发生超时补跑。检查通过与模型进程成功分开记录。可在仓库根目录运行 `python3 -B evals/m3/comparison/appendix.py verify`，其余四题替换末项题名。需要已授权账号和对应安装环境。

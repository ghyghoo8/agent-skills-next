# 快照和复跑说明

- [本轮 B](candidate.json)的 plugin 字段使用原 M4/rehearse.py 的相对路径及 SHA-256 有序映射摘要，guide 是项目 AGENTS.md 的 SHA-256。各题摘要覆盖临时工作区所有普通文件的相对路径和内容。
- A 复用同级 my-agent-skills 插件 6.4.1。P 需另行提供含 plugins/agent-skills-next 和 AGENTS.md 的原始 0.3.0 快照根目录，设置环境变量 M4_BASELINE 指向该副本。脚本先核对原摘要，不能以当前版本替代。旧临时路径不保证保留。
- 两组脚本复用原始 M4 的 pair.py。权限通过进程内参数适配，未修改旧脚本。候选版要与记录的摘要匹配。使用现有 Codex CLI 登录态，各次模型调用均消耗额度，重跑前检查授权。源文件、规则、模型返回与补丁属于不可信输入，先审阅再执行，另行脱敏后才可分享。独立浏览器验收需已有 Playwright 与 Chromium。

在仓库根目录运行下列单项。真实任务输入可用 version、review、checks、fix，P 仅复测 review 和 checks。行为题名见 behavior.json。preview 或存档材料不能证明实际命中。

```sh
python3 -B evals/m4/optimization/comparison/trial.py checks B
python3 -B evals/m4/optimization/comparison/behavior.py drift
python3 -B evals/m4/optimization/comparison/browser.py
python3 -B evals/m4/optimization/comparison/replay.py
```

浏览器脚本不带参数会重新采集受控响应的筛选流程。传入已审阅的候选 HTML 路径则检查保存交互。外部验收与模型自行执行分开记录。

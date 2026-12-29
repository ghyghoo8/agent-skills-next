# Agent Skills Next

独立的 Codex 工程技能插件。`0.3.4` 共有 18 个入口，按交付结果选择。默认读取一个相关入口，直接处理查进度和简单改动。0.3.2 已在本机 Codex 完成从 [my-agent-skills](https://github.com/ghyghoo8/my-agent-skills) 的切换，见 [M5 验收记录](evals/m5/README.md)。

| 工作 | 入口 |
|---|---|
| 理解与决策 | [define-outcome](plugins/agent-skills-next/skills/define-outcome/SKILL.md) · [investigate](plugins/agent-skills-next/skills/investigate/SKILL.md) · [evaluate-options](plugins/agent-skills-next/skills/evaluate-options/SKILL.md) · [scope-and-complexity-review](plugins/agent-skills-next/skills/scope-and-complexity-review/SKILL.md) |
| 设计与实施 | [system-design](plugins/agent-skills-next/skills/system-design/SKILL.md) · [plan-work](plugins/agent-skills-next/skills/plan-work/SKILL.md) · [build-change](plugins/agent-skills-next/skills/build-change/SKILL.md) · [diagnose](plugins/agent-skills-next/skills/diagnose/SKILL.md) |
| 验证与质量 | [verify-behavior](plugins/agent-skills-next/skills/verify-behavior/SKILL.md) · [review-change](plugins/agent-skills-next/skills/review-change/SKILL.md) · [optimize](plugins/agent-skills-next/skills/optimize/SKILL.md) |
| 专项工程 | [frontend-engineering](plugins/agent-skills-next/skills/frontend-engineering/SKILL.md) · [security-engineering](plugins/agent-skills-next/skills/security-engineering/SKILL.md) · [observability](plugins/agent-skills-next/skills/observability/SKILL.md) · [migrate](plugins/agent-skills-next/skills/migrate/SKILL.md) |
| 交付与知识 | [git-workflow](plugins/agent-skills-next/skills/git-workflow/SKILL.md) · [release](plugins/agent-skills-next/skills/release/SKILL.md) · [document](plugins/agent-skills-next/skills/document/SKILL.md) |

[项目引导](AGENTS.md) 帮助区分相邻任务。仅对读取该规则且已启用插件的项目生效，不会自动写入其他仓库。入口可见、模型读取和任务验收分别核实。

## 本地安装

在已检出的仓库根目录执行。使用旧插件时，先记录原配置和调用方，停用所有生效的旧来源，再启用本插件。保留检出目录作为本地来源。

```sh
codex plugin marketplace add "$PWD"
codex plugin add agent-skills-next@agent-skills-next
```

新建会话核对入口来源和版本。迁移时需更新[五个旧引用](evals/m5/README.md)，保留原调用条件。无需全局复制本仓库的引导。

## 验证

在仓库根目录运行以下检查，均不启动模型，不安装到日常配置。

```sh
python3 -B evals/m1/discovery.py
python3 -B evals/discovery/preview.py
python3 -B evals/m3/paths.py
```

[0.3.4 限制与权限对照](evals/controls.md)覆盖误拒、误放、授权内执行与撤销。

[交付停滞与接续](evals/delivery.md)提供人工复核用例，覆盖授权、回件和重复评审。

[M4 定向复核](evals/m4/focus/README.md)覆盖文档漂移、性能判断与无关检索。先核对交付和权限，再看有无重复操作。Token 用量仅作参考。此前结果见[五个旧入口验证](evals/m4/optimization/README.md)和 [M4 基线](evals/m4/README.md)。

[M3 实测与判据](evals/m3/README.md)包含键盘、数据、权限、性能与交付样本。历史结果对应当时版本，见 [M1](evals/m1/README.md)、[M2](evals/m2/README.md) 和[首次安装态对照](evals/discovery/README.md)。旧版固定哈希的模型评测仅适用于对应快照。

## 设计与维护

[架构与入口边界](docs/architecture.md) · [来源与能力取舍](docs/capability-map.md) · [实施计划](docs/implementation-plan.md) · [M3 来源记录](sources/m3.md)

插件独立于评测和维护工具，不需要旧版技能、后台服务或模型调度器。

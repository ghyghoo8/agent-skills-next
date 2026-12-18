# 能力映射与取舍

这是一份设计对照表。每个来源项只列一个主要去向，允许其他入口引用相同方法。去向表示知识归属，不代表复制上游文本、工具或触发规则。具体执行边界见[架构设计](architecture.md)。

| 来源 | 固定快照 | 计数口径 |
|---|---|---|
| [Addy Osmani / agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488) | 0.6.19 · `57d90c8b288b6d87787e6451f24af6e095ef4488` | [skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/skills) 下 26 个直接子目录的 SKILL.md |
| [Cursor / pstack](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack) | 0.15.51 · `8519d086ddfcc39141ee186d63fb30f27e30f4fb` | [skills](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack/skills) 下 60 个顶层入口，其中 24 个原则。另计 [22 个工作流](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack/skills/poteto-mode/playbooks) |

总计 86 个技能来源项和 22 个工作流。两个项目的 [Addy 许可](https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/LICENSE) 和 [pstack 许可](https://github.com/cursor/plugins/blob/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack/LICENSE) 均为 MIT。引入实质内容时记录来源路径、固定提交、改写理由并保留相应版权和许可声明。其他目录与第三方资产另核适用范围。

## 1. Addy 的 26 个技能

| 来源标识 | 主要去向 | 取舍依据 |
|---|---|---|
| `idea-refine`、`interview-me` | `define-outcome` | 发散与收敛，先核实意图，再做必要访谈 |
| `spec-driven-development`、`constraint-driven-development` | `define-outcome` | 在此定义目标与质量底线。M1 四个入口从首版即各自执行[防退化约束](architecture.md#首批入口的质量底线)，不等待 M3 或强制建档 |
| `api-and-interface-design` | `system-design` | 把接口契约放回系统边界下设计 |
| `planning-and-task-breakdown` | `plan-work` | 按依赖拆分，复杂度决定计划深度 |
| `incremental-implementation`、`code-simplification` | `build-change` | 统一增量实施与保持行为的精简，区分验收标准 |
| `debugging-and-error-recovery` | `diagnose` | 复现、定位、恢复与回归，避免掩盖异常 |
| `test-driven-development` | `verify-behavior` | 保留行为测试、失败样本与回归，不强制所有改动先写测试 |
| `browser-testing-with-devtools` | `verify-behavior` | 作为真实用户路径的一类验证手段，保留会话和数据边界 |
| `code-review-and-quality`、`doubt-driven-development` | `review-change` | 保留两种时机。重大决定落地前独立寻找反例，变更完成后核查真实影响。两者均允许零发现 |
| `performance-optimization` | `optimize` | 以真实瓶颈和工作负载为起点 |
| `security-and-hardening` | `security-engineering` | 从信任边界到依赖风险，按威胁和项目环境选择控制措施 |
| `frontend-ui-engineering`、`accessibility-engineering` | `frontend-engineering` | 统一界面开发和无障碍审计，保留独立审计场景与人工检查 |
| `observability-and-instrumentation` | `observability` | 用最少的运行信号回答实际问题，遵循已接受的告警与服务目标 |
| `deprecation-and-migration` | `migrate` | 明确替换、兼容、切换和恢复条件 |
| `git-workflow-and-versioning` | `git-workflow` | 保持 Git 操作与代码审查、部署分离 |
| `ci-cd-and-automation`、`shipping-and-launch` | `release` | 合并流水线与发布准备，共用制品和回退证据，部署另核权限 |
| `documentation-and-adrs` | `document` | 保留文档漂移检查和决策历史 |
| `context-engineering` | `plan-work` | 上下文管理作为恢复、交接与规则维护方法 |
| `source-driven-development` | `investigate` | 核实官方资料、版本和适用性 |
| `using-agent-skills` | 维护期 | 用精确描述和示例替代强制入口 |

## 2. pstack 的 36 个功能型技能

| 来源标识 | 主要去向 | 取舍依据 |
|---|---|---|
| `in-your-own-words`、`reframe`、`sharpen` | `define-outcome` | 用复述、跨领域概念和专业标准澄清目标，避免放大范围 |
| `arena` | `evaluate-options` | 按相同标准比较独立候选，保留现状选项，不固定模型阵容 |
| `architect` | `system-design` | 先判断状态所有权与边界，再选形态 |
| `typescript-best-practices` | `system-design` | 仅作 TypeScript 专项参考，不因文件后缀触发整套流程 |
| `figure-it-out`、`swarm`、`show-me-your-work`、`poteto-mode` | `plan-work` | 提取复杂任务设计、并行分工、关键决定记录和场景选择。去掉总控依赖 |
| `correct` | `build-change` | 重复错误优先用结构、类型或测试消除，验证措施能捕获旧错 |
| `tdd` | `verify-behavior` | 按风险选用红绿重构 |
| `create-verification-skill`、`maintain-verification-skill` | `verify-behavior` | 复用现有工具，按收益建设和维护项目验证路径 |
| `blast-radius`、`interrogate`、`no-comments` | `review-change` | 验证关键安全假设和隐式影响，保留有价值的解释性注释 |
| `benchmark-checklist` | `optimize` | 检查限制因素、噪声、错误和实际完成的工作量 |
| `technical-writing`、`unslop`、`bro`、`teach` | `document` | 按读者组织技术说明，保留事实与取舍，删除模板化套话 |
| `ketchup`、`recall` | `plan-work` | 核对现场与历史，汇报实际变化和待决事项，不跨越访问边界 |
| `how`、`why` | `investigate` | 区分运行机制与历史原因，各自查对应证据 |
| `poteto-help`、`reflect`、`no-prose` | 维护期 | 帮助、经验提取与规则消融用于维护，禁止擅自修改自身 |
| `create-formal-verification-skill`、`maintain-formal-verification-skill`、`statechart` | 暂缓 | 模型检查、证明及可视化需要独立的项目需求和工具链 |
| `make-bot-ui`、`setup-pstack`、`ketchup-video`、`automate-me` | 排除 | 专用 Bot、宿主配置、视频汇报和个人模式自动生成超出通用工程插件范围 |

## 3. pstack 的 24 条工程原则

| 来源标识 | 主要去向 | 取舍依据 |
|---|---|---|
| `principle-experience-first` | `define-outcome` | 用实际体验校验范围取舍 |
| `principle-exhaust-the-design-space`、`principle-foundational-thinking`、`principle-model-the-domain`、`principle-redesign-from-first-principles` | `system-design` | 围绕领域、数据结构和替代设计取舍，仅对重大不确定性比较原型 |
| `principle-boundary-discipline`、`principle-type-system-discipline` | `system-design` | 外部输入在边界验证，内部依赖有效类型约束 |
| `principle-separate-before-serializing-shared-state`、`principle-sequence-verifiable-units`、`principle-never-block-on-the-human` | `plan-work` | 先分离写入，按可验收单元推进，授权内直接办 |
| `principle-laziness-protocol`、`principle-subtract-before-you-add`、`principle-minimize-reader-load`、`principle-build-the-lever`、`principle-encode-lessons-in-structure`、`principle-make-operations-idempotent` | `build-change` | 先减后加，控制阅读成本，按稳定性与收益决定工具化，重试需幂等 |
| `principle-attack-the-premise`、`principle-fix-root-causes` | `diagnose` | 重复失败时验证共同假设，回到最早出错点 |
| `principle-test-behavior-not-implementation` | `verify-behavior` | 断言可观察行为，避免锁定内部实现 |
| `principle-prove-it-works` | `verify-behavior` | 直接观察验收目标，说明证据局限 |
| `principle-explain-the-number` | `optimize` | 解释数字代表什么，排除少做工作造成的假改善 |
| `principle-migrate-callers-then-delete-legacy-apis`、`principle-outcome-oriented-execution` | `migrate` | 围绕目标架构清理旧接口，对外消费者和回退要求优先 |
| `principle-guard-the-context-window` | `plan-work` | 只带入当前判断需要的证据 |

## 4. pstack 的 22 个工作流

| 来源标识 | 主要去向 | 取舍依据 |
|---|---|---|
| `prototype` | `define-outcome` | 用最小原型回答关键不确定性，不默认开始正式开发 |
| `autonomous-run`、`multi-phase-plan` | `plan-work` | 区分仅交付计划与获准持续执行，不导入后台唤醒机制 |
| `feature`、`refactoring` | `build-change` | 新增行为与保行为重构分两条路径 |
| `bug-fix`、`runtime-forensics`、`trace-forensics` | `diagnose` | 区分现有采样、获准现场取证与实际修复 |
| `visual-parity` | `verify-behavior` | 视觉一致性任务锁定基线并比较结果 |
| `perf-issue`、`hillclimb` | `optimize` | 区分一次优化与持续实验，拒绝无收益的固定尝试次数 |
| `opening-a-pr`、`worktree-cleanup`、`babysit`、`shipping`、`autopilot-full`、`autopilot-stack` | `git-workflow` | 拆为 PR 创建、跟进、已验证交接、获准合入和工作区清理。验证通过不自动合入 |
| `pause-safely`、`session-pickup` | `plan-work` | 复用检查点并核实变化，不从交接文字推断新增权限 |
| `investigation` | `investigate` | 只读调查交付事实与缺口，不推断修复授权 |
| `eval`、`authoring-a-skill` | 维护期 | 技能编写和盲评方法只用于维护 |

## 5. 辅助能力

| 来源 | 处理方式 |
|---|---|
| [Addy 命令](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/commands) | spec、constraints 归目标，planning 归计划，build、code-simplify 归实施，test 归验证，review 归审查，a11y 归前端，webperf 归优化，ship 归发布。命令只是原宿主入口 |
| [Addy 专家角色](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/agents) | 代码、无障碍、测试、性能、安全审查提炼为对应检查视角，不固定五位执行者 |
| [Addy 参考资料](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488/references) | 安全、性能、无障碍、观测和测试归专项入口。完成标准与协作按需共享。CLI 选择只保留可检查的版本、输入、输出和失败条件。20 份同内容副本不重复引入 |
| Addy Hooks 与脚本 | 不带入会话启动、缓存、忽略规则、审计脚本和质量门禁实现。保留诊断与质量条件，优先复用目标项目工具 |
| [pstack 代理](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack/agents) | 提取任务交接和注释价值判断，舍弃角色扮演、固定人选与模型配置 |
| [Benny 自动化](https://github.com/cursor/plugins/tree/8519d086ddfcc39141ee186d63fb30f27e30f4fb/pstack/automations/benny) | setup-benny、triage-issue-reports、reproduce-and-fix-issues 属于特定自动化。只借鉴报告去重、复现与修复前后取证，不引入 Slack、工单写入或自动 PR |
| pstack 其他资源 | 验证路径示例、决策记录、语言模式和审查提示按需改写。不携带 PR 监控、状态图工具链、工作区清理脚本或锁文件 |

## 6. 自研实践与冲突裁决

| 实践或冲突 | 单一主责 | 首版决定 |
|---|---|---|
| 评估一个具体方案是否值得采用 | `evaluate-options` | 将现状与备选按价值、一次性与持续成本、风险、可逆性比较。若缺关键证据，提出最小可区分实验 |
| 判断该做多少、何时停止 | `scope-and-complexity-review` | 允许保持、缩减、退役或直接结项。该职责跨越代码复杂度和整个任务的投入，保留独立入口 |
| 按阶段主动推进、减少重复确认 | `plan-work` | 延用有效授权和决定，区分例行执行与新增高代价选择，不自动启动后台任务 |
| 项目验证建设与证据可信度 | `verify-behavior` | 统一创建和维护方法，先复用测试，区分模拟、线上实证和负责人验收 |
| 对抗式审查要求全部运行复现 | `review-change` | 静态契约足以证明的缺陷可报告并注明推导依据。声称已复现、已运行或实际影响时须有对应版本的运行证据，否则标明未验证 |
| 是否立即删除旧实现 | `migrate` | 已确认无人依赖的内部路径可以退役。对外兼容、恢复能力或未迁移消费者仍有需求时保留必要机制 |

旧版不作为第三套导入清单。发现遗漏时先给出真实任务和预期行为，再决定补充现有入口、增加参考或调整入口划分。

# Skill v1 前端 Agent 升级参考

这个文档用于规划后续升级：把当前命令行流程升级成一个带前端页面的 Skill 创建、评估、人工修复和复测工作台。

当前已有流程是：

```text
skill-creator-pro 创建 Skill
  -> skill-benchmark 评估 Skill
  -> standalone_agent.py 功能测试 Skill 是否能被识别和触发
  -> 人工根据结果修改 Skill
  -> 再次评估和测试
```

升级目标不是只做一个 benchmark 看板，而是做一个完整的前端 Agent 工作流：

```text
创建 Skill -> 评估 Skill -> 查看问题 -> 生成修复建议 -> 人工确认 -> 执行修复 -> 再次评估 -> 记录版本
```

## 1. 升级目标

前端页面应该解决四件事：

- 让用户在页面里创建和管理 `skill-build/` 下的 Skill。
- 让用户一键运行 benchmark，并清楚看到评估结果。
- 让 Agent 基于评估结果提出修复建议，但不默认自动改文件。
- 让用户确认修复后，再由系统修改 Skill，并重新评估。

核心原则：

```text
Agent 可以诊断和建议，最终修改动作需要用户确认。
```

这样可以避免 benchmark 分数误导系统做错误修改。Skill 的触发边界、工作流设计和输出格式通常包含人的意图，不能完全交给自动评分决定。

## 2. 推荐产品形态

建议做成一个本地前端页面，后端调用现有 Python 脚本。

```text
Frontend UI
  -> Backend API
    -> skill-creator-pro scripts
    -> skill-benchmark scripts
    -> standalone_agent.py
    -> skill-build/<skill-name>/SKILL.md
```

前端不直接读写复杂逻辑，只负责展示状态、收集用户确认和触发后端动作。

## 3. 页面模块

### 3.1 Skill 列表

展示 `skill-v1/skill-build/` 下已有 Skill：

- Skill 名称
- description
- 最近一次 benchmark 分数
- 最近一次功能测试结果
- 当前状态：未评估、通过、需修复、修复中、已复测

可执行动作：

- 新建 Skill
- 打开 Skill 详情
- 运行 benchmark
- 运行 standalone 功能测试
- 查看历史记录

### 3.2 Skill 创建页

对应当前 `skill-creator-pro` 流程：

```text
输入需求描述
  -> 推荐范式
  -> 生成 Skill 脚手架
  -> 编辑 SKILL.md
  -> 审查
```

页面字段建议：

- Skill 名称
- 需求描述
- 范式选择
- 触发条件
- 工作流步骤
- 输入输出格式
- 验证标准

后端调用：

```bash
python3 skill-v1/skill-creator-pro/scripts/paradigm_recommender.py
python3 skill-v1/skill-creator-pro/scripts/init_skill_pro.py
python3 skill-v1/skill-creator-pro/scripts/review_skill.py
```

### 3.3 Benchmark 评估页

对应当前 `skill-benchmark` 流程。

页面应该展示：

- prompt case 列表
- 是否应该触发 Skill
- 实际是否触发
- 输出质量分数
- 失败原因
- baseline 和 with-skill 的差异
- raw output
- 评分说明

后端调用：

```bash
python3 skill-v1/skill-benchmark/scripts/candidate_check.py
python3 skill-v1/skill-benchmark/scripts/run_benchmark.py
python3 skill-v1/skill-benchmark/scripts/score_benchmark.py
python3 skill-v1/skill-benchmark/scripts/aggregate_results.py
```

### 3.4 功能测试页

对应 `standalone_agent.py`。

这个页面用于模拟真实用户请求，检查 Skill 是否会被识别和路由。

页面输入：

- 用户请求
- 选择测试模型
- 选择扫描目录，默认 `skill-v1/skill-build/`

页面输出：

- 是否触发 Skill
- 触发哪个 Skill
- Agent 是否读取了对应 `SKILL.md`
- 触发依据
- 未触发原因
- 下一步建议

后端调用：

```bash
uv run --with langchain --with langchain-core --with langchain-deepseek \
  --with pyyaml --with python-dotenv \
  python skill-v1/standalone_agent.py "用户请求"
```

## 4. 人工修复工作流

这是升级重点。benchmark 后不应该直接自动修复，而应该进入一个人工确认流程。

推荐流程：

```text
benchmark 输出问题
  -> Agent 生成诊断
  -> Agent 生成修复建议
  -> 前端展示 diff 预览
  -> 用户选择接受、修改或拒绝
  -> 后端写入 SKILL.md
  -> 自动再次 review
  -> 自动再次 benchmark
  -> 自动再次 standalone 功能测试
  -> 保存本次迭代记录
```

### 4.1 问题分类

前端应该把问题分成几类：

- 触发失败：应该触发但没有触发。
- 误触发：不应该触发但触发了。
- 输出不稳定：同类 prompt 输出结构不一致。
- 输出质量低：没有遵守 Skill 的工作流或格式。
- 说明不清：`description`、触发条件或步骤过宽、过窄、模糊。
- 资源缺失：引用的 `references/`、`scripts/` 或 `assets/` 不存在。

### 4.2 修复建议

Agent 可以提出这些类型的修复：

- 改写 `description`，让触发边界更明确。
- 增加 should-trigger 和 should-not-trigger 示例。
- 调整工作流步骤顺序。
- 明确输出格式。
- 增加失败处理规则。
- 补充验证标准。
- 增加或修复引用资源。

但每条建议都应该带上：

- 修改原因
- 影响范围
- 预期改善的 benchmark case
- diff 预览
- 风险说明

### 4.3 用户确认

前端至少提供三个动作：

```text
Accept
Edit
Reject
```

- `Accept`：按 Agent 建议写入文件。
- `Edit`：用户先改建议，再写入文件。
- `Reject`：保留当前 Skill，不执行修复。

不要默认静默写入 `SKILL.md`。

## 5. 数据记录

建议每次评估和修复都保存一份记录，便于回溯。

推荐目录：

```text
skill-v1/skill-build/<skill-name>/
├── SKILL.md
└── .skill-v1/
    ├── benchmark-runs/
    ├── repair-proposals/
    ├── standalone-runs/
    └── changelog.md
```

记录内容：

- 运行时间
- 使用模型
- benchmark 输入
- benchmark 输出
- 修复建议
- 用户确认结果
- 修改前后的 diff
- 复测结果

## 6. 后端 API 建议

可以先做一个很薄的本地 API 层，包装现有脚本。

建议接口：

```text
GET  /api/skills
POST /api/skills
GET  /api/skills/:name
PUT  /api/skills/:name
POST /api/skills/:name/review
POST /api/skills/:name/benchmark
POST /api/skills/:name/standalone-test
POST /api/skills/:name/repair-proposal
POST /api/skills/:name/apply-repair
GET  /api/skills/:name/history
```

第一版不要重写现有 Python 逻辑，只把已有脚本包成 API。

## 7. 前端信息架构

推荐页面：

```text
/skills
/skills/new
/skills/:name
/skills/:name/edit
/skills/:name/benchmark
/skills/:name/test
/skills/:name/repair
/skills/:name/history
```

Skill 详情页建议分成几个 tab：

```text
Overview | SKILL.md | Benchmark | Functional Test | Repair | History
```

## 8. MVP 顺序

建议按这个顺序做，不要一开始就做全自动 Agent：

```text
1. Skill 列表和详情页
2. SKILL.md 在线查看和编辑
3. 创建 Skill 表单，调用 init_skill_pro.py
4. review 按钮，调用 review_skill.py
5. benchmark 按钮，展示结果
6. standalone 测试按钮，展示触发判断
7. 基于 benchmark 生成修复建议
8. diff 预览和用户确认
9. 应用修复后自动 review + benchmark + standalone
10. 保存历史记录
```

## 9. 不建议第一版做的事

- 不要让 benchmark 结果直接自动改 `SKILL.md`。
- 不要把所有逻辑重写到前端。
- 不要一开始做复杂多用户权限。
- 不要让 `standalone_agent.py` 获得 shell、联网或任意文件读写能力。
- 不要把 API Key 写入前端代码或仓库文件。

## 10. 成功标准

第一版前端 Agent 做到下面这些就足够：

- 能看到 `skill-build/` 下所有 Skill。
- 能创建一个新 Skill。
- 能运行 review。
- 能运行 benchmark。
- 能运行 standalone 功能测试。
- 能根据评估结果生成修复建议。
- 能让用户确认后再修改 `SKILL.md`。
- 能复测并记录每次迭代结果。


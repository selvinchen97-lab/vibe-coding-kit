# Skill v1 使用说明

这个目录是一套用于创建、评估和功能测试 AI Skill 的工具。它由两个核心 Skill 和一个独立测试脚本组成：

- `skill-creator-pro/`：用于设计、创建、审查和改进 Skill。
- `skill-benchmark/`：用于评估一个 Skill 是否真的有效。
- `standalone_agent.py`：用于测试生成后的 Skill 是否能被 Agent 识别和路由。

推荐把它理解成一条完整流程：

```text
设计 Skill -> 生成 Skill -> 审查 Skill -> benchmark 评估 -> standalone 功能测试 -> 根据结果迭代
```

## 目录结构

```text
skill-v1/
├── README.md              # 本说明文档
├── skill-creator-pro/      # 创建、审查、升级 Skill 的工具
├── skill-benchmark/        # 评估 Skill 效果的工具
├── skill-build/            # 新生成 Skill 的默认存放目录
└── standalone_agent.py     # 只读功能测试 Agent
```

## 1. 使用 skill-creator-pro 创建或审查 Skill

`skill-creator-pro` 适合在这些场景使用：

- 想创建一个新的 `SKILL.md`
- 想把重复工作流变成可复用 Skill
- 想检查现有 Skill 写得是否合理
- 想改进 Skill 的触发条件、结构和验证方式

### 1.1 判断 Skill 应该属于哪种范式

先根据你的需求，让工具推荐 Skill 范式：

```bash
# Run from the repository root.

python3 skill-v1/skill-creator-pro/scripts/paradigm_recommender.py \
  --description "我想创建一个用于总结长文档的 skill"
```

常见范式包括：

- `operator`：适合执行确定性流程，比如批处理、转换、部署。
- `navigator`：适合搜索、路由、决策指导。
- `architect`：适合生成可复用模板、框架、结构。
- `partner`：适合需要多轮协作、反馈和迭代的任务。
- `orchestrator`：适合协调多个工具、多个步骤或多个 agent。
- `scout`：适合检查、诊断、调研未知问题。
- `philosopher`：适合定义原则、规则、治理规范。

### 1.2 创建 Skill 脚手架

确认范式后，生成一个新的 Skill 目录：

```bash
python3 skill-v1/skill-creator-pro/scripts/init_skill_pro.py \
  my-skill-name \
  --paradigm navigator
```

生成后会得到类似结构：

```text
skill-v1/skill-build/
└── my-skill-name/
    └── SKILL.md
```

如果该范式需要额外资源，脚本也可能创建 `references/`、`scripts/` 或 `assets/`。

### 1.3 审查 Skill

写完或修改完 Skill 后，运行审查：

```bash
python3 skill-v1/skill-creator-pro/scripts/review_skill.py \
  skill-v1/skill-build/my-skill-name
```

审查重点包括：

- 是否有合法的 YAML frontmatter
- `name` 和 `description` 是否清晰
- 触发条件是否准确
- 工作流是否可执行
- 是否有约束和验证标准

## 2. 使用 skill-benchmark 评估 Skill

`skill-benchmark` 适合在这些场景使用：

- 想知道一个 Skill 是否真的有用
- 想比较有 Skill 和无 Skill 的效果差异
- 想比较两个 Skill 或两个版本
- 想积累长期评估结果和趋势

### 2.1 检查候选 Skill 是否可评估

```bash
python3 skill-v1/skill-benchmark/scripts/candidate_check.py \
  skill-v1/skill-build/my-skill-name
```

如果结构不完整，先修复 Skill，再继续 benchmark。

### 2.2 运行快速 benchmark

可以先用内置 prompt 模板跑一次快速检查：

```bash
python3 skill-v1/skill-benchmark/scripts/run_benchmark.py \
  --skill skill-v1/skill-build/my-skill-name \
  --mode quick-check \
  --prompts skill-v1/skill-benchmark/assets/benchmark-prompts-template.json \
  --model test-model \
  --output-dir ./benchmark-output
```

这会生成 raw benchmark 结果，用于后续评分和汇总。

### 2.3 对 benchmark 结果评分

如果生成了 raw 结果文件，可以用评分脚本处理：

```bash
python3 skill-v1/skill-benchmark/scripts/score_benchmark.py \
  ./benchmark-output/<raw-result-file>.json
```

### 2.4 汇总多个结果

当有多个 benchmark 结果时，可以汇总：

```bash
python3 skill-v1/skill-benchmark/scripts/aggregate_results.py \
  ./benchmark-output
```

## 3. 使用 standalone_agent.py 做功能测试

`standalone_agent.py` 不负责创建 Skill，也不负责跑 benchmark。它只测试一件事：

```text
用户给出一个真实请求时，Agent 能不能发现 skill-build/ 里的 Skill，并读取对应的 SKILL.md 做路由判断。
```

典型用法：

```bash
export DEEPSEEK_API_KEY="你的 DeepSeek API Key"

uv run --with langchain --with langchain-core --with langchain-deepseek \
  --with pyyaml --with python-dotenv \
  python skill-v1/standalone_agent.py \
  "请帮我抓取最新百度新闻并输出标准报告"
```

它默认扫描：

```text
skill-v1/skill-build/
```

输出结果应该回答：

- 是否应该激活某个 Skill
- 激活依据是什么
- 是否读取了对应的 `SKILL.md`
- 下一步建议用哪个创建、评估或修复命令

注意：这个脚本是只读测试工具，不会执行 Skill 内的真实业务动作，也不会联网或运行 shell 命令。

## 4. 推荐工作流

### 创建新 Skill

```text
1. 用 paradigm_recommender.py 判断范式
2. 用 init_skill_pro.py 创建脚手架
3. 编辑生成的 SKILL.md
4. 用 review_skill.py 审查
5. 用 skill-benchmark 做快速评估
6. 用 standalone_agent.py 做真实请求触发测试
7. 根据评估和测试结果继续修改
```

### 改进已有 Skill

```text
1. 用 review_skill.py 审查现有 Skill
2. 修复结构、触发条件、工作流和验证问题
3. 用 candidate_check.py 确认可以进入评估
4. 用 run_benchmark.py 或 run_real_benchmark.py 评估效果
5. 用 standalone_agent.py 检查真实请求下是否会正确触发
6. 根据结果继续迭代
```

### benchmark 是否会自动修复

不会。`skill-benchmark` 只负责评估、评分和暴露问题信号，不会自动修改 `skill-build/<skill-name>/SKILL.md`。

当前修复流程是：

```text
benchmark 输出结果 -> 人或 Agent 阅读结果 -> 修改 SKILL.md -> 再次 benchmark -> 再次 standalone 测试
```

如果以后要做自动修复，建议新增一个单独脚本，例如：

```text
skill-v1/skill-benchmark/scripts/repair_skill_from_benchmark.py
```

更稳妥的方式是先生成修复建议，再由使用者确认后改文件。

## 5. 如何在 Codex 中触发这些 Skill

如果这两个 Skill 已安装到 Codex 的 skills 目录，可以直接用自然语言触发：

```text
Use $skill-creator-pro to create a skill for summarizing research papers.
```

```text
Use $skill-benchmark to evaluate skill-v1/skill-build/my-skill-name.
```

如果还没有安装，可以先把下面两个目录复制或安装到 Codex 的 skills 目录：

```text
skill-v1/skill-creator-pro
skill-v1/skill-benchmark
```

## 6. 新手应该先看哪些文件

建议按这个顺序阅读：

```text
skill-v1/README.md
skill-v1/skill-creator-pro/SKILL.md
skill-v1/skill-benchmark/SKILL.md
skill-v1/skill-creator-pro/references/core/quick-start.md
skill-v1/skill-benchmark/references/benchmark-workflow.md
skill-v1/standalone_agent.py
```

## 7. 注意事项

- `skill-creator-pro` 主要解决“怎么写一个好 Skill”。
- `skill-benchmark` 主要解决“这个 Skill 是否真的有效”。
- `standalone_agent.py` 主要解决“这个 Skill 在真实请求里是否能被识别和路由”。
- 新生成的 Skill 默认存放在 `skill-v1/skill-build/<skill-name>/`。
- 不要只看 `SKILL.md` 是否格式正确，还要评估它在真实 prompt 下是否触发准确、输出稳定。

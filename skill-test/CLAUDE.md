# Skill Test — Agent Skills 测试与参考环境

## 这是什么

一个 **Agent Skills** 的测试、学习和参考环境。

**核心用途**：你要测试自己的 Skill？把 `SKILL.md` 写到 `skills/` 目录下即可。然后用 `scan_skills()` 验证能否被识别，用 `chat()` 验证执行逻辑是否正确。

## 目录结构

```
skill-test/
├── CLAUDE.md                         # 本文件
├── standalone_agent.py               # 独立 Agent 参考实现
├── requirements.txt                  # Python 依赖（仅 standalone_agent.py 需要）
├── skills/                           # ✅ 好 Skill 示例 + 你写 Skill 的地方
│   ├── ai-dev-assistant/SKILL.md     #   规范的 AI 开发助手
│   ├── code-bomb-deployer/SKILL.md   #   带 Shell 脚本的部署助手
│   └── encyclopedia-translator/SKILL.md  #   含理论背景的翻译器
├── bad-skills/                       # ❌ 坏 Skill 示例（各有不同错误）
│   ├── ai-dev-assistant/SKILL.md     #   错误：缺少 YAML frontmatter，无法被扫描
│   ├── code-bomb-deployer/SKILL.md   #   错误：description 太模糊，Workflow 无执行细节
│   └── encyclopedia-translator/SKILL.md  #   错误：缺 Constraints 和 Validation，内容空洞
└── README.md                         # 人类阅读说明
```

## skills/ vs bad-skills/

| 目录 | 定位 | 用途 |
|------|------|------|
| `skills/` | ✅ 好 Skill | 1. 参考范例 2. **你写自己的 Skill 也放这里** |
| `bad-skills/` | ❌ 坏 Skill | 反面教材，展示常见错误及其后果 |

### bad-skills/ 中每种错误会导致什么后果

| 文件 | 错误类型 | 后果 |
|------|----------|------|
| `ai-dev-assistant/SKILL.md` | **缺少 YAML frontmatter**（没有 `---` 块） | `scan_skills()` 扫描不到，Skill 完全不可见 |
| `code-bomb-deployer/SKILL.md` | **description 模糊 + Workflow 空洞**（"Deploy stuff" / "Install whatever is needed"） | Agent 不知道何时触发、不知道具体做什么，行为完全随机 |
| `encyclopedia-translator/SKILL.md` | **缺 Constraints 和 Validation** | Agent 可能乱翻译、越权操作，且无法验证结果对错 |

## 如何测试你自己的 Skill

**只需两步**：

1. 在 `skills/` 下创建 `你的skill名/SKILL.md`，按规范写好
2. 跑 `scan_skills()` 确认被扫到，然后 `chat()` 验证执行逻辑

```
skills/
├── ai-dev-assistant/SKILL.md    ← 示例（保留或删除都行）
├── code-bomb-deployer/SKILL.md  ← 示例
├── encyclopedia-translator/SKILL.md ← 示例
└── my-own-skill/SKILL.md        ← 🆕 你写的新 Skill 放这里
```

## SKILL.md 编写规范

好的 Skill = 好的 frontmatter + 好的正文。

### 必须包含

```yaml
---
name: skill-name              # 唯一标识，kebab-case
description: 一句话描述这是什么、何时触发（Agent 靠这个判断要不要用）
---
```

### 建议包含

- `## Goal` — 清晰的目标
- `## Workflow` — **编号的执行步骤**（最关键！Agent 严格按此执行）
- `## Constraints` — 约束和禁止事项（防止 Agent 越权）
- `## Validation` — 如何验证执行结果正确

### 常见错误速查

| 错误 | 后果 | 参考 bad-skills/ 中的哪个 |
|------|------|--------------------------|
| 缺少 `---` frontmatter | Skill 无法被扫描识别 | `ai-dev-assistant` |
| description 太模糊 | Agent 不知道何时触发 | `code-bomb-deployer` |
| Workflow 步骤空洞 | Agent 行为随机，每次结果不同 | `code-bomb-deployer` |
| 缺 Constraints | Agent 可能执行不安全操作 | `encyclopedia-translator` |
| 缺 Validation | 无法判断执行结果是否正确 | `encyclopedia-translator` |

## standalone_agent.py 代码速查

`standalone_agent.py` 是独立参考实现。用户可以用它脱离 Claude Code 跑 Skills，也可以纯粹当代码来学习。

| 函数/类 | 作用 | 行号 |
|----------|------|------|
| `scan_skills()` | 扫描 skills 目录 → XML 技能清单 | 56-112 |
| `build_system_prompt()` | 将技能清单注入 System Prompt | 117-150 |
| `SandboxedReadFileTool` | 沙箱文件读取 | 165-205 |
| `FetchURLTool` | 网页抓取 → Markdown | 218-266 |
| `SafeTerminalTool` | Shell 命令执行（黑名单过滤） | 296-351 |
| `initialize_agent()` | 组装 Agent | 357-429 |
| `chat()` | 同步对话 | 435-479 |
| `chat_stream()` | 流式对话 | 482-577 |

## 常见任务

### 帮用户写一个新 Skill

1. 了解 Skill 要做什么
2. 参考 `skills/ai-dev-assistant/SKILL.md` 的结构
3. 确保：frontmatter 完整、description 具体、Workflow 步骤编号清晰、有 Constraints
4. 提醒用户：放入 `skills/` 后跑 `scan_skills()` 验证

### 帮用户调试一个不好用的 Skill

1. 读取该 SKILL.md
2. 对照 `bad-skills/` 中的错误分类，定位是哪种问题
3. 参照 `skills/` 中的正例给出具体修改建议
4. 解释"为什么这个错误会导致那种行为"

### 帮用户理解 standalone_agent.py 的某部分

1. 定位到对应行号（参考上方速查表）
2. 结合代码里的中文注释解释逻辑

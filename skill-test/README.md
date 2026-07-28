# Skill Test — Agent Skills 测试环境

**一句话**：要测试你自己的 Skill，把 `SKILL.md` 写到 `skills/` 目录下就行了。

## 目录结构

```
skill-test/
├── skills/                           # ✅ 好 Skill 示例 + 你写新 Skill 的地方
│   ├── ai-dev-assistant/SKILL.md     #   参考范例：规范的 AI 开发助手
│   ├── code-bomb-deployer/SKILL.md   #   参考范例：含 Shell 脚本的部署助手
│   └── encyclopedia-translator/SKILL.md  #   参考范例：含理论背景的翻译器
├── bad-skills/                       # ❌ 坏 Skill 示例（各有不同错误，反面教材）
│   ├── ai-dev-assistant/SKILL.md     #   错误：缺少 YAML frontmatter，无法被扫描
│   ├── code-bomb-deployer/SKILL.md   #   错误：description 模糊 + Workflow 空洞
│   └── encyclopedia-translator/SKILL.md  #   错误：缺 Constraints 和 Validation
├── standalone_agent.py               # 独立 Agent 参考实现
├── requirements.txt                  # Python 依赖（仅 standalone_agent.py 需要）
├── CLAUDE.md                         # Claude Code 项目说明书
└── README.md                         # 本文件
```

## skills/ vs bad-skills/

| 目录 | 是什么 | 怎么用 |
|------|--------|--------|
| `skills/` | ✅ **好 Skill 范例** | 参考它的写法；**你自己的新 Skill 也放这里** |
| `bad-skills/` | ❌ **坏 Skill 范例** | 反面教材，展示常见错误会导致什么后果 |

## 如何测试你自己的 Skill

### 1. 写一个 Skill

在 `skills/` 下新建文件夹，放入 `SKILL.md`：

```
skills/
└── my-skill/
    └── SKILL.md
```

`SKILL.md` 最小模板：

```markdown
---
name: my-skill
description: 一句话说清楚这个技能做什么、何时触发
---

# My Skill

## Goal
清晰描述目标

## Workflow
1. 第一步做什么
2. 第二步做什么
3. ...

## Constraints
- 不能做什么
- 要注意什么

## Validation
- 如何判断结果正确
```

### 2. 验证 Skill

用 `standalone_agent.py` 跑一下：

```python
from pathlib import Path
from standalone_agent import scan_skills, initialize_agent, chat

# 确认你的 Skill 能被扫描到
snapshot = scan_skills(Path("./skills"))
print(snapshot)  # 检查 XML 里有没有你的 Skill

# 初始化 Agent 并对话测试
agent = initialize_agent(api_key="sk-xxx", skills_dir=Path("./skills"))
response = chat(agent, "用你的触发指令测试")
print(response)
```

### 3. 调试

如果行为不对，对照 `bad-skills/` 中的错误分类自查：

| 症状 | 可能原因 | 参考 |
|------|----------|------|
| Skill 完全不被识别 | 缺少 `---` frontmatter | `bad-skills/ai-dev-assistant` |
| Agent 不知道什么时候触发 | description 太模糊 | `bad-skills/code-bomb-deployer` |
| Agent 行为随机、不可预测 | Workflow 步骤空洞 | `bad-skills/code-bomb-deployer` |
| Agent 越权或不安全 | 缺 Constraints | `bad-skills/encyclopedia-translator` |
| 不知道执行结果对不对 | 缺 Validation | `bad-skills/encyclopedia-translator` |

## bad-skills/ 错误详情

| 文件 | 故意的错误 | 导致的后果 |
|------|-----------|-----------|
| `ai-dev-assistant/SKILL.md` | **没有 YAML frontmatter**（整段 `---` 被删掉） | `scan_skills()` 扫不到，Skill 在 Agent 眼里不存在 |
| `code-bomb-deployer/SKILL.md` | **description 写成 "Deploy stuff."**，Workflow 只有 "Install whatever is needed" 这种空话 | Agent 不知道具体要执行什么，每次结果都不一样 |
| `encyclopedia-translator/SKILL.md` | **删掉了 Constraints 和 Validation**，正文只有 13 行 | Agent 没有约束，可能随便翻、漏内容，且无法验证质量 |

你可以用 `scan_skills(Path("./bad-skills"))` 对比扫描结果，看看 `ai-dev-assistant` 是否会消失。

## standalone_agent.py

一个不依赖 Claude Code 的独立 Agent 实现，核心只有 600 行，代码内有详细中文注释。

如果你想脱离 Claude Code 运行：

```bash
pip install langchain langchain-core langchain-deepseek pyyaml requests html2text python-dotenv
export DEEPSEEK_API_KEY="sk-xxx"
python standalone_agent.py
```

## 相关文件

- [CLAUDE.md](CLAUDE.md) — 给 Claude Code 看的完整项目说明
- [standalone_agent.py](standalone_agent.py) — 独立 Agent 参考实现

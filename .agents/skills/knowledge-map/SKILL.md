---
name: knowledge-map
description: |
  通用知识图谱管理技能。用于创建、更新、维护基于 Excalidraw 的知识图谱系统，适用于任何学习领域（考试备考、技术学习、课程学习等）。
  当用户提到以下场景时必须触发此技能：
  - "帮我创建第X章知识图谱"、"生成第X章的图"、"把第X章做成思维导图"
  - "学完了"且已完成 interactive-learning 的掌握度评估后（更新学习状态、搜索热点事件）
  - "更新热点"、"搜索热点事件"、"帮我找第X章的相关热点"
  - "审核热点"、"标记热点为已审核"
  - "更新总览图"、"总览图需要加新章节"
  - "创建XX领域的知识图谱"、"帮我整理XX的学习路线"
  此技能与 interactive-learning 联动：interactive-learning 负责学习过程，本技能负责知识图谱的创建和维护。
  当用户说"学完了"时，必须先等待 interactive-learning 完成掌握度评估，再执行本技能的状态更新和热点搜索。
---

# 知识图谱管理

创建和维护基于 Excalidraw 的知识图谱，支持任何学习领域。支持三种工作流：**生成知识图谱**、**学习状态更新**、**热点事件管理**。

## 依赖技能

- `excalidraw-diagram-generator` — 生成基础 Excalidraw 元素（节点、连线、文字）。本技能在其基础上追加 Obsidian 格式封装和链接结构
- `pdf-converter` — 从 PDF 教材中提取内容（可选）
- `interactive-learning` — 苏格拉底式学习系统。本技能在其完成掌握度评估后触发

**重要约束**：不修改上述任何技能的文件，仅在其基础上扩展。

## 领域适配

本技能支持任意学习领域。首次使用时，需要确认以下信息：

### 必需信息
1. **领域名称**：如"系统架构设计师"、"Python编程"、"机器学习"等
2. **目录结构**：知识图谱存放的根目录路径
3. **分类体系**：知识点的分类方式（如按章节、按主题、按难度等）

### 可选信息
4. **PDF 教材**：如有，用于提取内容
5. **评估体系**：掌握度评估标准（默认使用 interactive-learning 的标准）

### 默认配置
如果用户未指定，使用以下默认值：
- 根目录：`{领域名称}/diagrams/`
- 分类：按章节组织
- 颜色方案：使用通用学习状态颜色（见颜色规范）

## 文件格式

所有 `.excalidraw.md` 文件使用 Obsidian Excalidraw 插件格式：
- 前置元数据：`excalidraw-plugin: parsed`
- 文本索引：`## Text Elements` 区域（供 Obsidian 搜索）
- 绘图数据：`## Drawing` 中的 `compressed-json` 代码块（lz-string 压缩 + base64 编码）
- 导航链接：`## Element Links` 使用 `[[wiki-link]]` 语法

使用 `scripts/edit_excalidraw.py` 脚本读写此格式（详见下方脚本说明）。

## 目录结构

```
{领域名称}/diagrams/
├── 总览图.excalidraw.md          ← 导航入口，自动维护
├── {分类1}/
│   ├── {章节1}.excalidraw.md
│   ├── {章节2}.excalidraw.md
│   └── ...
├── {分类2}/
│   ├── {章节3}.excalidraw.md
│   └── ...
├── 热点事件/
│   ├── {章节1}-热点.excalidraw.md
│   └── ...
└── 标签系统/
```

**示例结构**（软考领域）：
```
系统架构设计师/diagrams/
├── 总览图.excalidraw.md
├── 综合知识/
│   ├── 第1章-绪论.excalidraw.md
│   └── ...
├── 案例分析/
├── 论文写作/
└── 热点事件/
```

**示例结构**（技术学习领域）：
```
Python编程/diagrams/
├── 总览图.excalidraw.md
├── 基础语法/
│   ├── 变量与数据类型.excalidraw.md
│   └── ...
├── 面向对象/
├── 标准库/
└── 热点事件/
```

## 工作流一：生成知识图谱

### 触发条件
用户说"帮我创建第X章知识图谱"或类似表述，可选提供 PDF 教材文件。

### 执行步骤

#### Step 1: 确认领域和分类

首次使用时，询问用户：
1. 领域名称
2. 分类体系（或使用默认的章节分类）
3. 如有 PDF，获取文件路径

#### Step 2: 提取内容

1. 如有 PDF，使用 `pdf-converter` 技能的 `flash-extract` 模式提取内容
2. 如果用户已有 `reading_comprehension/` 下的学习笔记（由 `interactive-learning` 生成），也读取这些笔记作为补充
3. 如果没有 PDF，使用 Claude 自身对该领域的知识

#### Step 3: 梳理知识点

从提取的内容中梳理三层知识点结构：
- **一级节点**：整个章节/主题的核心名称
- **二级节点**：章节内的主要小节/子主题
- **三级节点**：每个小节内的关键概念/知识点

为每个知识点标注：
- 重要程度（高频/中频/低频）— 根据领域特点和学习重点判断
- 所属分类（按用户定义的分类体系）

#### Step 4: 生成 Excalidraw JSON

调用 `excalidraw-diagram-generator` 的模式生成基础元素：
1. 生成一级节点（居中，黄色背景 `#ffd43b`）
2. 生成二级节点（围绕一级节点分布，颜色按分类：使用分类颜色方案）
3. 生成三级节点（在二级节点下方，颜色同二级节点）
4. 生成箭头连接（学习顺序用实线，知识关联用虚线）
5. 生成返回链接（`← 返回总览图`，link 指向 `../总览图.excalidraw.md`）

**布局参考**：参见已有图谱的布局结构。

#### Step 5: 封装为 Obsidian 格式

使用 `scripts/edit_excalidraw.py` 的 `create` 命令创建文件框架，然后用 `add` 命令添加元素：

```bash
# 创建空文件
python scripts/edit_excalidraw.py create "{领域名称}/diagrams/{分类}/{章节名}.excalidraw.md" --template chapter

# 添加元素（JSON 数组）
python scripts/edit_excalidraw.py add "{领域名称}/diagrams/{分类}/{章节名}.excalidraw.md" --elements '[...]'
```

#### Step 6: 更新总览图

在总览图中为新章节添加链接。使用 `modify-by-text` 命令找到对应章节文字，添加 `link` 属性：

```bash
python scripts/edit_excalidraw.py modify-by-text "{领域名称}/diagrams/总览图.excalidraw.md" \
  --text "{章节名}" \
  --set '{"link":"[[{分类}/{章节名}.excalidraw]]"}'
```

### 输出文件
- `{分类}/{章节名}.excalidraw.md`
- 更新 `总览图.excalidraw.md`

## 工作流二：学习状态更新

### 触发条件
用户说"学完了"，且 `interactive-learning` 已完成掌握度评估。

**依赖声明**：当用户说"学完了"时，本技能必须等待 `interactive-learning` 完成掌握度评估后再执行。如果 `interactive-learning` 尚未完成，提示用户先完成学习评估。

### 执行步骤

#### Step 1: 确认 interactive-learning 已完成

检查 `reading_comprehension/` 下是否有最新的掌握度评估结果（`## 掌握度评估` 部分）。如果未找到，提示用户先完成学习。

#### Step 2: 更新学习状态

根据掌握度评估结果，更新章节图谱中对应节点的背景色：

- 综合得分 ≥ 8 → 已学（绿色 `#b2f2bb`）
- 综合得分 5-7 → 学习中（黄色 `#ffd43b`）
- 综合得分 < 5 → 保持未学（白色 `transparent`）

使用脚本修改：

```bash
python scripts/edit_excalidraw.py modify-by-text "{领域名称}/diagrams/{分类}/{章节名}.excalidraw.md" \
  --text "{知识点名称}" \
  --set '{"backgroundColor":"#b2f2bb"}'
```

#### Step 3: 搜索热点事件

使用 WebFetch 搜索与本章及下一章相关的领域热点事件：
1. 搜索关键词：本章核心概念 + "最新" "热点" "趋势" + 年份
2. 筛选与学习相关的事件（3-5 个）
3. 为每个热点事件生成节点

#### Step 4: 创建/更新热点事件文件

在 `热点事件/` 目录下创建或更新对应章节的热点事件文件：

```bash
python scripts/edit_excalidraw.py create "{领域名称}/diagrams/热点事件/{章节名}-热点.excalidraw.md" --template chapter
python scripts/edit_excalidraw.py add "{领域名称}/diagrams/热点事件/{章节名}-热点.excalidraw.md" --elements '[...]'
```

热点事件节点格式：
- 背景色：橙色 `#ffe8cc`（待审核状态）
- 文字前缀：`[待审核]`
- 节点内容：事件名称 + 时间 + 相关知识点

### 输出文件
- 更新 `{分类}/{章节名}.excalidraw.md`（学习状态颜色）
- 创建/更新 `热点事件/{章节名}-热点.excalidraw.md`

## 工作流三：热点事件管理

### 审核热点

用户说"审核热点"或"标记XX为已审核"时：

```bash
python scripts/edit_excalidraw.py modify-by-text "{领域名称}/diagrams/热点事件/{章节名}-热点.excalidraw.md" \
  --text "[待审核] 某某事件" \
  --set '{"backgroundColor":"#b2f2bb"}'
```

同时更新文字，去掉 `[待审核]` 前缀（需要先获取元素ID，再修改 text 属性）。

## 脚本说明

### scripts/edit_excalidraw.py

处理 `.excalidraw.md` 文件的 lz-string 压缩格式。依赖 `lzstring` Python 包。

**安装依赖**：
```bash
pip install lzstring
```

**命令列表**：

| 命令 | 说明 | 示例 |
|------|------|------|
| `decompress <file>` | 输出解压后的 JSON | `decompress overview.excalidraw.md` |
| `get-elements <file>` | 列出所有元素 | `get-elements overview.excalidraw.md` |
| `modify <file> --id <id> --set <json>` | 按 ID 修改元素 | `modify f.md --id "abc" --set '{"bg":"#b2f2bb"}'` |
| `modify-by-text <file> --text <str> --set <json>` | 按文字内容修改 | `modify-by-text f.md --text "5.1" --set '{"bg":"#b2f2bb"}'` |
| `add <file> --elements <json>` | 添加新元素 | `add f.md --elements '[{...}]'` |
| `create <file> --template chapter` | 创建新文件 | `create new.md --template chapter` |

**注意**：`modify-by-text` 会修改包含指定文字的文本元素及其父容器（如矩形节点）的属性。

## 颜色规范速查

### 学习状态颜色（通用）

| 用途 | 颜色代码 | 说明 |
|------|---------|------|
| 未学 | `transparent` | 默认 |
| 学习中 | `#ffd43b` | 黄色 |
| 已学 | `#b2f2bb` | 绿色 |

### 重要程度颜色（通用）

| 用途 | 颜色代码 | 说明 |
|------|---------|------|
| 高频/重要 | `#ffc9c9` | 红色 |
| 中频/一般 | `#ffd43b` | 黄色 |
| 低频/了解 | `#b2f2bb` | 绿色 |

### 分类颜色方案

默认分类颜色（可根据领域调整）：

| 分类 | 颜色代码 | 说明 |
|------|---------|------|
| 分类A | `#b2f2bb` | 绿色 |
| 分类B | `#a5d8ff` | 蓝色 |
| 分类C | `#d0bfff` | 紫色 |
| 分类D | `#ffe8cc` | 橙色 |
| 分类E | `#ffc9c9` | 红色 |

**软考领域映射**：
- 综合知识 → `#b2f2bb`（绿色）
- 案例分析 → `#a5d8ff`（蓝色）
- 论文写作 → `#d0bfff`（紫色）

**技术学习领域映射**：
- 基础概念 → `#b2f2bb`（绿色）
- 实践应用 → `#a5d8ff`（蓝色）
- 高级主题 → `#d0bfff`（紫色）

### 热点事件状态颜色

| 状态 | 颜色代码 | 文字前缀 |
|------|---------|---------|
| 待审核 | `#ffe8cc` | `[待审核]` |
| 已审核 | `#b2f2bb` | 无 |

完整规范见 `references/color-conventions.md`。

## 节点模板

详见 `references/node-templates.md`，包含：
- 一级/二级/三级节点模板
- 文字元素模板
- 箭头连接模板
- 返回链接模板
- 标签嵌入格式
- ID 命名规范

## 总览图维护

当创建新章节图谱后，必须更新总览图：
1. 在 `## Text Elements` 中找到对应章节文字
2. 为该文字元素添加 `link` 属性，指向新文件的 Obsidian wiki-link 路径
3. 使用 `modify-by-text` 命令完成

总览图的 `## Element Links` 区域会自动更新（由脚本处理）。

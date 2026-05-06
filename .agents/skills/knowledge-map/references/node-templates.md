# 节点模板

## 知识点节点模板

### 一级节点（章/主题）

```json
{
  "id": "chapter-{N}",
  "type": "rectangle",
  "x": 500,
  "y": 300,
  "width": 200,
  "height": 80,
  "strokeColor": "#1e1e1e",
  "backgroundColor": "#ffd43b",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 1,
  "version": 2,
  "isDeleted": false,
  "boundElements": [],
  "link": null,
  "locked": false,
  "groupIds": [],
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

### 二级节点（节/子主题）

```json
{
  "id": "section-{N}-{M}",
  "type": "rectangle",
  "x": 100,
  "y": 200,
  "width": 280,
  "height": 60,
  "strokeColor": "#1e1e1e",
  "backgroundColor": "#b2f2bb",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 2,
  "version": 2,
  "isDeleted": false,
  "boundElements": [
    {"id": "arrow-{N}", "type": "arrow"}
  ],
  "link": null,
  "locked": false,
  "groupIds": [],
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

### 三级节点（核心概念）

```json
{
  "id": "concept-{N}-{M}-{K}",
  "type": "rectangle",
  "x": 100,
  "y": 300,
  "width": 180,
  "height": 50,
  "strokeColor": "#1e1e1e",
  "backgroundColor": "#b2f2bb",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 3,
  "version": 2,
  "isDeleted": false,
  "boundElements": [],
  "link": null,
  "locked": false,
  "groupIds": [],
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

### 文字元素模板

```json
{
  "id": "text-{N}",
  "type": "text",
  "x": 150,
  "y": 215,
  "width": 150,
  "height": 25,
  "text": "节点名称",
  "fontSize": 20,
  "fontFamily": 5,
  "textAlign": "center",
  "strokeColor": "#1e1e1e",
  "backgroundColor": "transparent",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 4,
  "version": 2,
  "isDeleted": false,
  "boundElements": [],
  "link": null,
  "locked": false,
  "groupIds": [],
  "containerId": null,
  "originalText": "节点名称",
  "autoResize": true,
  "lineHeight": 1.25,
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

### 箭头模板

```json
{
  "id": "arrow-{N}",
  "type": "arrow",
  "x": 400,
  "y": 340,
  "width": 200,
  "height": 100,
  "strokeColor": "#1e1e1e",
  "backgroundColor": "transparent",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 5,
  "version": 2,
  "isDeleted": false,
  "boundElements": [],
  "link": null,
  "locked": false,
  "groupIds": [],
  "points": [
    [0, 0],
    [200, -100]
  ],
  "lastCommittedPoint": null,
  "startBinding": null,
  "endBinding": {
    "elementId": "target-id",
    "mode": "orbit",
    "fixedPoint": [1, 0.5001]
  },
  "startArrowhead": null,
  "endArrowhead": "arrow",
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

### 返回链接模板

```json
{
  "id": "back-link",
  "type": "text",
  "x": 50,
  "y": 960,
  "width": 115,
  "height": 22.5,
  "text": "← 返回总览图",
  "fontSize": 18,
  "fontFamily": 5,
  "textAlign": "left",
  "strokeColor": "#1e1e1e",
  "backgroundColor": "transparent",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "angle": 0,
  "seed": 100,
  "version": 2,
  "isDeleted": false,
  "boundElements": [],
  "link": "../总览图.excalidraw.md",
  "locked": false,
  "groupIds": [],
  "containerId": null,
  "originalText": "← 返回总览图",
  "autoResize": true,
  "lineHeight": 1.25,
  "strokeStyle": "solid",
  "frameId": null,
  "roundness": null
}
```

## 标签嵌入格式

在知识点节点的文字中嵌入标签，格式为 `[标签名]`：

```
5.1 软件架构概念 [高频][综合知识]
```

标签列表（可根据领域自定义）：
- 重要程度：`[高频]` `[中频]` `[低频]`
- 技术领域：`[云原生]` `[微服务]` `[大数据]` `[安全]` `[嵌入式]` `[通信]`
- 考试科目：`[综合知识]` `[案例分析]` `[论文写作]`

**自定义标签示例**：
- 编程学习：`[语法]` `[库函数]` `[设计模式]` `[性能优化]`
- 机器学习：`[监督学习]` `[无监督学习]` `[深度学习]` `[强化学习]`
- 项目管理：`[需求分析]` `[风险管理]` `[质量保证]` `[团队协作]`

## 节点 ID 命名规范

- 一级节点：`chapter-{N}`（如 `chapter-5`）
- 二级节点：`section-{N}-{M}`（如 `section-5-1`）
- 三级节点：`concept-{N}-{M}-{K}`（如 `concept-5-1-1`）
- 文字：`text-{对应节点ID}`（如 `text-chapter-5`）
- 箭头：`arrow-{序号}`（如 `arrow-1`）
- 返回链接：`back-link`

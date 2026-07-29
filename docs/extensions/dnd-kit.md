---
key: dnd-kit
title: DndKit 拖拽排序
category: extensions
order: 60
icon: DragOutlined
components: [DragDropProvider, Draggable, Droppable, Sortable, DragOverlay]
---

<!-- locale:zh-cn -->
基于 `@dnd-kit/react` 的 Dash 拖拽组件。

## 何时使用

适用于拖放目标、可排序列表和拖动浮层等交互。

原始浏览器事件、DOM 引用和 DndKit 管理器不会传递给 Dash。`DragDropProvider` 会将必要的拖拽生命周期转换为 JSON 安全的 `dragEvent`，并通过 `activeId`、`overId` 和计数属性支持 Dash 回调。React Hooks 依赖组件渲染生命周期，因此不作为独立 Dash 组件导出；`Draggable`、`Droppable` 和 `Sortable` 分别封装对应 Hook。
<!-- /locale -->

<!-- locale:en-us -->
Dash drag-and-drop components powered by `@dnd-kit/react`.

## When to use

Use them for drop targets, sortable lists, drag overlays, and similar interactions.

Raw browser events, DOM references, and the DndKit manager are not transferred to Dash. `DragDropProvider` converts the required lifecycle data into the JSON-safe `dragEvent` property and exposes `activeId`, `overId`, and counters for Dash callbacks. React Hooks depend on the component render lifecycle and are therefore not exported as standalone Dash components; `Draggable`, `Droppable`, and `Sortable` wrap the corresponding Hooks.
<!-- /locale -->

<!-- demo:dnd-kit-basic -->

<!-- demo:dnd-kit-sortable -->

## API

<!-- api:DragDropProvider -->

<!-- api:Draggable -->

<!-- api:Droppable -->

<!-- api:Sortable -->

<!-- api:DragOverlay -->

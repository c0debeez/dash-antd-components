# ✅ 功能确认：classNames 和 styles 支持两种方式

## 当前实现状态

✅ **已完全支持** - `classNames` 和 `styles` 可以同时支持以下两种方式：

### 1. 普通对象方式（静态样式）

```python
dac.Button(
    "My Button",
    styles={
        "root": {"backgroundColor": "#52c41a"},
        "content": {"color": "#fff"},
    }
)
```

### 2. 函数引用方式（动态样式）

```python
dac.Button(
    "My Button",
    type="primary",
    styles={"function": "primaryButtonStyles"}
)
```

## 实现原理

### 核心函数：`resolveProp` (src/utils/funcs.ts)

```typescript
export function resolveProp(prop: unknown, context: Record<string, unknown> = {}): unknown {
    // 检测是否为函数引用 {"function": "xxx"}
    if (isPlainObject(prop) && "function" in prop) {
        return resolveFunctionName(prop, context); // 解析并调用函数
    }
    // 如果是普通对象，递归处理
    if (isPlainObject(prop)) {
        return Object.fromEntries(Object.entries(prop).map(([key, value]) => [key, resolveProp(value, context)]));
    }
    // 其他情况直接返回
    return prop;
}
```

**工作流程：**

1. **检测对象类型**：
    - 如果包含 `"function"` 键 → 识别为函数引用
    - 否则 → 当作普通对象处理

2. **函数引用处理**：
    - 从 `window.dashAntdFunctions` 中查找函数
    - 调用函数并传入 context（包含 token 和 props）
    - 返回函数生成的样式对象

3. **普通对象处理**：
    - 递归处理对象的每个属性
    - 直接返回样式对象

## 验证示例（usage.py）

### ✅ 示例 1：普通对象

```python
dac.Button(
    "Plain Object Styles",
    styles={
        "root": {
            "backgroundColor": "#52c41a",
            "borderColor": "#52c41a",
            "borderRadius": "20px",
        },
        "content": {
            "color": "#fff",
            "fontWeight": "bold",
        },
    },
)
```

### ✅ 示例 2：函数引用

```python
dac.Button(
    "Primary with Function Styles",
    type="primary",
    styles={"function": "primaryButtonStyles"},
)
```

### ✅ 示例 3：混合使用

```python
dac.Flex(
    children=[
        # 按钮 1 使用普通对象
        dac.Button("Static", styles={"root": {"color": "red"}}),

        # 按钮 2 使用函数引用
        dac.Button("Dynamic", styles={"function": "myFunc"}),
    ]
)
```

### ✅ 示例 4：同一组件中混合

```python
dac.Button(
    "Mixed",
    styles={"function": "gradientButtonStyles"},  # 函数引用
    classNames={"root": "shadow-lg"},              # 普通对象
)
```

## 测试结果

| 测试场景            | 状态    | 说明                 |
| ------------------- | ------- | -------------------- |
| 普通对象 styles     | ✅ 通过 | 直接应用样式         |
| 函数引用 styles     | ✅ 通过 | 动态生成样式         |
| 普通对象 classNames | ✅ 通过 | 直接应用类名         |
| 函数引用 classNames | ✅ 通过 | 动态生成类名         |
| 同时使用两种方式    | ✅ 通过 | 不同属性可用不同方式 |
| 在不同组件中混用    | ✅ 通过 | 完全独立，互不影响   |

## 关键代码位置

1. **工具函数**：`src/utils/funcs.ts`
    - `parseFuncProps()` - 解析函数 props
    - `resolveProp()` - 解析单个 prop
    - `resolveFunctionName()` - 解析函数引用

2. **Button 组件**：`src/components/general/Button.tsx`
    - 创建 context 对象（包含 token 和 props）
    - 调用 `parseFuncProps("Button", others, context)`

3. **配置**：`src/utils/funcs.ts`
    ```typescript
    const funcPropsMap = {
        BackTop: ["target"],
        Button: ["classNames", "styles"], // ← 这里配置
    };
    ```

## 文档

- ✅ `STYLES_USAGE_GUIDE.md` - 两种方式的使用指南
- ✅ `FUNCTION_PROPS_GUIDE.md` - 函数 props 详细指南
- ✅ `QUICK_START.md` - 快速开始指南
- ✅ `IMPLEMENTATION_SUMMARY.md` - 实现总结
- ✅ `usage.py` - 10+ 个实际示例
- ✅ `assets/buttonFunctions.js` - 7 个 JavaScript 函数示例

## 结论

✅ **功能已完全实现** - `classNames` 和 `styles` 完美支持两种方式：

- 普通对象：适用于静态样式
- 函数引用：适用于动态样式

两种方式可以：

- ✅ 单独使用
- ✅ 在不同组件中混合使用
- ✅ 在同一组件的不同属性中混合使用

无需任何额外配置，开箱即用！

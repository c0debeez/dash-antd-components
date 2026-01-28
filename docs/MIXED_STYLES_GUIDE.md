# 混合使用：函数引用 + 额外样式

## 功能说明

现在支持在使用函数引用的同时，添加额外的样式属性。这些额外的样式会与函数返回的样式进行**深度合并**。

## 使用方式

### 基本语法

```python
dac.Button(
    "My Button",
    styles={
        "function": "functionName",  # 函数引用
        "root": {...},               # 额外的 root 样式
        "content": {...},            # 额外的 content 样式
    }
)
```

### 合并规则

1. **函数优先**：首先调用函数获取基础样式
2. **深度合并**：额外的样式会深度合并到函数返回的样式中
3. **覆盖规则**：相同的属性，额外样式会覆盖函数返回的样式

## 示例

### 示例 1：添加额外的 content 样式

```python
dac.Button(
    "Gradient + Bold",
    type="primary",
    styles={
        "function": "gradientButtonStyles",
        "content": {"fontWeight": "bold"}
    }
)
```

**效果：**
- 函数返回渐变背景样式
- 额外添加 `fontWeight: "bold"` 到 content

### 示例 2：覆盖 root 样式

```python
dac.Button(
    "Primary + Rounded",
    type="primary",
    styles={
        "function": "primaryButtonStyles",
        "root": {
            "borderRadius": "20px",
            "padding": "10px 20px"
        }
    }
)
```

**效果：**
- 函数返回 primary 按钮的基础样式
- 覆盖 `borderRadius` 和 `padding`

### 示例 3：同时覆盖多个部分

```python
dac.Button(
    "Danger + Custom",
    danger=True,
    styles={
        "function": "dangerButtonStyles",
        "root": {"borderRadius": "8px"},
        "content": {
            "fontSize": "16px",
            "fontWeight": "600"
        }
    }
)
```

**效果：**
- 函数返回 danger 按钮的基础样式
- 覆盖 root 的 `borderRadius`
- 覆盖 content 的 `fontSize` 和 `fontWeight`

## 工作原理

### 1. 函数返回基础样式

```javascript
dacfuncs.gradientButtonStyles = function(context) {
    return {
        root: {
            background: 'linear-gradient(...)',
            border: 'none',
        },
        content: {
            color: '#fff',
        },
    };
};
```

### 2. Python 中添加额外样式

```python
styles={
    "function": "gradientButtonStyles",
    "content": {"fontWeight": "bold"}
}
```

### 3. 深度合并结果

```javascript
{
    root: {
        background: 'linear-gradient(...)',  // 来自函数
        border: 'none',                      // 来自函数
    },
    content: {
        color: '#fff',                       // 来自函数
        fontWeight: 'bold',                  // 来自额外样式
    },
}
```

## 深度合并示例

### 场景：部分覆盖

```python
# 函数返回
{
    "root": {
        "backgroundColor": "#1677ff",
        "borderColor": "#1677ff",
        "padding": "8px 16px"
    }
}

# 额外样式
{
    "root": {
        "borderRadius": "20px",
        "padding": "10px 20px"
    }
}

# 合并结果
{
    "root": {
        "backgroundColor": "#1677ff",  # 保留
        "borderColor": "#1677ff",      # 保留
        "borderRadius": "20px",        # 新增
        "padding": "10px 20px"         # 覆盖
    }
}
```

## 实现细节

### TypeScript 实现

```typescript
function resolveFunctionName(prop: Record<string, unknown>, context: Record<string, unknown> = {}): unknown {
    // 1. 调用函数获取基础样式
    const result = functionName(context);

    // 2. 提取额外属性（排除 'function' 和 'options'）
    const additionalProps = Object.keys(prop)
        .filter(key => key !== 'function' && key !== 'options')
        .reduce((acc, key) => {
            acc[key] = prop[key];
            return acc;
        }, {});

    // 3. 深度合并
    if (isPlainObject(result) && Object.keys(additionalProps).length > 0) {
        return deepMerge(result, additionalProps);
    }

    return result;
}

function deepMerge(target: Record<string, unknown>, source: Record<string, unknown>): Record<string, unknown> {
    const result = { ...target };

    for (const key in source) {
        if (isPlainObject(source[key]) && isPlainObject(result[key])) {
            // 递归合并嵌套对象
            result[key] = deepMerge(result[key], source[key]);
        } else {
            // 直接覆盖
            result[key] = source[key];
        }
    }

    return result;
}
```

## 使用场景

### 1. 微调函数样式

当函数提供了大部分样式，只需要微调某些属性：

```python
styles={
    "function": "primaryButtonStyles",
    "root": {"borderRadius": "20px"}  # 只改圆角
}
```

### 2. 添加动画效果

在函数样式基础上添加过渡效果：

```python
styles={
    "function": "gradientButtonStyles",
    "root": {"transition": "all 0.5s ease"}
}
```

### 3. 响应式调整

根据不同场景调整字体大小：

```python
styles={
    "function": "dynamicButtonStyles",
    "content": {"fontSize": "18px"}  # 移动端放大字体
}
```

## 注意事项

1. ✅ **深度合并**：嵌套对象会递归合并，不会完全替换
2. ✅ **覆盖优先**：额外样式优先级高于函数返回的样式
3. ✅ **类型安全**：TypeScript 会检查样式对象的类型
4. ⚠️ **谨慎覆盖**：避免覆盖函数的核心样式，可能导致不一致

## 完整示例

查看 `usage.py` 中的以下示例：

- Example 10: 函数 + 额外 content 样式
- Example 11: 函数 + root 覆盖
- Example 12: 函数 + 多个覆盖

运行 `python usage.py` 查看效果！
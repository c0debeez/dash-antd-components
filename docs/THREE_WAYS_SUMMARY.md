# 🎉 功能完成：三种样式使用方式

## ✅ 实现的功能

Button 组件的 `classNames` 和 `styles` 现在支持三种使用方式：

### 1️⃣ 普通对象（静态样式）

```python
dac.Button(
    "Static Styles",
    styles={
        "root": {"backgroundColor": "#52c41a"},
        "content": {"color": "#fff"},
    }
)
```

### 2️⃣ 函数引用（动态样式）

```python
dac.Button(
    "Dynamic Styles",
    type="primary",
    styles={"function": "primaryButtonStyles"}
)
```

### 3️⃣ 混合方式（函数 + 额外样式）⭐ 新增

```python
dac.Button(
    "Mixed Styles",
    type="primary",
    styles={
        "function": "gradientButtonStyles",
        "content": {"fontWeight": "bold"}  # 额外样式
    }
)
```

## 🔥 混合方式的优势

### 场景 1：微调函数样式

函数提供基础样式，只需微调某些属性：

```python
styles={
    "function": "primaryButtonStyles",
    "root": {"borderRadius": "20px"}  # 只改圆角
}
```

### 场景 2：添加响应式调整

```python
styles={
    "function": "dynamicButtonStyles",
    "content": {"fontSize": "18px"}  # 移动端放大字体
}
```

### 场景 3：覆盖多个属性

```python
styles={
    "function": "dangerButtonStyles",
    "root": {"borderRadius": "8px"},
    "content": {"fontSize": "16px", "fontWeight": "600"}
}
```

## 🔧 实现原理

### 深度合并算法

```typescript
function deepMerge(target, source) {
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

### 合并示例

**函数返回：**
```javascript
{
    root: {
        backgroundColor: "#1677ff",
        borderColor: "#1677ff",
        padding: "8px 16px"
    },
    content: {
        color: "#fff"
    }
}
```

**额外样式：**
```python
{
    "root": {"borderRadius": "20px", "padding": "10px 20px"},
    "content": {"fontWeight": "bold"}
}
```

**合并结果：**
```javascript
{
    root: {
        backgroundColor: "#1677ff",  // 保留
        borderColor: "#1677ff",      // 保留
        borderRadius: "20px",        // 新增
        padding: "10px 20px"         // 覆盖
    },
    content: {
        color: "#fff",               // 保留
        fontWeight: "bold"           // 新增
    }
}
```

## 📝 使用示例

### 示例 1：渐变按钮 + 粗体文字

```python
dac.Button(
    "Gradient Bold",
    type="primary",
    styles={
        "function": "gradientButtonStyles",
        "content": {"fontWeight": "bold"}
    }
)
```

### 示例 2：Primary 按钮 + 圆角

```python
dac.Button(
    "Primary Rounded",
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

### 示例 3：Danger 按钮 + 多重覆盖

```python
dac.Button(
    "Danger Custom",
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

## 🧪 测试

在 `usage.py` 中已添加以下测试用例：

- ✅ Example 10: 函数 + 额外 content 样式
- ✅ Example 11: 函数 + root 覆盖
- ✅ Example 12: 函数 + 多个覆盖

运行测试：

```bash
npm run build
python usage.py
```

访问 http://localhost:5000，查看 "Mixed Usage Examples" 部分！

## 📚 相关文档

- `MIXED_STYLES_GUIDE.md` - 混合样式详细指南
- `FINAL_SUMMARY.md` - 完整功能总结
- `FUNCTION_PROPS_GUIDE.md` - 函数 props 指南
- `STYLES_USAGE_GUIDE.md` - 样式使用指南

## ✨ 总结

| 功能 | 状态 | 说明 |
|------|------|------|
| 普通对象 | ✅ | 静态样式 |
| 函数引用 | ✅ | 动态样式，基于 token 和 props |
| 混合方式 | ✅ | 函数 + 额外样式，深度合并 |
| 深度合并 | ✅ | 嵌套对象递归合并 |
| 覆盖规则 | ✅ | 额外样式优先级更高 |

**状态：🎉 全部完成，功能强大，灵活易用！**
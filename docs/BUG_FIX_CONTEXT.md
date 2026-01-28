# 🔧 Bug 修复：Context 传递问题

## 问题描述

在实现函数 props 功能时，遇到了以下错误：

```
TypeError: Cannot read properties of undefined (reading 'colorPrimary')
```

## 根本原因

在 `src/utils/funcs.ts` 的 `resolveFunctionName` 函数中，原来的实现返回了一个**包装函数**：

```typescript
// 错误的实现
return (...args: unknown[]) => functionName(...args, options, context);
```

这导致：
1. 返回的是一个函数，而不是样式对象
2. `context` 作为最后一个参数传递，但 JavaScript 函数没有被调用
3. Ant Design 的 `styles` 属性期望的是对象，不是函数

## 解决方案

修改 `resolveFunctionName` 函数，对于有 context 的情况（如 styles 和 classNames），**立即调用**函数并返回结果：

```typescript
// 修复后的实现
if (isFunction(functionName)) {
    // For styles and classNames, we need to call the function immediately with context
    // and return the result, not a wrapper function
    if (context && Object.keys(context).length > 0) {
        return functionName(context);  // 立即调用，返回对象
    }
    // For other cases (like BackTop target), return a wrapper function
    return (...args: unknown[]) => functionName(...args, options, context);
}
```

## 修改的文件

### 1. `src/utils/funcs.ts`
- 修改 `resolveFunctionName` 函数
- 添加条件判断：如果有 context，立即调用函数
- 否则返回包装函数（用于其他场景如 BackTop）

### 2. `assets/buttonFunctions.js`
- 修复 `gradientButtonStyles` - 添加 context 参数
- 修复 `roundedClassNames` - 添加 context 参数
- 确保所有函数都接收 context 参数

### 3. `src/components/general/Button.tsx`
- 移除调试 console.log
- 保持 context 创建逻辑不变

## 工作流程

### 修复前
```
Python: styles={"function": "myFunc"}
  ↓
resolveFunctionName 返回: (...args) => myFunc(...args, options, context)
  ↓
Ant Design 收到: 一个函数（错误！）
  ↓
错误：期望对象，收到函数
```

### 修复后
```
Python: styles={"function": "myFunc"}
  ↓
resolveFunctionName 立即调用: myFunc(context)
  ↓
返回: {root: {...}, content: {...}}
  ↓
Ant Design 收到: 样式对象（正确！）
  ↓
成功应用样式
```

## 验证

修复后，以下代码应该正常工作：

```python
dac.Button(
    "My Button",
    type="primary",
    styles={"function": "primaryButtonStyles"}
)
```

JavaScript 函数会收到完整的 context：

```javascript
dacfuncs.primaryButtonStyles = function(context) {
    const { token, props } = context;
    // token.colorPrimary 现在可以正常访问
    return {
        root: {
            backgroundColor: token.colorPrimary,
        },
        content: {
            color: '#fff',
        },
    };
};
```

## 测试步骤

1. 构建项目：`npm run build`
2. 运行应用：`python usage.py`
3. 访问 http://localhost:5000
4. 检查 "Function Props Examples" 部分
5. 确认没有 console 错误
6. 确认按钮样式正确应用

## 关键点

✅ **立即调用** - 对于 styles/classNames，立即调用函数返回对象
✅ **Context 传递** - 完整的 token 和 props 都正确传递
✅ **向后兼容** - 其他场景（如 BackTop target）仍然返回包装函数
✅ **类型安全** - TypeScript 类型检查通过
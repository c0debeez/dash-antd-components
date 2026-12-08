# Dash 与 Ant Design React 示例对齐审查

下文的逐页差异是修复前的审查快照；本轮实施与保留差异记录在[修复后复核](#修复后复核)。

审查日：2026-12-08。Dash 基线：`9575beb` 加当前工作树（包含尚未提交的 Dropdown“划词操作”）。React 基线：项目安装的 [Ant Design 6.7.3](https://github.com/ant-design/ant-design/releases/tag/6.7.3)；分别读取 [官网组件总览](https://ant.design/components/overview-cn/) 和各组件的 `-cn.md`，并与该 tag 的 `components/<slug>/index.zh-CN.md` 交叉核对。

## 结论和统计

**没有完全对齐。** 60 个共有组件页中，13 页示例数量相同，47 页不同。共有页面的 Dash 示例净多 33 个，但独立 Dash 示例、拆分卡片和实现差异会抵消缺项，所以数量差不是缺失数。

| 分类 | Dash 页数 / 可对比页数 | React 示例（共有页） | Dash 示例（共有页 / 全部） | 数量相同 |
| --- | ---: | ---: | ---: | ---: |
| 导航 | 7 / 7 | 86 | 93 / 93 | 1 |
| 数据录入 | 18 / 18 | 284 | 293 / 293 | 2 |
| 数据展示 | 20 / 20 | 223 | 240 / 240 | 5 |
| 反馈 | 11 / 11 | 119 | 112 / 112 | 5 |
| 其他 | 6 / 4 | 19 | 26 / 30 | 0 |
| **合计** | **62 / 60** | **731** | **764 / 768** | **13** |

- React 主表按官网 Markdown 的“代码演示”区计数，不含标记为 `debug` 的隐藏项、Semantic DOM 结构图和 API/FAQ 内联代码。[Breadcrumb 网页](https://ant.design/components/breadcrumb-cn/#breadcrumb-demo-debug-routes)可见的旧路由演示（Debug Routes，`iframe`）不在 Markdown 导出中；按官网网页/发布标签口径，该页为 8/8、导航为 87 个、总计为 732 个，有 14 个共有页数量相同。
- Dash 按 Markdown 中真正挂载的 `demo` 卡片计，加上标为 Dash 的扩展示例；不计仅注册但未挂载的 DemoSpec。独立子组件若共用文档页（如 DateRangePicker、DirectoryTree），归入母页，不重复计。
- 768 张卡片中有 50 张标为 Dash（依次为 7、16、16、7、4 张）；这是文档标签，不是“无官方对应”或“已对齐”的判据。
- 上游另有已废弃的 [List](https://ant.design/components/list-cn/)（13 个公开示例；Dash 无原页，Listy 另行比较）、以及 [Util](https://ant.design/components/_util-cn/)（React/TypeScript 类型工具，不是可渲染组件）。Dash 额外的 HappyProvider、StyleProvider 不按 React 缺项计算。
- “源码差异”指参数、状态流、数据源、时序或渲染结构已经不同；“浏览器”只表示完成列出的场景抽查。两端不是逐个示例做全状态 UI/像素对比；未观察到差异不能认定等价。这份报告不外推到已发布的 [Dash 0.1.4](https://github.com/c0debeez/dash-antd-components/releases/tag/v0.1.4) wheel。

## 建议修复顺序

1. **先修已经复现的错误行为：**Menu 自定义弹层空白、Tabs 加号只能新增一次、Message 顺序通知提前且重复、Modal 一直在加载、Drawer 页脚按钮关闭无效、Affix 主滚动不触发、Badge 数值和红点互相干扰。
2. **再补数量相同但缺核心场景的页面：**Table 一键展开、Tree 深层定位、Tooltip 重新对齐、Transfer 表格/树穿梭、Popconfirm 贴边和 Promise 关闭；补回 Select 新增选项、搜索用户的远程状态和 Tabs 折叠菜单搜索。
3. **最后决定哪些 React 专属例子有必要提供 Dash 等价写法：**如 JSX 列、Hooks 读取上下文、静态反馈配置和旧路由 API。已弃用的 List、调试项和有意增加的 Dash 状态示例单列，不为凑齐卡片数移除或回填。

## 逐页计数

### 导航

| 组件页 | React | Dash | 数量差（Dash − React） |
| --- | ---: | ---: | ---: |
| [anchor](https://ant.design/components/anchor-cn.md) | 9 | [10](src/resources/markdown/navigation/anchor.md) | +1 |
| [breadcrumb](https://ant.design/components/breadcrumb-cn.md) | 7 | [8](src/resources/markdown/navigation/breadcrumb.md) | +1 |
| [dropdown](https://ant.design/components/dropdown-cn.md) | 17 | [17](src/resources/markdown/navigation/dropdown.md) | 0 |
| [menu](https://ant.design/components/menu-cn.md) | 11 | [12](src/resources/markdown/navigation/menu.md) | +1 |
| [pagination](https://ant.design/components/pagination-cn.md) | 13 | [14](src/resources/markdown/navigation/pagination.md) | +1 |
| [steps](https://ant.design/components/steps-cn.md) | 13 | [15](src/resources/markdown/navigation/steps.md) | +2 |
| [tabs](https://ant.design/components/tabs-cn.md) | 16 | [17](src/resources/markdown/navigation/tabs.md) | +1 |

### 数据录入

| 组件页 | React | Dash | 数量差（Dash − React） |
| --- | ---: | ---: | ---: |
| [auto-complete](https://ant.design/components/auto-complete-cn.md) | 10 | [11](src/resources/markdown/data-entry/auto-complete.md) | +1 |
| [cascader](https://ant.design/components/cascader-cn.md) | 20 | [21](src/resources/markdown/data-entry/cascader.md) | +1 |
| [checkbox](https://ant.design/components/checkbox-cn.md) | 7 | [8](src/resources/markdown/data-entry/checkbox.md) | +1 |
| [color-picker](https://ant.design/components/color-picker-cn.md) | 14 | [15](src/resources/markdown/data-entry/color-picker.md) | +1 |
| [date-picker](https://ant.design/components/date-picker-cn.md) | 25 | [22](src/resources/markdown/data-entry/date-picker.md) | -3 |
| [form](https://ant.design/components/form-cn.md) | 37 | [39](src/resources/markdown/data-entry/form.md) | +2 |
| [input-number](https://ant.design/components/input-number-cn.md) | 15 | [16](src/resources/markdown/data-entry/input-number.md) | +1 |
| [input](https://ant.design/components/input-cn.md) | 18 | [19](src/resources/markdown/data-entry/input.md) | +1 |
| [mentions](https://ant.design/components/mentions-cn.md) | 13 | [14](src/resources/markdown/data-entry/mentions.md) | +1 |
| [radio](https://ant.design/components/radio-cn.md) | 11 | [12](src/resources/markdown/data-entry/radio.md) | +1 |
| [rate](https://ant.design/components/rate-cn.md) | 8 | [9](src/resources/markdown/data-entry/rate.md) | +1 |
| [select](https://ant.design/components/select-cn.md) | 27 | [28](src/resources/markdown/data-entry/select.md) | +1 |
| [slider](https://ant.design/components/slider-cn.md) | 14 | [14](src/resources/markdown/data-entry/slider.md) | 0 |
| [switch](https://ant.design/components/switch-cn.md) | 6 | [7](src/resources/markdown/data-entry/switch.md) | +1 |
| [time-picker](https://ant.design/components/time-picker-cn.md) | 15 | [17](src/resources/markdown/data-entry/time-picker.md) | +2 |
| [transfer](https://ant.design/components/transfer-cn.md) | 11 | [11](src/resources/markdown/data-entry/transfer.md) | 0 |
| [tree-select](https://ant.design/components/tree-select-cn.md) | 12 | [13](src/resources/markdown/data-entry/tree-select.md) | +1 |
| [upload](https://ant.design/components/upload-cn.md) | 21 | [17](src/resources/markdown/data-entry/upload.md) | -4 |

### 数据展示

| 组件页 | React | Dash | 数量差（Dash − React） |
| --- | ---: | ---: | ---: |
| [avatar](https://ant.design/components/avatar-cn.md) | 7 | [8](src/resources/markdown/data-display/avatar.md) | +1 |
| [badge](https://ant.design/components/badge-cn.md) | 12 | [13](src/resources/markdown/data-display/badge.md) | +1 |
| [calendar](https://ant.design/components/calendar-cn.md) | 9 | [10](src/resources/markdown/data-display/calendar.md) | +1 |
| [card](https://ant.design/components/card-cn.md) | 11 | [12](src/resources/markdown/data-display/card.md) | +1 |
| [carousel](https://ant.design/components/carousel-cn.md) | 6 | [7](src/resources/markdown/data-display/carousel.md) | +1 |
| [collapse](https://ant.design/components/collapse-cn.md) | 12 | [12](src/resources/markdown/data-display/collapse.md) | 0 |
| [descriptions](https://ant.design/components/descriptions-cn.md) | 8 | [11](src/resources/markdown/data-display/descriptions.md) | +3 |
| [empty](https://ant.design/components/empty-cn.md) | 6 | [7](src/resources/markdown/data-display/empty.md) | +1 |
| [image](https://ant.design/components/image-cn.md) | 12 | [10](src/resources/markdown/data-display/image.md) | -2 |
| [listy](https://ant.design/components/listy-cn.md) | 8 | [9](src/resources/markdown/data-display/listy.md) | +1 |
| [popover](https://ant.design/components/popover-cn.md) | 8 | [8](src/resources/markdown/data-display/popover.md) | 0 |
| [qr-code](https://ant.design/components/qr-code-cn.md) | 11 | [12](src/resources/markdown/data-display/qr-code.md) | +1 |
| [segmented](https://ant.design/components/segmented-cn.md) | 13 | [14](src/resources/markdown/data-display/segmented.md) | +1 |
| [statistic](https://ant.design/components/statistic-cn.md) | 6 | [9](src/resources/markdown/data-display/statistic.md) | +3 |
| [table](https://ant.design/components/table-cn.md) | 43 | [43](src/resources/markdown/data-display/table.md) | 0 |
| [tag](https://ant.design/components/tag-cn.md) | 9 | [11](src/resources/markdown/data-display/tag.md) | +2 |
| [timeline](https://ant.design/components/timeline-cn.md) | 11 | [12](src/resources/markdown/data-display/timeline.md) | +1 |
| [tooltip](https://ant.design/components/tooltip-cn.md) | 10 | [10](src/resources/markdown/data-display/tooltip.md) | 0 |
| [tour](https://ant.design/components/tour-cn.md) | 8 | [9](src/resources/markdown/data-display/tour.md) | +1 |
| [tree](https://ant.design/components/tree-cn.md) | 13 | [13](src/resources/markdown/data-display/tree.md) | 0 |

### 反馈

| 组件页 | React | Dash | 数量差（Dash − React） |
| --- | ---: | ---: | ---: |
| [alert](https://ant.design/components/alert-cn.md) | 13 | [12](src/resources/markdown/feedback/alert.md) | -1 |
| [drawer](https://ant.design/components/drawer-cn.md) | 13 | [14](src/resources/markdown/feedback/drawer.md) | +1 |
| [message](https://ant.design/components/message-cn.md) | 9 | [9](src/resources/markdown/feedback/message.md) | 0 |
| [modal](https://ant.design/components/modal-cn.md) | 17 | [10](src/resources/markdown/feedback/modal.md) | -7 |
| [notification](https://ant.design/components/notification-cn.md) | 12 | [10](src/resources/markdown/feedback/notification.md) | -2 |
| [popconfirm](https://ant.design/components/popconfirm-cn.md) | 9 | [9](src/resources/markdown/feedback/popconfirm.md) | 0 |
| [progress](https://ant.design/components/progress-cn.md) | 16 | [16](src/resources/markdown/feedback/progress.md) | 0 |
| [result](https://ant.design/components/result-cn.md) | 9 | [9](src/resources/markdown/feedback/result.md) | 0 |
| [skeleton](https://ant.design/components/skeleton-cn.md) | 7 | [7](src/resources/markdown/feedback/skeleton.md) | 0 |
| [spin](https://ant.design/components/spin-cn.md) | 9 | [10](src/resources/markdown/feedback/spin.md) | +1 |
| [watermark](https://ant.design/components/watermark-cn.md) | 5 | [6](src/resources/markdown/feedback/watermark.md) | +1 |

### 其他

| 组件页 | React | Dash | 数量差（Dash − React） |
| --- | ---: | ---: | ---: |
| [affix](https://ant.design/components/affix-cn.md) | 3 | [4](src/resources/markdown/other/affix.md) | +1 |
| [app](https://ant.design/components/app-cn.md) | 2 | [5](src/resources/markdown/other/app.md) | +3 |
| [border-beam](https://ant.design/components/border-beam-cn.md) | 8 | [9](src/resources/markdown/other/border-beam.md) | +1 |
| [config-provider](https://ant.design/components/config-provider-cn.md) | 6 | [8](src/resources/markdown/other/config-provider.md) | +2 |
| happy-provider | 不适用 | [2](src/resources/markdown/other/happy-provider.md) | 不适用 |
| style-provider | 不适用 | [2](src/resources/markdown/other/style-provider.md) | 不适用 |

## 逐页差异

以下区分缺项、合并、Dash 扩展及实际行为差异。未标“浏览器”的偏差以两侧示例源码为证。

### 导航

| 组件 | 差异 |
| --- | --- |
| [Anchor](src/layouts/navigation/anchor/layout.py#L351) | 无公开缺项。加了哈希导航示例，浏览器验证深链接、历史替换与返回。两个官方事件示例改为页面回显；偏移改为滚动容器内固定 154px，不再测量顶栏。 |
| [Breadcrumb](src/layouts/navigation/breadcrumb/layout.py#L176) | 缺官网网页的旧 API 路由示例（Markdown 没导出）；增加点击项和次数回显。带参数示例另外指定导航目标；语义样式从按条目数计算改为静态配置。 |
| [Dropdown](src/layouts/navigation/dropdown/layout.py#L512) | 17/17，工作树的划词操作已覆盖。**浏览器：**“菜单隐藏方式”仍写“鼠标移入”，但只能点击触发，React 是 hover；前两项保持打开、第三项关闭仍正常。可选菜单没有 React 的默认第 3 项；组合按钮少了官方点击提示。 |
| [Menu](src/layouts/navigation/menu/layout.py#L150) | 增加选中与展开状态回显。**浏览器：**自定义弹出框打开后只剩标题，两列子项为空；[封装](../src/components/fragments/Menu.tsx#L86)没把官方用于渲染子项的第二个参数传给回调。 |
| [Pagination](src/layouts/navigation/pagination/layout.py#L254) | 增加状态回显与持久化。**浏览器：**每页数量仅可选预设值；React 定制示例用数字框接收任意正整数。 |
| [Steps](src/layouts/navigation/steps/layout.py#L499) | 无公开缺项；增加状态回显，并把上游隐藏的自定义点状示例改为公开项。**浏览器：**点位使用 Tooltip 而非上游 Popover。 |
| [Tabs](src/layouts/navigation/tabs/layout.py#L659) | 增加状态回显；图标例缺第三个裸 SVG。**浏览器：**自定义折叠菜单缺输入、筛选和无结果态；内置 `+` 连续点击只新增一次（3 → 4 → 4），外置新增按钮可用。[回调](src/callbacks/navigation/tabs.py#L16)会对每次相同编辑动作生成固定 key。 |

### 数据录入

共 16 个上游场景没有独立卡片，其中 2 项在 Upload 以缩水形式合并。16 页额外加了 Dash 状态卡；下表的“状态”指此类回调回显，不等同于新增上游用例。

| 组件 | 差异 |
| --- | --- |
| [AutoComplete](src/layouts/data_entry/auto_complete/layout.py) | 无缺卡；新增状态；基本卡额外放一个受控输入。 |
| [Cascader](src/layouts/data_entry/cascader/layout.py#L453) | 无缺卡；新增状态。Panel 少了官方空面板。**浏览器：**开关未选时显示“禁用”但面板可用，选中后反而禁用。 |
| [Checkbox](src/layouts/data_entry/checkbox/layout.py) | 无缺卡；新增状态。全选、半选及组联动均有；语义类名随勾选变化。 |
| [ColorPicker](src/layouts/data_entry/color_picker/layout.py) | 无缺卡；新增状态。实时与完成后更新都有，横向面板使用固定预设，主题主色改变不会重新生成预设色阶。 |
| [DatePicker](src/layouts/data_entry/date_picker/layout.py#L383) | 缺定制单元格、定制面板、外部面板、佛历格式、前后缀。增加状态、国际化；**浏览器：**中英文周格式正确切换，但不替代佛历。 |
| [Form](src/layouts/data_entry/form/layout.py#L495) | 缺仅校验、上层存储表单数据、自行处理表单数据。另有组合校验、提示模板、数据转换、校验状态、回调控制校验；实时数值校验、`validateOnly` 和上层 `fields` 双向同步不能由新增卡替代。**浏览器：**错误凭据回写提示有效。 |
| [Input](src/callbacks/data_entry/input.py#L55) | 无缺卡；新增状态。数字提示改成原生数值输入和浮点格式化，没有官方组合的文本正则过滤、失焦清理、`Intl.NumberFormat`。 |
| [InputNumber](src/layouts/data_entry/input_number/layout.py#L132) | 缺带移除图标（普通、带单位和 spinner 三种组合）；新增状态、定制增减按钮。 |
| [Mentions](src/callbacks/data_entry/mentions.py#L33) | 无缺卡；新增状态。**浏览器：**异步建议可出现；Dash 延时过滤四个固定账号，官方实际请求 GitHub 并防抖。 |
| [Radio](src/layouts/data_entry/radio/layout.py) | 无缺卡；新增状态。组、按钮、垂直、整行、共用 `name` 均有对应。 |
| [Rate](src/layouts/data_entry/rate/layout.py) | 无缺卡；新增状态。评分与文案联动保留，缺第二颗星单独使用 Tooltip 对象的组合。 |
| [Select](src/layouts/data_entry/select/layout.py#L261) | 无缺卡；新增状态。**浏览器：**搜索用户仅过滤固定的本地列表，没有远程、防抖、loading 或丢弃旧响应；扩展菜单只有静态页脚，而 [React 镜像站](https://ant-design.antgroup.com/components/select-cn#select-demo-custom-dropdown-menu)可输入并新增选项。 |
| [Slider](src/layouts/data_entry/slider/layout.py#L130) | 14/14，无整卡缺项。事件卡用单滑块回显和持久化，不再演示双滑块的范围事件。 |
| [Switch](src/layouts/data_entry/switch/layout.py) | 无缺卡；新增状态，文字和图标加了 1/0 与图文组合。 |
| [TimePicker](src/layouts/data_entry/time_picker/layout.py#L98) | 无缺卡；新增状态和单值/范围预设。**浏览器：**可选到预设 12:00:00。 |
| [Transfer](src/layouts/data_entry/transfer/layout.py#L127) | 11/11，但缺表格、树穿梭框，由状态、定制全选文案补足数量。分页从 2,000 项双向变为 40 项、每页 5 项，加入搜索和单向移动。 |
| [TreeSelect](src/layouts/data_entry/tree_select/layout.py) | 无缺卡；新增状态。**浏览器：**异步展开可补 3 项，含一个可继续展开的节点；Dash 经服务器回调更新。 |
| [Upload](src/layouts/data_entry/upload/layout.py#L129) | 缺手动上传、上传前转换、阿里云 OSS；照片墙并入图片列表样式，无独立受控照片墙；裁切并入头像，无多图裁切列表。新增状态，预览用固定 SVG，上传走站内只回元数据。**浏览器：**站内 POST 200、头像裁切能打开；未验证裁切后实际上传。 |

### 数据展示

14 个上游场景没有对应卡。以下不计已弃用 List；Listy 单独与其官方页比较。

| 组件 | 差异 |
| --- | --- |
| [Avatar](src/layouts/data_display/avatar/layout.py) | 缺 Group 将 `+N` 溢出项计入总显示上限；额外公开隐藏的图片回退卡，加点击与加载失败回显。 |
| [Badge](src/callbacks/data_display/badge.py#L46) | 无缺卡，额外公开自定义标题。**浏览器：**随机为 37 后点加号变 6，切红点也能重算数字；官方加减作用于当前值，红点独立。 |
| [Calendar](src/layouts/data_display/calendar/layout.py) | 缺农历及节气；新增日期范围、禁用日期和状态。选择日期不再同时展示面板值和选中值。 |
| [Card](src/layouts/data_display/card/layout.py) | 无缺卡，新增页签 key 回显；骨架开关与两张加载卡均保留。 |
| [Carousel](src/layouts/data_display/carousel/layout.py) | 无缺卡，新增指定跳页和前后页索引；保留非循环箭头与自动播放进度条。 |
| [Collapse](src/layouts/data_display/collapse/layout.py) | 12/12，但缺标题内 Ant 图标与第三方裸 SVG 的对齐对照；自定义展开箭头不是同一场景。新增展开状态。 |
| [Descriptions](src/layouts/data_display/descriptions/layout.py) | 无整卡缺项；整行改为 `filled`，不演示最后一项 `span=1` 的对齐警告。增加样式切换、富文本、长文本。 |
| [Empty](src/layouts/data_display/empty/layout.py) | 无缺卡，新增两个字符串别名并排显示，保留全局空态配置。 |
| [Image](src/layouts/data_display/image/layout.py#L50) | 缺自定义预览工具栏及下载、自定义预览内容、弹框内嵌套。渐进加载只有模糊图和 Spin，没有点击生成、递增百分比、完成出图；增加状态，滚轮预览已登记但未挂载。**浏览器：**相册可打开，备用图能加载。 |
| [Listy](src/callbacks/data_display/listy.py#L49) | 缺横向滚动示例，虽然封装有 `scrollWidth`。增加内容字段和简化滚动控制。**浏览器：**能定位第 151 项和回顶，但无分组定位、对齐选择或实时 `scrollTop`。 |
| [Popover](src/layouts/data_display/popover/layout.py) | 8/8，但缺窗口贴边偏移；新增打开状态。触发卡加入右键，源码可见但本轮探针未确认。 |
| [QRCode](src/layouts/data_display/qr_code/layout.py) | 无缺卡，新增刷新事件。**浏览器：**下载只生成 Canvas/PNG；有 SVG 渲染，不等于上游可下载 SVG。 |
| [Segmented](src/layouts/data_display/segmented/layout.py) | 无缺卡，增加状态回显；动态加选项保留。 |
| [Statistic](src/layouts/data_display/statistic/layout.py) | 无缺卡，额外 Formatter、Token、状态。计时卡显示 10 秒完成次数，不复刻官方约 5 秒处的 `onChange` 观察。 |
| [Table](src/layouts/data_display/table/layout.py#L717) | 43/43，但缺表头一键展开当前页；增加状态卡。JSON 嵌套列替代 JSX，远程示例改为 Python 对 100 条合成数据分页、筛选、排序，不走官方外部 HTTP；列拖拽在 drop 时提交。 |
| [Tag](src/layouts/data_display/tag/layout.py) | 缺动态新增/编辑/删除、增删动画、拖排。可选择拆成单项与组两张；新增变体、单项关闭、链接/禁用和状态。**浏览器：**单标签能关，不能替代动态标签管理。 |
| [Timeline](src/layouts/data_display/timeline/layout.py) | 无缺卡，新增顺序和模式状态。**浏览器：**等待节点与其他节点一起反转。 |
| [Tooltip](src/layouts/data_display/tooltip/layout.py) | 10/10，但缺异步布局变动后重新对齐；贴边卡只在容器中展示四个触点，不是可滚动并常开的贴视口场景；新增状态。 |
| [Tour](src/layouts/data_display/tour/layout.py) | 无缺卡，新增步骤、关闭、完成状态。**浏览器：**官方前两步允许跳过，Dash 首步只显示步骤提示，没有跳过按钮。 |
| [Tree](src/layouts/data_display/tree/layout.py) | 13/13，但缺自动展开祖先并滚至深层节点；普通虚拟滚动不等价。新增选中、勾选、展开状态。 |

### 反馈

| 组件 | 差异 |
| --- | --- |
| [Alert](src/layouts/feedback/alert/layout.py#L285) | 缺轮播公告、平滑卸载后二次显示、React 错误边界三项；增加自定义图标、关闭状态回显。无边框示例改为描边和填充对照。 |
| [Drawer](src/layouts/feedback/drawer/layout.py#L598) | 无整卡缺项，增加拖拽状态回显。加载中改为外置开关，不再自动恢复或在抽屉内重载；表单省略 URL、日期范围，预览入口由列表改为单链接。**浏览器：**拖拽起止计数正常，但预设宽度卡的页脚取消和确定未绑定关闭。 |
| [Message](src/layouts/feedback/message/layout.py#L436) | 缺静态方法卡，增加局部 App 配置。Hooks 基本效果换成声明式组件。**浏览器：**代替 Promise 接口的“依次显示”单击后首条还没关，后两条已显示，稍后还重复弹出，未实现逐条完成后触发。见[回调](src/callbacks/feedback/message.py#L161)。 |
| [Modal](src/layouts/feedback/modal/layout.py#L417) | 缺自定义页脚渲染函数、Hooks 读取上下文、国际化、手动更新和移除、自定义位置、可拖拽的自定义渲染、路由切换销毁确认框。静态方法与确认对话框合成五种 ModalConfirm，未展示 Promise 成败和自定义按钮；断点宽度改为 70%，另增状态回显。**浏览器：**“加载中”无加载完成分支，超过 2.4 秒仍停在骨架屏。 |
| [Notification](src/layouts/feedback/notification/layout.py#L412) | 缺 Hooks 读取 Context、静态方法两项。图标和操作合并，进度和自定义进度颜色合并；另有独立销毁及状态回显。阈值固定为 3，不能像官方一样开关或修改。**浏览器：**自定义操作按钮只显示外观，不销毁通知；独立销毁卡和再次点击更新同一条通知正常。最终渐变和悬停暂停未确认。 |
| [Popconfirm](src/layouts/feedback/popconfirm/layout.py#L249) | 9/9，但缺贴边偏移、独立 Promise 异步关闭；由触发方式、状态回显占了两张。受控异步例观察到 loading，未完成最终提示和键盘聚焦断言。 |
| [Progress](src/layouts/feedback/progress/layout.py#L330) | 无缺卡；14px 行内圈改为四种尺寸。**浏览器：**20px 不显示百分比、40/80/120px 显示。步骤增加取整，尺寸卡缩减仪表盘和步骤尺寸组合。 |
| [Result](src/layouts/feedback/result/layout.py#L135) | 无缺卡；语义样式改为可切换状态和标题，错误详情的图标和链接改为危险色文本。 |
| [Skeleton](src/layouts/feedback/skeleton/layout.py#L286) | 无缺卡；列表省略封面和统计操作。**浏览器：**包含子组件示例初始是骨架，手动来回切换；官方初始是正文，点击后约 3 秒自动恢复。 |
| [Spin](src/layouts/feedback/spin/layout.py#L261) | 无缺卡，增加状态回显。进度从官方数值自动循环改为滑块加 `auto` 开关。 |
| [Watermark](src/layouts/feedback/watermark/layout.py#L240) | 无缺卡，增加移除事件回显。自定义省略颜色、字号、层级、独立横纵间距和偏移。**浏览器：**Modal、继承 Drawer 有水印，禁用继承的 Drawer 无水印。 |

### 其他

| 组件 | 差异 |
| --- | --- |
| [Affix](src/layouts/other/affix/layout.py#L10) | 增加动态偏移；基础偏移固定为 20/20，原版可以点击改变顶部和底部阈值。**浏览器：**滚动文档内容区时窗口不滚动，默认目标的回调示例不进入固定状态；显式指定容器的卡片能贴顶。 |
| [App](src/layouts/other/app/layout.py#L8) | 两项官方卡都有对应；把 ConfigProvider 顺序、嵌套两段正文另做成卡，再加 Dash 配置。**浏览器：**基础通知从左上改右上，确认警告改普通对话框；实例配置的左下通知和消息限条生效，但动态配置卡没有触发反馈的按钮、嵌套卡没展示内外反馈隔离。 |
| [BorderBeam](src/layouts/other/border_beam/layout.py#L145) | 增加 Dash 动态配置。官方多条流光卡还演示逐条配置 `items`；Dash 已登记的独立流光卡没挂到 Markdown，用户只能看到 `count`。**浏览器：**hover 前后动画都在运行，只改变透明度；官方隐藏时暂停。动态时长能改；梯度色值和停靠点未显示，线宽卡也未同步改变宿主边框。 |
| [ConfigProvider](src/layouts/other/config_provider/layout.py#L195) | 缺官方静态方法 `holderRender`，没有展示全局 Message、Notification、Modal 继承上下文。新增自定义 locale、组件级配置、读取 Token。国际化、RTL 和主题交互均简化；**浏览器：**分页语言切换、自定义 Empty、大尺寸、禁用及 Token 输出有效。 |
| [StyleProvider](src/layouts/other/style_provider/layout.py#L8) | 无独立 React 页；改编[官方样式兼容指南](https://ant.design/docs/react/compatible-style-cn/)。**浏览器：**两卡实际按钮同一 CSS hash、均有 `@layer antd`，文档根已启用层叠层；缺少有效前后对照，不据此判定转换器失效。 |
| [HappyProvider](src/layouts/other/happy_provider/layout.py#L23) | 无独立 React 页；扩写[官方快乐工作博客](https://ant.design/docs/blog/happy-work-cn/)，新增动态启用。**浏览器：**关闭的是粒子特效，普通波纹和按钮点击仍可用。 |

## 浏览器验证边界

- Chrome 156 在本地文档服务上逐页做挂载检查：**62/62 页、768/768 张示例卡片**。这不等于逐张卡片验证所有状态。Image 容错示例主动请求无效图片（`/components/error` 返回 404），复测确认备用图成功解码；Notification 有 React 特殊属性 `key` 的控制台警告，暂未观察到该警告造成操作失败。
- [Dropdown 划词回归](tests/test_dropdown_selection_browser.py)通过：英文菜单三项都弹出提示，检查选区坐标、清除选区和点击外部关闭。
- Notification 的“更新消息内容”在真实文档页复测通过：连续两次点击复用同一条提示，计数由 1 更新为 2。
- [Table 清单和顺序](tests/test_table_official_demos.py#L58)测试通过。同文件的中文选择交互探针却在独立测试页等待 “Reload did not clear selection” 超时；用 Selenium 在真实 `/components/table` 页面重新执行选择与加载，按钮出现 loading，随后复选框清除、按钮禁用并显示“已选择 0 项”。目前只确认测试环境与真实页面结果不同，不能据此宣称真实页面有该回归。

## 修复后复核

5 组并行修复，保留 Dash 独有卡片。与上方快照比较，导航 93 → 94、数据录入 293 → 309、数据展示 240 → 256、反馈 112 → 130、其他 30 → 32，共新增 53 张卡片。数量变化包括拆分与增加演示，不是“比官网多多少个功能”。

| 分类 | 本轮代表性修复 | 回归测试 |
| --- | --- | --- |
| 导航 | Menu 子菜单弹层恢复，Tabs 可重复新增并支持折叠菜单搜索；Dropdown 悬停、初始选中和通知补齐；Pagination 支持非预设正整数；Anchor 动态测量偏移，Breadcrumb 补现代路由示例。 | [导航](tests/test_navigation_demo_parity.py)、[Dropdown 划词](tests/test_dropdown_selection_browser.py) |
| 数据录入 | Select 新增选项及异步防抖、Cascader 面板开关；补 DatePicker 单元格、面板及佛历，Form 静默校验和字段同步、表格/树穿梭框、Upload 手动及上传前处理。 | [录入](tests/test_data_entry_parity.py)、[浏览器](tests/test_data_entry_parity_browser.py) |
| 数据展示 | Badge 计数与红点独立；补 Table 当前页一键展开、Tree 深层定位、Tooltip 异步重对齐和贴边、Image 预览工具栏、Tag 增删改与拖排、Listy 横向滚动等。 | [展示](tests/test_data_display_parity.py) |
| 反馈 | Message 顺序提示、Modal 自动结束加载、Drawer 页脚关闭、Notification 动作修复；补 Alert、Modal、Popconfirm 等场景。 | [反馈](tests/test_feedback_demo_parity.py) |
| 其他 | Affix 跟随实际滚动区；BorderBeam 展示 `items` 并在隐藏时暂停；StyleProvider 提供样式对照；App 和 ConfigProvider 演示嵌套反馈及局部主题、语言和尺寸。 | [其他](tests/test_other_demo_parity.py) |

保留的主要差异：Dash 回调和组件结构替代 React 的 JSX、Hooks、全局静态配置和旧路由 API；Select 和 Mentions 使用本地模拟请求，上传示例不连接实际 OSS；Pagination 数字框在 Enter 或失焦时提交；ConfigProvider 不调用 React 全局 `holderRender`。Calendar 的节气数据范围是 2026 年。验证以布局、片段和重点交互为准，不宣称所有页面与 React 逐状态或像素一致。

Chrome 挂载检查覆盖 62 页、821 张卡片。Form 静默校验、上层填充及手动校验、Tree 重复定位、Tooltip 异步重对齐均已做交互回归。

组件封装复核后，Form 示例直接写回 `fields`，不再重建子控件；Tabs 在 `n_edit` 变化时读取 `editAction`；Popconfirm 异步确认显式设置 `closeOnConfirm=False`。Form 的并发校验和 Tree 的 `loadData=False` 也加入了[独立组件回归](tests/test_wrapper_regressions_browser.py)。

独立部署的文档站需要使用包含本轮组件属性和运行时修复的 `dash-ant-design` 包；本轮只验证了本地构建，未发布新包或部署站点。

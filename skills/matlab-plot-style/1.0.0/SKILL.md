---
name: matlab-plot-style
description: 生成符合标准物理实验报告风格的 MATLAB 科学绘图代码。风格特征：宽幅画布（16×11 cm）、柔和蓝色配色、Times New Roman 字体、向内刻度、矢量 PDF 导出。当用户需要画实验数据图、科学曲线、MATLAB 绘图、数据可视化时使用。适用于物理实验报告、学术论文配图等场景。
version: 1.0.0
metadata: {"triggers": ["画图", "MATLAB", "科学绘图", "作图", "绘制", "plot", "figure", "matlab绘图", "实验数据图", "数据可视化", "图表", "曲线图", "Cx.m", "绘图风格", "matlab画图"]}
---

# MATLAB 科学绘图风格生成器

根据实验数据生成符合**标准化物理实验报告风格**的 MATLAB 绘图代码。风格源自 `Cx.m`（变容二极管 C-V 特性曲线绘制脚本），所有视觉参数已调优，适用于学术论文和实验报告中的高质量数据可视化。

---

## 风格规范（必须严格遵守）

以下参数是固定风格，任何调用都必须严格使用这些值，不可随意修改。

### 1. 画布设置

```matlab
fig_width = 16.0;   % 宽度 16 cm（固定）
fig_height = 11.0;  % 高度 11 cm（可微调，但保持 16:11 宽幅比例）
fig = figure('Units', 'centimeters', 'Position', [5, 5, fig_width, fig_height]);
fig.Color = 'w';
```

- 使用 **centimeters** 单位
- 白底

### 2. 配色方案

**单数据系列（默认蓝色）：**
```matlab
color_primary = [162, 196, 241] / 255;  % 柔和蓝
```

**多数据系列配色盘（按使用顺序）：**
```matlab
% 柔和色盘——相邻系列区分度高且不刺眼
palette = [
    162, 196, 241;   % 蓝  (primary)
    241, 182, 162;   % 暖橙
    162, 217, 182;   % 绿
    217, 182, 217;   % 紫
    241, 217, 162;   % 黄
    182, 199, 217;   % 灰蓝
] / 255;
```

**原则：** 一律使用低饱和度柔和色，不允许使用高饱和度纯色（如纯红 [1 0 0]、纯蓝 [0 0 1]）。

### 3. 线条与标记

| 参数 | 值 | 说明 |
|------|-----|------|
| `LineWidth` | 2.0 | 线宽 |
| `Marker` | `'o'`（圆点） | 默认标记类型 |
| `MarkerSize` | 5.5 | 标记大小 |
| `MarkerEdgeColor` | 与线条颜色相同 | — |
| `MarkerFaceColor` | 与线条颜色相同 | — |

多数据系列时，各系列使用相同标记类型 `'o'`，依靠颜色区分。**不允许使用不同标记形状**（如 `'s'`, `'^'`, `'d'` 等）来区分系列——统一用 `'o'` 圆点。

### 4. 字体

| 元素 | 字体 | 字号 | 其他 |
|------|------|------|------|
| 坐标轴刻度标签 | Times New Roman | 12 | — |
| 坐标轴标题（xlabel/ylabel） | Times New Roman | 14 | **Bold** |
| 图例 | Times New Roman | 12 | — |
| 标题（如有） | Times New Roman | 14 | Bold |

**公式中的变量名**使用 `{\it ...}` 产生斜体效果，例如：
```matlab
xlabel('Reverse DC Voltage, {\it V}_{DC} (V)', 'FontName', 'Times New Roman', 'FontSize', 14, 'FontWeight', 'bold');
ylabel('Junction Capacitance, {\it C}_{x} (nF)', 'FontName', 'Times New Roman', 'FontSize', 14, 'FontWeight', 'bold');
```

### 5. 坐标轴格式

```matlab
ax = gca;
ax.FontName = 'Times New Roman';
ax.FontSize = 12;
ax.LineWidth = 1.5;
ax.Box = 'on';
ax.TickDir = 'in';
ax.XMinorTick = 'off';
ax.YMinorTick = 'off';
ax.TickLength = [0.015, 0.015];
```

- 刻度**向内**
- 盒子框线
- 无次刻度线

### 6. 图例

```matlab
legend(<handle>, 'Label Text', ...
    'Location', 'best', ...   % 或 northeast, southeast 等
    'Box', 'off', ...
    'FontSize', 12, ...
    'FontName', 'Times New Roman');
```

- 无框
- 字号 12pt

### 7. 导出

```matlab
exportgraphics(fig, 'output_filename.pdf', 'ContentType', 'vector');
```

- 必须使用 `exportgraphics`
- 必须导出为**矢量 PDF**（`ContentType` 设为 `'vector'`）
- 文件名根据内容命名，使用英文

### 8. 数据读取

优先采用 MATLAB 内置函数直接读取：

- **Excel 文件：** `readmatrix(filename, 'Sheet', 1, 'Range', ...)` 并清理 NaN
- **CSV/文本：** `readmatrix` 或 `readtable`
- **内联数据：** 小型数据集可直接在代码中定义数组

无论哪种方式，都需先清理无效数据：`data = data(~isnan(...), :)`。

---

## 代码输出模板

### 单数据系列（最常用）

```matlab
% <图标题> - <描述>
% =========================================================
clear; clc; close all;

%% 1. 数据导入
% (根据数据源选择 readmatrix / readtable / 内联数组)
data = <数据读取代码>;
% 清理 NaN
% data = data(~isnan(...), :);

x = data(:, <列号>);
y = data(:, <列号>);

%% 2. 窗口尺寸设置
fig_width = 16.0;
fig_height = 11.0;
fig = figure('Units', 'centimeters', 'Position', [5, 5, fig_width, fig_height]);
fig.Color = 'w';

%% 3. 配色
color_primary = [162, 196, 241] / 255;

%% 4. 绘图
p = plot(x, y, '-o', ...
    'LineWidth', 2.0, ...
    'Color', color_primary, ...
    'MarkerSize', 5.5, ...
    'MarkerEdgeColor', color_primary, ...
    'MarkerFaceColor', color_primary);

hold on;

%% 5. 坐标轴格式化
ax = gca;
ax.FontName = 'Times New Roman';
ax.FontSize = 12;
ax.LineWidth = 1.5;
ax.Box = 'on';
ax.TickDir = 'in';
ax.XMinorTick = 'off';
ax.YMinorTick = 'off';
ax.TickLength = [0.015, 0.015];

% 设置刻度（根据数据范围调整步长）
% ax.XTick = start:step:end;
% ax.YTick = start:step:end;

%% 6. 标签与图例
xlabel('<X轴标签，单位>', ...
    'FontName', 'Times New Roman', ...
    'FontSize', 14, ...
    'FontWeight', 'bold');

ylabel('<Y轴标签，单位>', ...
    'FontName', 'Times New Roman', ...
    'FontSize', 14, ...
    'FontWeight', 'bold');

legend(p, '<图例文字>', ...
    'Location', 'best', ...
    'Box', 'off', ...
    'FontSize', 12, ...
    'FontName', 'Times New Roman');

%% 7. 坐标范围
xlim([xmin, xmax]);
ylim([ymin, ymax]);

%% 8. 导出
exportgraphics(fig, '<输出文件名>.pdf', 'ContentType', 'vector');
disp('绘图完成！');
```

### 多数据系列

多系列时的主要差异：
1. 使用 `palette` 色盘而非单一颜色
2. 每个系列独立 `plot()`，依次取色盘颜色
3. 图例传入句柄数组

```matlab
%% 3. 配色（多系列）
palette = [162, 196, 241; 241, 182, 162; 162, 217, 182; 217, 182, 217; 241, 217, 162; 182, 199, 217] / 255;

%% 4. 绘图（循环或逐个绘制）
handles = gobjects(N, 1);
for i = 1:N
    handles(i) = plot(x{i}, y{i}, '-o', ...
        'LineWidth', 2.0, ...
        'Color', palette(i, :), ...
        'MarkerSize', 5.5, ...
        'MarkerEdgeColor', palette(i, :), ...
        'MarkerFaceColor', palette(i, :));
    hold on;
end

%% 6. 图例（多系列）
legend(handles, {'Series 1', 'Series 2', 'Series 3'}, ...
    'Location', 'best', ...
    'Box', 'off', ...
    'FontSize', 12, ...
    'FontName', 'Times New Roman');
```

### 纯散点图（无连线）

适用于数据点稀疏或不需要连线的情况：

```matlab
p = plot(x, y, 'o', ...      % 去掉 '-' 即为纯散点
    'LineWidth', 2.0, ...
    'Color', color_primary, ...
    'MarkerSize', 5.5, ...
    'MarkerEdgeColor', color_primary, ...
    'MarkerFaceColor', color_primary);
```

### 含误差棒

```matlab
p = plot(x, y, '-o', ...
    'LineWidth', 2.0, ...
    'Color', color_primary, ...
    'MarkerSize', 5.5, ...
    'MarkerEdgeColor', color_primary, ...
    'MarkerFaceColor', color_primary);

% 在同一张图上叠加误差棒（使用与数据点相同的颜色）
eb = errorbar(x, y, y_err, 'LineStyle', 'none', ...
    'Color', color_primary, 'LineWidth', 1.2, 'CapSize', 4);
```

---

## 执行流程

### 步骤 1：理解用户需求

确认以下信息：
- **数据来源**：Excel 文件路径？CSV？内联数据？
- **X 轴、Y 轴分别对应什么物理量？单位是什么？**
- **单系列还是多系列？**
- **是否需要特殊处理**（误差棒、拟合曲线、双Y轴等）？
- **输出文件名**是什么？

### 步骤 2：生成完整 MATLAB 脚本

参照上方模板，生成**完整的、可直接运行的 .m 文件**。必须包含：
- 数据导入部分（可直接运行的读取代码，或完整的内联数据）
- 完整的视觉风格配置
- 导出的 `exportgraphics` 命令
- 显示完成信息的 `disp` 命令

### 步骤 3：验证

生成的代码应符合以下检查：
- [ ] 画布尺寸为 16×11 cm（或保持 16:11 宽幅比例）
- [ ] 配色为柔和色（非高饱和度纯色）
- [ ] 所有字体为 Times New Roman
- [ ] 刻度向内
- [ ] xlabel/ylabel 字号 14pt Bold
- [ ] 刻度标签字号 12pt
- [ ] 线宽 2.0，标记大小 5.5
- [ ] 导出为矢量 PDF

---

## 注意事项

- **若用户只给出了数据值而没有数据文件**：将数据以数组形式直接内联在代码中
- **若用户的数据文件路径是相对路径**：使用相对路径，并在注释中说明
- **若用户有多个文件或复杂数据**：生成读取所有文件的完整代码
- **不要在生成的代码中使用 `\it` 替代 `{\it ...}`**——后者才是标准的 LaTeX 风格斜体命令
- **legends 的 Location** 优先用 `'best'`，如果数据点分布导致遮挡可以指定 `'northeast'`、`'southeast'` 等
- **刻度步长**根据数据实际范围合理设置，使刻度数量在 5-10 个之间
- **若用户需要双Y轴**：使用 `yyaxis left` / `yyaxis right`，两轴的绘图风格参数仍遵守本规范
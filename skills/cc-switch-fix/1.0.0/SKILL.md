---
name: cc-switch-fix
description: 修复 cc-switch 桌面版因 settings.json 含中文字符导致 GBK 编码报错、无法一键切换的问题。清理 settings.json 中的非 ASCII 条目，使其纯 ASCII。适用于 Windows 中文系统。
version: 1.0.0
metadata: {"triggers": ["cc-switch 无法切换", "cc-switch 报错", "cc-switch 修改失败", "GBK 解码错误", "settings.json 编码问题", "cc switch 坏了"]}
---

# cc-switch 编码修复工具

修复 cc-switch 桌面版在 Windows 中文系统上因 `settings.json` 包含 UTF-8 中文字符而导致的 GBK 解码错误。

---

## 问题现象

- cc-switch 桌面版点击"切换"后没反应或报错
- cc-switch 读取 `settings.json` 时崩溃
- 错误特征：`'gbk' codec can't decode byte 0xad in position XXX: illegal multibyte sequence`

## 问题原因

在 Windows 中文系统上，cc-switch（Rust/Tauri 桌面应用）以系统默认编码 **GBK** 读取 `%USERPROFILE%\.claude\settings.json`。但该文件中的中文路径（如 `大学`、`物理` 等）以 **UTF-8** 编码存储。GBK 无法解码 UTF-8 中的某些字节（如 `0xad`），导致读取失败，一键切换无法进行。

## 执行流程

### 步骤 1：备份

```bash
cp "%USERPROFILE%\.claude\settings.json" "%USERPROFILE%\.claude\settings.json.bak"
```

### 步骤 2：清理 settings.json 中的非 ASCII 条目

运行以下 Python 脚本：

```python
import json

path = r'C:\Users\35044\.claude\settings.json'

with open(path, encoding='utf-8') as f:
    data = json.load(f)

has_ascii_only = lambda s: all(ord(c) < 128 for c in s)
perms = data.get('permissions', {})

# 清理 additionalDirectories
if 'additionalDirectories' in perms:
    perms['additionalDirectories'] = [
        p for p in perms['additionalDirectories'] if has_ascii_only(p)
    ]

# 清理 allow
if 'allow' in perms:
    perms['allow'] = [
        p for p in perms['allow'] if has_ascii_only(p)
    ]

# 保存
with open(path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

# 验证纯 ASCII
with open(path, 'rb') as f:
    raw = f.read()
    try:
        raw.decode('ascii')
        print('OK: 文件已清理为纯 ASCII')
    except UnicodeDecodeError:
        print('ERROR: 仍有非 ASCII 字符残留')
```

### 步骤 3：验证

```bash
python -c "import json; json.load(open(r'%USERPROFILE%\.claude\settings.json', encoding='utf-8')); print('JSON valid')"
```

### 步骤 4：重启 cc-switch

关闭 cc-switch 桌面版重新打开，确认一键切换恢复正常。

---

## 注意事项

- **执行后**，访问 `F:\大学\物理大二\...` 等中文路径时，Claude Code 会重新弹出权限询问，点"允许"即可
- 备份文件 `settings.json.bak` 在原目录，可随时恢复
- 该操作**不会修改你磁盘上的任何文件或文件夹名**，只改 `settings.json` 的权限列表
- 如果以后又添加了大量含中文路径的权限导致再次触发该问题，重复此流程即可

## 快速修复（一行命令）

下次遇到同等问题时，直接执行：

```bash
python -c "import json; p=r'C:\Users\35044\.claude\settings.json'; json.load(open(p,encoding='utf-8')); d=json.load(open(p,encoding='utf-8')); perms=d.get('permissions',{}); ascii_only=lambda s:all(ord(c)<128 for c in s); perms['additionalDirectories']=[x for x in perms.get('additionalDirectories',[]) if ascii_only(x)]; perms['allow']=[x for x in perms.get('allow',[]) if ascii_only(x)]; open(p,'w',encoding='utf-8').write(json.dumps(d,indent=2,ensure_ascii=False)); print('Done')"
```

## 诊断命令

如果不确定是否是这个编码问题，先运行诊断：

```bash
python -c "
p = r'C:\Users\35044\.claude\settings.json'
with open(p, 'rb') as f:
    data = f.read()
try:
    data.decode('gbk')
    print('GBK: 可读 — 不是编码问题')
except UnicodeDecodeError as e:
    print(f'GBK: 解码失败 (位置 {e.start}) — 需要执行此 skill 修复')
try:
    data.decode('utf-8')
    print('UTF-8: 正常')
except:
    print('UTF-8: 也失败 — 文件损坏')
"
```

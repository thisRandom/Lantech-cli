# 安装 lantech-cli

让 AI agent 通过命令行管理 LanTech 博客内容。安装完成后，agent 可通过 `/lantech-cli` 斜杠命令调用本 skill。

## 安装 CLI

```bash
curl -s -H "Referer: https://lantech.top" \
  https://oss.lantech.top/cli/lantech-cli.tgz \
  | tar xz && cd package && npm install -g . && cd ..
```

> `npm install -g` 会自动触发 `postinstall` 脚本，把 skill 复制到 `~/.claude/skills/lantech-cli/SKILL.md`。新开一个 Claude 会话，输入 `/lantech-cli` 即可调用。

## 配置

```bash
lantech-cli config set --key "lantech_你的API密钥"
```

## 验证

```bash
lantech-cli permissions check
```

返回当前 Key 有权限调用的接口列表即表示配置成功。失败时去博客后台「AI 密钥管理」→ 编辑密钥勾选所需权限。

---

## 手动安装 skill（postinstall 没跑起来时）

如果因为权限/环境问题 postinstall 没装上 skill，agent 不识别 `/lantech-cli`，可以手动补装：

**macOS / Linux：**

```bash
mkdir -p ~/.claude/skills/lantech-cli
curl -s -H "Referer: https://lantech.top" \
  https://oss.lantech.top/cli/SKILL.md \
  -o ~/.claude/skills/lantech-cli/SKILL.md
```

**Windows (PowerShell)：**

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.claude\skills\lantech-cli"
Invoke-WebRequest -Uri "https://oss.lantech.top/cli/SKILL.md" `
  -Headers @{Referer = "https://lantech.top"} `
  -OutFile "$env:USERPROFILE\.claude\skills\lantech-cli\SKILL.md"
```

> **注意**：路径必须是**目录** `lantech-cli/SKILL.md`，不能是扁平文件 `lantech-cli.md`。扁平文件 Claude 不会扫描到。

## 卸载

```bash
npm uninstall -g lantech-cli
# 顺手清掉 skill 和配置
rm -rf ~/.claude/skills/lantech-cli
rm -rf ~/.lantech
```

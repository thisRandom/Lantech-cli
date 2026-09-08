---
name: lantech-cli
description: Manage LanTech blog content (articles, categories, tags, OSS image uploads, projects, stats, SSL/system status) via the lantech-cli command. Use this skill when the user wants to write, publish, or manage blog articles; upload images to OSS; or work with the LanTech blog. Also trigger on "lantech", "LanTech 博客", "写博客", "发文章", "上传封面", "上传配图", or any lantech-cli command.
allowed-tools: Bash(lantech-cli *)
---

# lantech-cli Skill

通过 `lantech-cli` 管理 LanTech 博客内容。所有命令直接执行。

## 协作原则

- **AI 负责**：撰写草稿、推荐分类/标签、上传图片、创建文章
- **人类负责**：用 AI 生成图片并下载到本地、审核内容、确认发布
- 不执行删除操作，除非用户明确要求
- 拿不准的决策问用户，不要替用户做决定

> **输出格式**：数据类命令（`article list` / `tag list` / `oss upload` 等）统一返回 JSON；只有 `system status` / `cert status` / `update` 这类纯展示用友好格式。拿到 JSON 后直接用 `jq` 或代码处理，不要替用户做表格美化。

---

## 写一篇文章的完整流程

### 第一步：确认基本信息

与用户确认以下内容：

1. **文章标题**
2. **正文方向** — AI 起草大纲，用户确认
3. **分类** — `category list`（固定，不新增）
4. **标签** — 先 `tag list` 查已有的。需新建则**询问用户**
5. **是否需要封面图** — 默认需要
6. **是否需要正文插图** — 默认需要

### 第二步：准备封面图

AI 提供提示词 → 用户生成并下载 → AI 上传到 OSS

```bash
lantech-cli oss upload --file "用户路径" --type cover --desc "封面描述"
```

保存返回的 `cdnUrl`（即 `https://oss.lantech.top/...`），喂给 `article --cover`。

> **图片基地址是常量**：所有博客图片的 CDN 基地址固定为 `https://oss.lantech.top`，
> 后端在数据库里只存相对路径（如 `/blog/covers/xxx.png`）。
> **永远不要调用任何 config 接口去获取基地址**——AI Key 无权访问 config 相关接口。
> `cdnUrl` 即完整地址 = `https://oss.lantech.top` + 相对路径。

### 第三步：准备正文插图

AI 描述配图 → 用户生成并下载 → AI 全部上传 → 拿到所有 `cdnUrl`

```bash
lantech-cli oss upload --file "路径" --type article --desc "图片描述"
```

### 第四步：撰写正文

图片 URL 直接嵌入 Markdown。长正文建议写入文件后用 `--content-file`：

> **标题层级：正文禁止出现一级标题 `#`。**
> 文章标题由 `--title` 单独提供，前端渲染时已经是页面唯一的 H1。
> 正文里的章节**一律从 `##` 开始**，往下依次用 `###`、`####`，不要跳级。
> 写 `# xxx` 会让页面出现两个一级标题，层级重复、影响 SEO 和目录生成。

```bash
lantech-cli article create \
  --title "标题" \
  --content-file /tmp/article.md \
  --summary "一句话摘要" \
  --category <id> \
  --tag-ids "26,11" \
  --cover "https://oss.lantech.top/..." \
  --status 0
```

### 第五步：获取 ID

```bash
lantech-cli article list --keyword "标题关键字"
```

### 第六步：发布

- 无 TODO + 有封面 → 问用户 → 确认后发布
- 有 TODO → 禁止发布，用户手动发
- 无封面 → 禁止发布

---

## 命令参考

### 文章管理

```bash
article list [--page N] [--size N] [--keyword "标题"] [--status 0|1]
article get <id>
article create --title "标题" --content "正文" --category <id>
               [--content-file <path>] [--summary "摘要"]
               [--tag-ids "1,2"] [--cover "URL"] [--status 0]
article update <id> [--title "新标题"] [--content "新正文"]
               [--content-file <path>] [--summary "新摘要"]
               [--tag-ids "1,2"] [--cover "URL"] [--status 0|1]
article publish <id> / unpublish <id>
article delete <id> / restore <id> / recycle
```

> `update` 只传需要改的字段即可，其余自动保留。
> 长正文建议用 `--content-file` 从文件读取，避免 shell 转义问题。
> 正文 Markdown **不要写一级标题 `#`**，章节从 `##` 起（详见「第四步：撰写正文」）。

### 分类 / 标签

```bash
category list
tag list | tag create --name "新标签" | tag update --id N --name "新名" | tag delete N
```

`tag list` 查看标签 ID，`--tag-ids` 传 ID 数组。

### OSS 图片上传

```bash
oss upload --file "本地路径" --type cover|article|default [--desc "描述"]
oss register --url "<相对路径>" [--file-name <name>] [--desc "描述"]
```

- `type` 可选：`article`（blog/articles/）/ `cover`（blog/covers/）/ `avatar` / `project` / `config` / `default`（blog/misc/）
- 成功返回三个字段：`url`（相对路径，如 `/blog/articles/xxx.png`）、`fullUrl`（阿里云直链）、`cdnUrl`（CDN 完整地址）。**文章封面、正文插图、项目图片一律用 `cdnUrl`。**
- **CDN 基地址固定为 `https://oss.lantech.top`（常量），后端只存相对路径。禁止调用任何 config 接口获取基地址。** 若看到 `oss upload` 返回里 `cdnUrl` 形如 `https://oss.lantech.top/...` 即正确。
- `oss register` 用于上传注册失败后补登记已存在于 OSS 的文件。

### 项目管理

```bash
project list | create --title "..." --description "..." --url "..." --date "YYYY-MM-DD" \
  --tags "Java,Vue" --images "url1,url2"
project update --id N [--title ...] [--images "url1,url2"]
project delete N
```

### 统计与状态

```bash
stats show | cert status | system status | permissions check
```

`permissions check` 是最常用的验证命令：返回 Key 有权限的接口列表。注意该列表是后端声明的白名单、**可能不全**（实测 `article get`/`publish`/`delete` 等未列出的接口也能调通）。以实际返回为准：能用就用，403 才是真没权限。失败时不要瞎猜权限，提示用户去后台「AI 密钥管理」勾选。

---

## 禁止操作

以下操作 AI 不得执行：删除文章（除非用户明确要求）、修改系统配置、管理用户和角色、管理 AI 密钥。

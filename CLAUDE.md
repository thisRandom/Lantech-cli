# lantech-cli 项目约定

## 打包 / 发布

- **每次让我"重新打包"（`npm pack`）时，必须先 bump 版本号，再打包**——不允许用同一个版本号重复打包。
  - 默认 bump `package.json` 的 patch 位（如 1.0.2 → 1.0.3）。除非我明确说要 bump minor / major。
  - 版本来源唯一：`package.json`。`bin/cli.js` 的 `-V` 读的是 `pkg.version`，改版本号只改 `package.json` 即可，不要再硬编码。
- 打包产物文件名**保留版本号**：`npm pack` 生成的 `lantech-cli-<version>.tgz` 直接用来发布，**不要 mv 成不带版本号的**。每个版本的 URL 唯一，天然避开 CDN 缓存问题。下载地址为 `https://oss.lantech.top/cli/lantech-cli-<version>.tgz`。
- 完整流程：bump `package.json` 版本 → `npm pack` → 冒烟测试（`node bin/cli.js -V` 应显示新版本）→ commit → push → 运行 `python deploy_oss.py` 上传到 OSS。
- **每次打包后必须给我一份更新日志**（对比线上上一版，列出本次变更），格式为可直接填进版本接口 `data.log` 的多行文本（换行用 `\n`，CLI 端会按行缩进展示）。
- **打包后自动执行 `python deploy_oss.py`**：先清空 OSS 上所有历史版本（`cli/lantech-cli-*.tgz`），只保留最新；同时同步上传 skill 文件（`cli/SKILL-<version>.md`）。密钥从环境变量 `OSS_KEY_ID` / `OSS_KEY_SECRET` 读取，首次运行需设好环境变量。
- 上传完仍需提醒我：把版本接口 `/api/version/check?platform=cli` 的 `data.version` 同步成新版本号、`data.log` 填更新日志。

## 定位

- CLI 面向 AI agent 托管后台管理，人走 UI 操作。因此数据类命令**统一输出 JSON**（`lib/output.js` 的 `success`），不做表格美化。仅 `system status`、`update` 这类纯展示、结果不回填给下一条命令的输出可用友好格式。

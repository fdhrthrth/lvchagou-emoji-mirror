# 绿茶狗表情镜像

> 这是**独立的镜像仓库**，只负责给 bbs1.org 的 **Dream表情库** 提供导入清单与图片。
> 完整的表情墙、开源项目与授权说明在另一个仓库 **[lvchagou-emoji](https://github.com/fdhrthrth/lvchagou-emoji)**。

- 表情作者：**GitHub [fdhrthrth](https://github.com/fdhrthrth)（网名：dream）**
- 表情开源仓库：**https://github.com/fdhrthrth/lvchagou-emoji**
- 镜像表情数：85 个
- 镜像体积：约 3.7 MB
- 表情许可：[LICENSE-EMOJI.md](LICENSE-EMOJI.md)（非商业、必须署名）
- 代码许可：[LICENSE](LICENSE)（MIT，仅镜像站代码）

## 在 Dream表情库 中导入

1. 部署本仓库到 GitHub Pages（或任意静态服务器），得到镜像地址。
2. 论坛后台 → 插件 → Dream表情库 → 「导入镜像表情包」。
3. 粘贴镜像地址，例如 `https://<你的用户名>.github.io/lvchagou-emoji-mirror/`，点「导入并下载」。
4. 下载完成后，在「选择表情包」里勾选绿茶狗，保存设置即可。

插件会读取 `<镜像地址>/catalog.json`，并按 `<镜像地址>/<包ID>/<文件名>` 下载图片。图片最终保存在你自己的服务器，前台不会请求镜像站。

## 为什么单独一个仓库

- **lvchagou-emoji**：面向所有用户的公开表情墙、表情素材、完整授权说明。
- **lvchagou-emoji-mirror**（本仓库）：只提供 Dream表情库 需要的 `catalog.json` 和 `<包ID>/` 图片布局。

这样镜像格式的调整不会影响主表情墙，主表情墙的展示改动也不会影响插件导入。

## 目录结构

```text
lvchagou-emoji-mirror/
├─ packs/
│  └─ lvchagou/          # 图片原件，文件名即表情文件名
├─ catalog.tsv           # 构建用的源清单
├─ build.py              # 构建脚本，只依赖 Python 标准库
├─ index.template.html   # 简单的镜像说明页
├─ .github/workflows/    # GitHub Pages 自动部署
├─ _site/                # 构建产物（不入库）
├─ LICENSE               # 代码 MIT
├─ LICENSE-EMOJI.md      # 表情专属许可（非商业 + 署名）
├─ ATTRIBUTION.md        # 署名模板
├─ NOTICE                # 许可范围说明
└─ README.md
```

## 部署

1. 新建 GitHub 仓库并推送本项目。
2. 仓库 Settings → Pages → Build and deployment → Source 选择 **GitHub Actions**。
3. 推送到 `main`（或在 Actions 页手动运行 `Deploy 绿茶狗表情镜像`）。
4. 工作流会生成 `catalog.json`、图片和说明页，并发布到 Pages。

## 本地构建

```bash
python build.py --out _site --base-url https://name.github.io/lvchagou-emoji-mirror/
```

产物在 `_site/`，可直接上传到任意静态服务器。

## 清单格式

`catalog.json`：

```json
{
  "format": "dream-emoji-pack",
  "version": 1,
  "name": "绿茶狗表情镜像",
  "author": { "github": "fdhrthrth", "name": "dream" },
  "license": "Lvchagou Emoji License 1.0 (non-commercial, attribution required)",
  "homepage": "https://github.com/fdhrthrth/lvchagou-emoji",
  "packs": [
    {
      "id": "lvchagou",
      "label": "绿茶狗表情包",
      "icon": "01_微笑.webp",
      "items": [
        { "id": "01_微笑", "label": "微笑", "file": "01_微笑.webp" }
      ]
    }
  ]
}
```

图片地址规则：`<镜像地址><包ID>/<文件名>`。

## 添加表情

1. 把图片放进 `packs/lvchagou/`。
2. 在 `catalog.tsv` 追加 `表情ID<TAB>名称<TAB>文件名`。
3. 运行 `python build.py ...`，确认图片和清单正常。
4. 提交并推送，Actions 会自动重新发布。

如果同时维护主表情仓库 `lvchagou-emoji`，请两边同步更新表情文件，保证表情墙与镜像一致。

## 主仓库地址

当前主仓库地址为 **https://github.com/fdhrthrth/lvchagou-emoji**。

如更换地址，请同步修改：

1. `build.py` 顶部的 `EMOJI_REPO_URL`；
2. `README.md`、`LICENSE-EMOJI.md`、`ATTRIBUTION.md`、`NOTICE` 中的仓库链接；
3. 重新运行 `python build.py ...`，页面和 `catalog.json` 会自动更新。

## 版权与免责声明

- 表情图片版权归原作者 **fdhrthrth（dream）** 所有。
- 表情图片仅限非商业使用（bbs1org 构建的 PHP 论坛除外），必须署名并附上表情开源仓库地址；其他商业使用需书面授权。
- 所有使用 bbs1org 构建的 PHP 论坛已获特别授权，可直接使用本表情包，使用时仍需署名。
- 本仓库代码使用 MIT，但 **MIT 不覆盖表情图片**；表情图片以 [LICENSE-EMOJI.md](LICENSE-EMOJI.md) 为准。
- 本项目按“现状”提供，不对使用产生的任何直接或间接损失承担责任。

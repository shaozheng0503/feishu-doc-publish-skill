# feishu-doc-publish-skill

用于将本地 Markdown/DOCX 上传到飞书，并转换为在线可编辑文档（docx），同时自动设置链接权限。

## 仓库结构

所有技能相关内容都放在同一个目录：

```text
feishu-doc-publish/
├── SKILL.md
├── reference.md
├── examples.md
└── scripts/
    ├── convert_md_to_docx.py
    └── import_docx_to_feishu.py
```

## 功能

- 上传本地 `docx` 到飞书云空间
- 导入为飞书在线可编辑文档
- 自动设置“组织内可读/可编辑”链接权限
- Markdown 高保真转 docx（支持 TOC）
- 常见飞书报错与权限排查说明

## 快速开始

### 1) 安装依赖

```bash
python3 -m pip install --user requests pypandoc_binary
```

### 2) 直接上传并导入 docx

```bash
python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "cli_xxx" \
  --app-secret "xxx" \
  --file "/abs/path/to/file.docx" \
  --title "文档标题"
```

### 3) 先把 md 转成 docx 再导入

```bash
python3 "feishu-doc-publish/scripts/convert_md_to_docx.py" \
  --input "/abs/path/to/file.md" \
  --output "/abs/path/to/file.docx" \
  --toc --toc-depth 3

python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "cli_xxx" \
  --app-secret "xxx" \
  --file "/abs/path/to/file.docx" \
  --title "文档标题"
```

## 权限要求（核心）

- 上传：`drive:file:upload`（或 `drive:file` / `drive:drive`）
- 导入：`docs:document:import` + `drive:drive`
- 设置分享权限：`docs:permission.setting:write_only`

详见 `feishu-doc-publish/reference.md`。

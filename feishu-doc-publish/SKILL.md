---
name: feishu-doc-publish
description: Upload local Markdown or DOCX files to Feishu, convert to editable online docx, and set link permissions. Use when users ask to upload to Feishu docs, convert file to online document, fix Feishu permission errors, or share readable/editable links.
---
# Feishu Doc Publish

## 适用场景

当用户提到以下需求时使用本 skill：
- 上传本地文档到飞书
- 把 `md/docx` 转成飞书在线可编辑文档
- 设置“组织内可读/可编辑”分享权限
- 排查 `99991672`、`1061044`、`1770001` 等飞书接口报错

## 快速流程

1. 获取 `tenant_access_token`（自建应用）。
2. 上传本地文件到飞书云空间（`drive/v1/files/upload_all`，`parent_type=explorer`，`parent_node=''`）。
3. 调用导入任务（`drive/v1/import_tasks`）转成在线文档（`type=docx`）。
4. 轮询导入任务直到返回 `token/url`。
5. 设置分享权限（`drive/v1/permissions/{token}/public`，`type=docx`）。
6. 返回在线文档链接给用户。

## 默认策略

- **优先稳定**：优先 `docx -> import_tasks`，避免直接拼装 block 导致图片 token 失效。
- **图片优先可用**：Markdown 先转 `docx` 再导入，图片兼容性最高。
- **权限可读优先**：默认设置为组织内拿链接可读（`tenant_readable`）。

## 常用命令

执行脚本（推荐）：

```bash
python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "<APP_ID>" \
  --app-secret "<APP_SECRET>" \
  --file "/abs/path/to/file.docx" \
  --title "文档标题"
```

## 详细说明

- 权限清单、报错对照、完整 API 字段见 [reference.md](reference.md)
- 可直接复用脚本见 [scripts/import_docx_to_feishu.py](scripts/import_docx_to_feishu.py)

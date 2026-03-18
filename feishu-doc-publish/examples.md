# Examples

## 场景 1：本地 DOCX 直接上传并转在线文档

```bash
python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "cli_xxx" \
  --app-secret "xxx" \
  --file "/Users/me/Desktop/guide.docx" \
  --title "操作手册（在线版）"
```

## 场景 2：Markdown 先转 DOCX，再导入飞书

```bash
python3 "feishu-doc-publish/scripts/convert_md_to_docx.py" \
  --input "/Users/me/Desktop/guide.md" \
  --output "/Users/me/Desktop/guide.docx" \
  --toc --toc-depth 3

python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "cli_xxx" \
  --app-secret "xxx" \
  --file "/Users/me/Desktop/guide.docx" \
  --title "操作手册（飞书在线版）"
```

## 场景 3：设置组织内可编辑链接

```bash
python3 "feishu-doc-publish/scripts/import_docx_to_feishu.py" \
  --app-id "cli_xxx" \
  --app-secret "xxx" \
  --file "/Users/me/Desktop/guide.docx" \
  --title "协作编辑版" \
  --editable
```

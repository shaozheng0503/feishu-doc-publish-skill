# Feishu 上传与转换参考

## 1) 必要应用权限（最小集合）

> 以下为这套流程实测需要的核心权限。

### A. 上传文件到云空间
- `drive:file:upload`（或 `drive:file` / `drive:drive` 覆盖）

对应接口：
- `POST /open-apis/drive/v1/files/upload_all`

### B. 导入为在线可编辑文档
- `docs:document:import`
- `drive:drive`（导入任务通常同时要求）

对应接口：
- `POST /open-apis/drive/v1/import_tasks`
- `GET /open-apis/drive/v1/import_tasks/{ticket}`

### C. 设置分享权限（推荐）
- `docs:permission.setting:write_only`

对应接口：
- `PATCH /open-apis/drive/v1/permissions/{token}/public?type=docx`

### D. 可选读取权限（仅用于校验回读）
- `docs:permission.setting:read`
- `drive:drive:readonly`

对应接口：
- `GET /open-apis/drive/v1/permissions/{token}/public`

## 2) 本地需要准备

- Python 3.9+
- `requests` 库（脚本依赖）
- 绝对路径输入文件（推荐 `.docx`）
- 飞书自建应用 `app_id / app_secret`

安装依赖：

```bash
python3 -m pip install --user requests
```

如果源文件是 Markdown 并且你要保真转换（表格/图片/引用）：

```bash
python3 -m pip install --user pypandoc_binary
```

## 3) 推荐工作流

1. 本地准备文档：优先 `docx`。
2. 上传到飞书文件空间：`files/upload_all`。
3. 发起导入任务：`import_tasks`，目标 `type=docx`。
4. 轮询 ticket 直到拿到在线 `token`。
5. 设置公开权限：`tenant_readable` 或 `tenant_editable`。
6. 返回在线文档链接：`https://feishu.cn/docx/{token}`。

## 4) 关键字段示例

### 上传文件

表单字段（multipart）：
- `file_name`: 文件名
- `parent_type`: `explorer`
- `parent_node`: `''`（根目录）
- `size`: 文件字节数
- `file`: 二进制文件

### 创建导入任务

```json
{
  "file_extension": "docx",
  "file_token": "xxxxx",
  "type": "docx",
  "file_name": "文档标题",
  "point": { "mount_type": 1, "mount_key": "" }
}
```

### 设置分享权限（组织内可读）

```json
{
  "external_access": false,
  "security_entity": "anyone_can_view",
  "comment_entity": "anyone_can_view",
  "share_entity": "anyone",
  "link_share_entity": "tenant_readable",
  "invite_external": false
}
```

## 5) 常见错误与处理

- `99991672 Access denied`
  - 原因：权限未开通/未发布/未重新安装应用生效
  - 处理：开通对应 scope，发布新版本，重新安装应用

- `1061044 parent node not exist`
  - 原因：`parent_node` 错误
  - 处理：`explorer` 场景用 `parent_node=''`

- 导入任务 `job_status=2` 且空错误
  - 说明：通常是“处理中”
  - 处理：继续轮询，直到返回 `token/url`

- 图片在在线文档里一直加载
  - 原因：直接写 block 图片 token 不匹配
  - 处理：改为“先生成 docx 再 import_tasks”链路

## 6) 实操建议

- 用户要“稳定可见图片”：**一定走 docx 导入**。
- 用户要“可编辑链接”：返回 `docx/{token}`，不要只给 `file/{token}`。
- 要减少来回沟通：导入成功后立即设置 `tenant_readable` 并返回最终链接。

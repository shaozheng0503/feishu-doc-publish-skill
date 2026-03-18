#!/usr/bin/env python3
"""
Upload local DOCX to Feishu, convert to editable online docx, and set link permission.

Usage:
  python3 import_docx_to_feishu.py \
    --app-id cli_xxx \
    --app-secret yyy \
    --file /abs/path/to/file.docx \
    --title "在线文档标题"
"""

import argparse
import os
import time
from typing import Dict

import requests


def get_token(app_id: str, app_secret: str) -> str:
    resp = requests.post(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        json={"app_id": app_id, "app_secret": app_secret},
        timeout=20,
    )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"token failed: {data}")
    return data["tenant_access_token"]


def upload_file(access_token: str, file_path: str) -> str:
    size = os.path.getsize(file_path)
    name = os.path.basename(file_path)
    with open(file_path, "rb") as f:
        files = {
            "file_name": (None, name),
            "parent_type": (None, "explorer"),
            "parent_node": (None, ""),
            "size": (None, str(size)),
            "file": (
                name,
                f,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ),
        }
        resp = requests.post(
            "https://open.feishu.cn/open-apis/drive/v1/files/upload_all",
            headers={"Authorization": f"Bearer {access_token}"},
            files=files,
            timeout=60,
        )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"upload failed: {data}")
    return data["data"]["file_token"]


def create_import_task(
    access_token: str, file_token: str, title: str, file_extension: str
) -> str:
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=utf-8",
    }
    body = {
        "file_extension": file_extension,
        "file_token": file_token,
        "type": "docx",
        "file_name": title,
        "point": {"mount_type": 1, "mount_key": ""},
    }
    resp = requests.post(
        "https://open.feishu.cn/open-apis/drive/v1/import_tasks",
        headers=headers,
        json=body,
        timeout=30,
    )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"create import task failed: {data}")
    return data["data"]["ticket"]


def poll_import(access_token: str, ticket: str, max_wait_sec: int = 120) -> Dict:
    headers = {"Authorization": f"Bearer {access_token}"}
    start = time.time()
    while time.time() - start < max_wait_sec:
        resp = requests.get(
            f"https://open.feishu.cn/open-apis/drive/v1/import_tasks/{ticket}",
            headers=headers,
            timeout=20,
        )
        data = resp.json()
        if data.get("code") != 0:
            raise RuntimeError(f"poll failed: {data}")
        result = (data.get("data") or {}).get("result") or {}
        if result.get("token"):
            return result
        time.sleep(2)
    raise TimeoutError("import polling timeout")


def set_public_permission(
    access_token: str,
    token: str,
    token_type: str,
    editable: bool = False,
) -> Dict:
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=utf-8",
    }
    if editable:
        payload = {
            "external_access": False,
            "security_entity": "anyone_can_edit",
            "comment_entity": "anyone_can_edit",
            "share_entity": "anyone",
            "link_share_entity": "tenant_editable",
            "invite_external": False,
        }
    else:
        payload = {
            "external_access": False,
            "security_entity": "anyone_can_view",
            "comment_entity": "anyone_can_view",
            "share_entity": "anyone",
            "link_share_entity": "tenant_readable",
            "invite_external": False,
        }
    resp = requests.patch(
        f"https://open.feishu.cn/open-apis/drive/v1/permissions/{token}/public",
        params={"type": token_type},
        headers=headers,
        json=payload,
        timeout=20,
    )
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"set permission failed: {data}")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description="Import local DOCX to Feishu docx.")
    parser.add_argument("--app-id", required=True)
    parser.add_argument("--app-secret", required=True)
    parser.add_argument("--file", required=True, help="Absolute path to local .docx file")
    parser.add_argument("--title", default=None, help="Target online doc title")
    parser.add_argument(
        "--editable",
        action="store_true",
        help="Set link permission to tenant editable (default readable)",
    )
    args = parser.parse_args()

    file_path = os.path.abspath(args.file)
    if not os.path.exists(file_path):
        raise FileNotFoundError(file_path)

    file_ext = os.path.splitext(file_path)[1].lstrip(".").lower() or "docx"
    title = args.title or os.path.splitext(os.path.basename(file_path))[0]

    token = get_token(args.app_id, args.app_secret)

    file_token = upload_file(token, file_path)
    set_public_permission(token, file_token, "file", editable=args.editable)

    ticket = create_import_task(token, file_token, title, file_ext)
    result = poll_import(token, ticket)

    doc_token = result["token"]
    set_public_permission(token, doc_token, "docx", editable=args.editable)

    print("UPLOAD_FILE_LINK:", f"https://feishu.cn/file/{file_token}")
    print("ONLINE_DOC_LINK:", f"https://feishu.cn/docx/{doc_token}")
    print("IMPORT_STATUS:", result.get("job_status"))
    print("IMPORT_MESSAGE:", result.get("job_error_msg"))


if __name__ == "__main__":
    main()

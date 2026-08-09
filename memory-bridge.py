#!/usr/bin/env python3
# Copyright 2026 제타포랩(zeta4lab)
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
MCP Bridge for Remote Memory Server
Converts MCP stdio protocol to HTTP API calls
"""

import sys
import json
import os
import ssl
import urllib.request
import urllib.error
import urllib.parse

# 연결 정보는 반드시 환경변수로 전달합니다.
SERVER_URL = os.environ.get("MCP_MEMORY_SERVER", "").rstrip("/")
API_TOKEN = os.environ.get("MCP_MEMORY_TOKEN", "")
# 자체 서명 인증서가 필요한 제한적인 환경에서만 명시적으로 활성화합니다.
SKIP_SSL_VERIFY = os.environ.get("MCP_SKIP_SSL_VERIFY", "false").lower() == "true"

# SSL 컨텍스트 설정
if SKIP_SSL_VERIFY:
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
else:
    ssl_context = None


def validate_configuration():
    missing = []
    if not SERVER_URL:
        missing.append("MCP_MEMORY_SERVER")
    if not API_TOKEN:
        missing.append("MCP_MEMORY_TOKEN")

    if missing:
        return f"Required environment variable(s) missing: {', '.join(missing)}"

    parsed_url = urllib.parse.urlparse(SERVER_URL)
    if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
        return "MCP_MEMORY_SERVER must be a valid HTTP(S) URL"

    return None


def send_request(method, path, data=None):
    configuration_error = validate_configuration()
    if configuration_error:
        return {"error": configuration_error}

    url = f"{SERVER_URL}{path}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode() if data else None,
        headers=headers,
        method=method
    )

    try:
        with urllib.request.urlopen(req, timeout=10, context=ssl_context) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": e.reason}
    except Exception as e:
        return {"error": str(e)}


def handle_tool_call(name, arguments):
    if name == "memory_add":
        return send_request("POST", "/memories", {
            "namespace": arguments.get("namespace", "default"),
            "memory_type": arguments.get("memory_type", "context"),
            "content": arguments["content"],
            "metadata": arguments.get("metadata", {})
        })

    elif name == "memory_search":
        query = arguments.get("query", "")
        namespace = arguments.get("namespace", "default")
        return send_request("GET", f"/memories/search?q={query}&namespace={namespace}")

    elif name == "memory_list":
        namespace = arguments.get("namespace", "default")
        memory_type = arguments.get("memory_type")
        url = f"/memories?namespace={namespace}"
        if memory_type:
            url += f"&memory_type={memory_type}"
        return send_request("GET", url)

    elif name == "memory_delete":
        memory_id = arguments["memory_id"]
        return send_request("DELETE", f"/memories/{memory_id}")

    elif name == "memory_namespaces":
        return send_request("GET", "/namespaces")

    return {"error": f"Unknown tool: {name}"}


def main():
    if SKIP_SSL_VERIFY:
        print(
            "Warning: TLS certificate verification is disabled. "
            "Use MCP_SKIP_SSL_VERIFY=true only in a trusted development environment.",
            file=sys.stderr,
        )

    tools = [
        {
            "name": "memory_add",
            "description": "Add a new memory to persistent storage. Use this to remember important context, decisions, preferences, or any information that should persist across sessions.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The content to remember"
                    },
                    "memory_type": {
                        "type": "string",
                        "enum": ["context", "decision", "preference", "code", "todo"],
                        "description": "Type of memory: context (project info), decision (choices made), preference (user preferences), code (code patterns), todo (tasks)"
                    },
                    "namespace": {
                        "type": "string",
                        "description": "Project or context namespace (default: 'default')"
                    },
                    "metadata": {
                        "type": "object",
                        "description": "Optional metadata (tags, source, etc.)"
                    }
                },
                "required": ["content", "memory_type"]
            }
        },
        {
            "name": "memory_search",
            "description": "Search memories by keyword. Use this to recall relevant context or decisions.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "namespace": {
                        "type": "string",
                        "description": "Namespace to search in (default: 'default')"
                    }
                },
                "required": ["query"]
            }
        },
        {
            "name": "memory_list",
            "description": "List memories, optionally filtered by type.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "namespace": {
                        "type": "string",
                        "description": "Namespace (default: 'default')"
                    },
                    "memory_type": {
                        "type": "string",
                        "enum": ["context", "decision", "preference", "code", "todo"],
                        "description": "Filter by memory type"
                    }
                }
            }
        },
        {
            "name": "memory_delete",
            "description": "Delete a memory by ID.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "memory_id": {
                        "type": "integer",
                        "description": "ID of the memory to delete"
                    }
                },
                "required": ["memory_id"]
            }
        },
        {
            "name": "memory_namespaces",
            "description": "List all available namespaces.",
            "inputSchema": {
                "type": "object",
                "properties": {}
            }
        }
    ]

    # MCP protocol loop
    for line in sys.stdin:
        try:
            message = json.loads(line.strip())
            method = message.get("method")
            msg_id = message.get("id")

            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {
                            "name": "memory-server",
                            "version": "1.0.0"
                        }
                    }
                }
            elif method == "tools/list":
                response = {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {"tools": tools}
                }
            elif method == "tools/call":
                tool_name = message["params"]["name"]
                arguments = message["params"].get("arguments", {})
                result = handle_tool_call(tool_name, arguments)
                response = {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(result, indent=2, default=str)
                            }
                        ]
                    }
                }
            elif method == "notifications/initialized":
                continue  # No response needed
            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "error": {"code": -32601, "message": f"Unknown method: {method}"}
                }

            print(json.dumps(response), flush=True)
        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32603, "message": str(e)}
            }
            print(json.dumps(error_response), flush=True)


if __name__ == "__main__":
    main()

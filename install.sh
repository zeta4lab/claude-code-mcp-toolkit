#!/bin/bash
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

# Claude Code MCP Toolkit 설치 스크립트

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MCP_DIR="$HOME/.claude/mcp-scripts"
MCP_CONFIG="$HOME/.mcp.json"

echo "🔧 Claude Code MCP Toolkit 설치 중..."

# 1. MCP 스크립트 디렉토리 생성
mkdir -p "$MCP_DIR"

# 2. memory-bridge.py 복사
cp "$SCRIPT_DIR/memory-bridge.py" "$MCP_DIR/"
chmod +x "$MCP_DIR/memory-bridge.py"
echo "✓ memory-bridge.py 설치 완료"

# 3. statusline.sh 복사
cp "$SCRIPT_DIR/statusline.sh" "$HOME/.claude/"
chmod +x "$HOME/.claude/statusline.sh"
echo "✓ statusline.sh 설치 완료"

# 4. ~/.mcp.json 설정
if [ -f "$MCP_CONFIG" ]; then
    echo "⚠️  $MCP_CONFIG 파일이 이미 존재합니다."
    echo "   기존 설정을 백업하고 덮어쓰시겠습니까? (y/N)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        cp "$MCP_CONFIG" "$MCP_CONFIG.backup"
        echo "   백업: $MCP_CONFIG.backup"
    else
        echo "   기존 설정 유지. 수동으로 mcp.json.example을 참고하세요."
        echo ""
        echo "✅ 설치 완료!"
        exit 0
    fi
fi

# mcp.json 생성 (경로를 절대 경로로 변환)
cat > "$MCP_CONFIG" << EOF
{
  "mcpServers": {
    "zeta": {
      "command": "python3",
      "args": ["$MCP_DIR/memory-bridge.py"]
    }
  }
}
EOF
echo "✓ $MCP_CONFIG 설정 완료"

echo ""
echo "✅ 설치 완료!"
echo ""
echo "Claude Code를 재시작하면 zeta MCP 서버가 활성화됩니다."

# Claude Code MCP Config

Claude Code에서 사용하는 MCP 서버 설정입니다.

## 구성

- **memory-bridge.py**: MCP stdio 프로토콜을 HTTP API로 변환하는 브릿지 스크립트
- **mcp.json.example**: Claude Code MCP 설정 예시

## 설치 방법

### 1. 스크립트 복사

```bash
# MCP 스크립트 디렉토리 생성
mkdir -p ~/.claude/mcp-scripts

# 스크립트 복사
cp memory-bridge.py ~/.claude/mcp-scripts/
chmod +x ~/.claude/mcp-scripts/memory-bridge.py
```

### 2. MCP 설정

`~/.mcp.json` 파일 생성:

```json
{
  "mcpServers": {
    "memo": {
      "command": "python3",
      "args": ["~/.claude/mcp-scripts/memory-bridge.py"]
    }
  }
}
```

> **참고**: `args`의 경로를 실제 사용자 홈 디렉토리로 변경하세요.
> 예: `/Users/username/.claude/mcp-scripts/memory-bridge.py`

### 3. 환경변수 설정 (선택사항)

기본 서버 대신 다른 메모리 서버를 사용하려면:

```bash
export MCP_MEMORY_SERVER="https://your-server-ip"
export MCP_MEMORY_TOKEN="your-token"
export MCP_SKIP_SSL_VERIFY="true"  # 자체 서명 인증서 사용 시
```

## 자동 설치

```bash
./install.sh
```

## 요구사항

- Python 3.x (표준 라이브러리만 사용)
- Claude Code CLI
- 메모리 서버 접근 권한 (기본: memory.example.com)

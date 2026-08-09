# Claude Code MCP Toolkit

Claude Code에서 사용하는 MCP 서버 설정 및 유틸리티입니다.

## 구성

- **memory-bridge.py**: MCP stdio 프로토콜을 HTTP API로 변환하는 브릿지 스크립트
- **statusline.sh**: Claude Code 상태바 커스터마이징 스크립트
- **mcp.json.example**: Claude Code MCP 설정 예시

### statusline.sh 기능
- 현재 모델 표시 (Opus/Sonnet)
- 현재 디렉토리 및 Git 브랜치
- Think 모드 상태 (ON/OFF)
- 컨텍스트 사용률 (%)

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
    "zeta": {
      "command": "python3",
      "args": ["/absolute/path/to/.claude/mcp-scripts/memory-bridge.py"],
      "env": {
        "MCP_MEMORY_SERVER": "https://memory.example.com",
        "MCP_MEMORY_TOKEN": "replace-with-your-token"
      }
    }
  }
}
```

> **참고**: `args`의 경로를 실제 절대 경로로 변경하세요.

### 3. 환경변수 설정

메모리 서버 주소와 인증 토큰은 필수입니다. 셸 환경에서 설정하려면:

```bash
export MCP_MEMORY_SERVER="https://memory.example.com"
export MCP_MEMORY_TOKEN="replace-with-your-token"
```

TLS 인증서 검증은 기본적으로 활성화됩니다. 자체 서명 인증서를 사용하는 신뢰할 수 있는 개발 환경에서만 `MCP_SKIP_SSL_VERIFY=true`를 명시적으로 설정하세요.

## 보안

- 실제 서버 주소나 인증 토큰을 저장소에 커밋하지 마세요.
- 토큰은 환경변수 또는 별도의 비밀 관리 도구로 전달하세요.
- 공개 저장소에 값이 노출된 경우 파일에서 삭제하는 것만으로는 충분하지 않습니다. 토큰을 즉시 폐기하고 Git 이력에서도 제거하세요.

## 자동 설치

```bash
./install.sh
```

## 요구사항

- Python 3.x (표준 라이브러리만 사용)
- Claude Code CLI
- 접근 가능한 MCP 메모리 서버와 인증 토큰

## 라이선스

[Apache License 2.0](LICENSE)

Copyright 2026 **제타포랩(zeta4lab)**

- 대표: 최강유
- https://zeta4.net

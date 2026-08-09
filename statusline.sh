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

input=$(cat)

# Extract values using jq
MODEL=$(echo "$input" | jq -r '.model.display_name // "Unknown"')
CURRENT_DIR=$(echo "$input" | jq -r '.workspace.current_dir')

# Think mode status from settings.json
THINK_STATUS=""
if [ -f "$HOME/.claude/settings.json" ]; then
    THINK_ENABLED=$(jq -r '.alwaysThinkingEnabled // false' "$HOME/.claude/settings.json")
    if [ "$THINK_ENABLED" = "true" ]; then
        THINK_STATUS=" | \033[0;32mThink:ON\033[0m"
    else
        THINK_STATUS=" | \033[0;31mThink:OFF\033[0m"
    fi
fi

# Git branch + status
GIT_INFO=""
if git -C "$CURRENT_DIR" rev-parse --git-dir > /dev/null 2>&1; then
    BRANCH=$(git -C "$CURRENT_DIR" branch --show-current 2>/dev/null)
    if [ -n "$BRANCH" ]; then
        GIT_INFO=" | $BRANCH"
        # Check for uncommitted changes
        if ! git -C "$CURRENT_DIR" diff-index --quiet HEAD -- 2>/dev/null; then
            GIT_INFO="$GIT_INFO *"
        fi
    fi
fi

# Context usage (현재 컨텍스트 창의 실제 사용률)
CONTEXT_SIZE=$(echo "$input" | jq -r '.context_window.context_window_size // 200000')
CURRENT_USAGE=$(echo "$input" | jq '.context_window.current_usage // null')

if [ "$CURRENT_USAGE" != "null" ]; then
    # 현재 컨텍스트에 있는 토큰 (입력 + 캐시)
    INPUT=$(echo "$CURRENT_USAGE" | jq -r '.input_tokens // 0')
    CACHE_CREATE=$(echo "$CURRENT_USAGE" | jq -r '.cache_creation_input_tokens // 0')
    CACHE_READ=$(echo "$CURRENT_USAGE" | jq -r '.cache_read_input_tokens // 0')
    OUTPUT=$(echo "$CURRENT_USAGE" | jq -r '.output_tokens // 0')
    CURRENT_TOKENS=$((INPUT + CACHE_CREATE + CACHE_READ + OUTPUT))
    PERCENT_USED=$((CURRENT_TOKENS * 100 / CONTEXT_SIZE))
else
    PERCENT_USED=0
fi

printf "\033[2m[%s]\033[0m \033[0;34m%s\033[0m%s%b \033[2m(%d%%)\033[0m" \
    "$MODEL" \
    "$(basename "$CURRENT_DIR")" \
    "$GIT_INFO" \
    "$THINK_STATUS" \
    "$PERCENT_USED"

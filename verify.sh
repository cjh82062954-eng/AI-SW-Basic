#!/bin/bash
# 사용법: ./scripts/verify.sh <퍼블릭IP>
PUBLIC_IP="${1:-<퍼블릭IP>}"

echo "=== [1] 외부 HTTP(80) 메인 페이지 확인 ==="
curl -i "http://${PUBLIC_IP}"

echo ""
echo "=== [2] 외부 /health 확인 ==="
curl -i "http://${PUBLIC_IP}/health"

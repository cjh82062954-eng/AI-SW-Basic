#!/bin/bash
set -e

sudo apt update -y
sudo apt install -y nginx

# 메인 페이지 (A 방식 검증용)
sudo tee /var/www/html/index.html > /dev/null <<'EOF'
<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <title>Hello Cloud</title>
</head>
<body>
  <h1>Hello Cloud! (AWS VPC + EC2 + Nginx)</h1>
  <p>Region: ap-northeast-2</p>
</body>
</html>
EOF

# /health 엔드포인트 (B 방식 검증용)
sudo tee /etc/nginx/sites-available/default > /dev/null <<'EOF'
server {
    listen 80 default_server;
    listen [::]:80 default_server;

    root /var/www/html;
    index index.html;
    server_name _;

    location / {
        try_files $uri $uri/ =404;
    }

    location = /health {
        add_header Content-Type text/plain;
        return 200 "OK\n";
    }
}
EOF

sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx

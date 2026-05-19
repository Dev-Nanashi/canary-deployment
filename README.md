# Canary Deployment — Docker + Nginx + Flask

A production-pattern canary deployment setup built with Docker Compose and Nginx weighted routing. Routes 90% of live traffic to the stable release and 10% to the canary — enabling zero-downtime rollouts with instant rollback.

---

## What This Is

Canary deployment is a risk mitigation strategy used in production systems. Instead of switching all users to a new version at once, you expose a small slice of traffic to the new release first. If it breaks, only 10% of users are affected and rollback is a one-line config change.

This project implements that pattern from scratch:

- **app-v1** — stable release
- **app-v2** — canary release with a new feature flag
- **nginx** — reverse proxy with weighted upstream routing (9:1)
- All three containers run on an isolated Docker bridge network

---

## Architecture

```
                        ┌─────────────────────┐
                        │     Nginx :80        │
                        │  upstream canary     │
                        │  weight 9 + weight 1 │
                        └────────┬─────────────┘
                                 │
                  ┌──────────────┴──────────────┐
                  │                             │
           weight=9 (90%)                 weight=1 (10%)
                  │                             │
         ┌────────▼────────┐         ┌──────────▼──────────┐
         │   app-v1:5000   │         │    app-v2:5000       │
         │  status: stable │         │  status: canary      │
         │  version: 1.0   │         │  version: 2.0        │
         └─────────────────┘         │  new_feature: active │
                                     └─────────────────────┘

All services isolated on Docker bridge network: webnet
```

---

## Project Structure

```
Canary_Deployment/
├── app_v1/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── app_v2/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── nginx/
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yaml
└── .gitignore
```

---

## Quick Start

**Prerequisites:** Docker + Docker Compose installed

```bash
git clone https://github.com/Dev-Nanashi/canary-deployment
cd canary-deployment
docker compose up --build -d
```

Hit the endpoint:

```bash
curl http://localhost/
```

---

## Testing the Traffic Split

Run 20 requests and observe the 90/10 distribution:

**Linux / macOS:**
```bash
for i in {1..20}; do curl -s http://localhost/ --no-keepalive; echo; done
```

**Windows (PowerShell):**
```powershell
1..20 | ForEach-Object {
    Invoke-RestMethod -Uri "http://localhost/" | ConvertTo-Json -Compress
}
```

**Expected output:**
```json
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "stable", "version": "1.0"}
{"status": "canary", "version": "2.0", "new_feature": "active"}
{"status": "stable", "version": "1.0"}
...
```

v2 appears roughly once every 10 requests.

---

## How the Routing Works

Nginx upstream block with weighted servers:

```nginx
upstream canary {
    server app-v1:5000 weight=9;
    server app-v2:5000 weight=1;
}
```

Weights are ratios, not percentages. `9:1` = 90% to v1, 10% to v2. To shift more traffic to v2 during a gradual rollout:

```nginx
# 75/25
server app-v1:5000 weight=3;
server app-v2:5000 weight=1;

# 50/50
server app-v1:5000 weight=1;
server app-v2:5000 weight=1;

# Full cutover
server app-v1:5000 weight=0;
server app-v2:5000 weight=1;
```

One config change + `docker compose restart nginx` = instant traffic shift, no downtime.

---

## Rollback

If v2 breaks in production, rollback is immediate:

```nginx
upstream canary {
    server app-v1:5000 weight=1;
    server app-v2:5000 weight=0;  # zero traffic to canary
}
```

```bash
docker compose restart nginx-canary
```

100% of traffic returns to v1. Zero downtime.

---

## Teardown

```bash
# Stop containers
docker compose down

# Stop and remove all built images
docker compose down --rmi all
```

---

## Stack

| Layer | Tech |
|---|---|
| Containerization | Docker, Docker Compose |
| Reverse Proxy / Load Balancer | Nginx (weighted upstream) |
| Application | Python, Flask |
| Networking | Docker bridge network (isolated) |

---

## Key Concepts Demonstrated

- **Weighted upstream routing** — Nginx distributes requests by ratio across backend servers
- **Network isolation** — app containers are not exposed to the host, only nginx is
- **depends_on** — service startup ordering to prevent nginx hitting unreachable upstreams
- **Zero-downtime deployment** — traffic shifting without stopping any container
- **Instant rollback** — single config change reverts all traffic to stable

---

*Built as part of learning Docker networking and production deployment patterns.*
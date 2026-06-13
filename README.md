# Microservices Demo

Two tiny services, deployed together with docker-compose. Built for the tech share on microservices.

## Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose v2)
- A terminal
- `curl` for testing (or use the browser / Postman)

## Project structure

```
microservices-demo/
├── docker-compose.yml          ← wires the two services together
├── users-service/              ← owns user data
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
└── orders-service/             ← owns order data, calls users-service
    ├── Dockerfile
    ├── main.py
    └── requirements.txt
```

Notice: each service is a **completely separate folder with its own dependencies and Dockerfile.** That's the whole idea.

## Start everything

```bash
docker compose up --build
```

First run takes ~1 minute to download Python and install packages. After that, restarts are seconds.

## Try it out

```bash
# users-service is on port 8001
curl http://localhost:8001/users/1
curl http://localhost:8001/users

# orders-service is on port 8002
curl http://localhost:8002/orders

# Create an order — orders-service will call users-service to validate
curl -X POST http://localhost:8002/orders \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "product": "shoes", "quantity": 2}'

# Try a user that doesn't exist — orders-service rejects it
curl -X POST http://localhost:8002/orders \
  -H "Content-Type: application/json" \
  -d '{"user_id": 999, "product": "shoes"}'
```

## The "things break" demo

In a second terminal, kill users-service:

```bash
docker compose stop users-service
```

Now try to create an order:

```bash
curl -X POST http://localhost:8002/orders \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "product": "shoes"}'
```

You'll get a `503 users-service unavailable`. This is the network-reliability problem in 5 seconds of demo. In production you'd add retries, circuit breakers, timeouts, fallback caches, etc. — all the complexity microservices buy you.

Bring it back up:

```bash
docker compose start users-service
```

## Stop everything

```bash
docker compose down
```

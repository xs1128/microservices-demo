"""
orders-service
A tiny microservice that owns order data.
It does NOT have its own copy of users — it asks users-service over the network.
This is the heart of microservices: services collaborate via APIs, not shared DBs.
"""
import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="orders-service")

# How does orders-service find users-service?
# We pass the address in via an environment variable.
# In docker-compose the hostname is just the service name: "users-service".
# In Kubernetes it would be a Service DNS name. In AWS, maybe a load balancer.
# Either way: NEVER hardcode another service's address in your code.
USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "http://localhost:8001")

# Pretend database. Each microservice owns its own data.
ORDERS: list[dict] = []


class OrderRequest(BaseModel):
    user_id: int
    product: str
    quantity: int = 1


@app.get("/health")
def health():
    return {"status": "ok", "service": "orders-service"}


@app.post("/orders")
async def create_order(order: OrderRequest):
    # Step 1: ask users-service if this user actually exists.
    # This is a NETWORK CALL. It can be slow. It can fail. It can time out.
    # Welcome to distributed systems.
    async with httpx.AsyncClient(timeout=2.0) as client:
        try:
            response = await client.get(
                f"{USERS_SERVICE_URL}/users/{order.user_id}"
            )
        except httpx.RequestError as exc:
            # users-service is down or unreachable. What now?
            # In production: retry, circuit-break, fall back to a cache, etc.
            # Here: we just fail loudly so the audience can SEE the problem.
            raise HTTPException(
                status_code=503,
                detail=f"users-service unavailable: {exc}",
            )

    if response.status_code == 404:
        raise HTTPException(status_code=400, detail="User does not exist")
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="users-service errored")

    user = response.json()

    # Step 2: actually create the order
    new_order = {
        "id": len(ORDERS) + 1,
        "user_id": user["id"],
        "user_name": user["name"],
        "product": order.product,
        "quantity": order.quantity,
    }
    ORDERS.append(new_order)
    return new_order


@app.get("/orders")
def list_orders():
    return ORDERS

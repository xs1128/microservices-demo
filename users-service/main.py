"""
users-service
A tiny microservice that owns user data.
Knows nothing about orders, products, or anything else.
"""
from fastapi import FastAPI, HTTPException

app = FastAPI(title="users-service")

# Pretend this is a database. In a real microservice, this would be
# its OWN database — not shared with any other service.
USERS = {
    1: {"id": 1, "name": "Alice",   "email": "alice@example.com"},
    2: {"id": 2, "name": "Bob",     "email": "bob@example.com"},
    3: {"id": 3, "name": "Charlie", "email": "charlie@example.com"},
}


@app.get("/health")
def health():
    """Used by Docker, Kubernetes, load balancers, etc. to know we're alive."""
    return {"status": "ok", "service": "users-service"}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="User not found")
    return USERS[user_id]


@app.get("/users")
def list_users():
    return list(USERS.values())

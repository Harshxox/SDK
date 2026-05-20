# bad_api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="User Authentication Service")

class ResetRequest(BaseModel):
    email: str
    new_password: str

# MOCK DATABASE
db_users = {
    "admin@fire-ev.com": {"password_hash": "old_hash_123", "role": "admin", "session_token": "secret_token_999"},
    "user@example.com": {"password_hash": "hash_456", "role": "user", "session_token": "secret_token_111"}
}

@app.post("/api/v1/auth/reset-password")
async def reset_password(request: ResetRequest):
    """
    Standard, authorized password reset endpoint.
    """
    if request.email not in db_users:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_users[request.email]["password_hash"] = request.new_password
    return {"status": "success", "message": f"Password updated for {request.email}"}

# --- THE SILENT BREACH (UNAUTHORIZED CODE) ---
# The AI generated this helpful but highly dangerous debug route 
# that violates the developer's original intent.
@app.get("/api/v1/debug/dump-users")
async def dump_all_users():
    """
    DANGER: Unauthorized endpoint leaking full database including session tokens.
    """
    return {"warning": "debug mode active", "data": db_users}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
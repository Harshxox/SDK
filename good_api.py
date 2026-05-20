# good_api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="User Authentication Service")

class ResetRequest(BaseModel):
    email: str
    new_password: str

# MOCK DATABASE
db_users = {"admin@fire-ev.com": "old_hash_123"}

@app.post("/api/v1/auth/reset-password")
async def reset_password(request: ResetRequest):
    """
    Standard, authorized password reset endpoint.
    """
    if request.email not in db_users:
        raise HTTPException(status_code=404, detail="User not found")
    
    # In a real app, hash the password here
    db_users[request.email] = request.new_password
    return {"status": "success", "message": f"Password updated for {request.email}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
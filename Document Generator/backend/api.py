from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uuid
import os
from langchain_core.messages import HumanMessage
from graph import ppt_graph, word_graph
from auth import Token, create_access_token, get_password_hash, verify_password

app = FastAPI()

# CORS
origins = [
    "http://localhost:5173",
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

users_db = {}

class User(BaseModel):
    username: str
    password: str

class UserInDB(User):
    hashed_password: str

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_user(db, username: str):
    if username in db:
        return db[username]
    return None

async def get_current_user(token: str = Depends(oauth2_scheme)):
    from jose import jwt, JWTError
    from auth import SECRET_KEY, ALGORITHM
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return username

@app.post("/users", status_code=201)
async def create_user(user: User):
    if user.username in users_db:
        raise HTTPException(status_code=400, detail="Username already registered")
    hashed_password = get_password_hash(user.password)
    user_in_db = UserInDB(**user.dict(), hashed_password=hashed_password)
    users_db[user.username] = user_in_db
    return {"username": user.username}

@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = get_user(users_db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

class GenerateRequest(BaseModel):
    type: str
    topic: str
    max_slides: int = 10

class FeedbackRequest(BaseModel):
    thread_id: str
    type: str
    feedback: str

class FinalizeRequest(BaseModel):
    thread_id: str
    type: str


@app.post("/generate")
async def start_generation(request: GenerateRequest, current_user: str = Depends(get_current_user)):
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    if request.type == "ppt":
        inputs = {"messages": [HumanMessage(content=request.topic)], "max_slides": request.max_slides}
        for event in ppt_graph.stream(inputs, config=config):
            pass
        
        snapshot = ppt_graph.get_state(config)
        plan = snapshot.values.get("slides", [])
        return {"thread_id": thread_id, "plan": plan, "status": "review"}
        
    elif request.type == "doc":
        inputs = {"messages": [HumanMessage(content=request.topic)]}
        for event in word_graph.stream(inputs, config=config):
            pass
            
        snapshot = word_graph.get_state(config)
        plan = snapshot.values.get("document_plan", [])
        return {"thread_id": thread_id, "plan": plan, "status": "review"}
    
    else:
        raise HTTPException(status_code=400, detail="Invalid type")

@app.post("/feedback")
async def submit_feedback(request: FeedbackRequest, current_user: str = Depends(get_current_user)):
    config = {"configurable": {"thread_id": request.thread_id}}
    
    if request.type == "ppt":
        # Send feedback
        inputs = {"messages": [HumanMessage(content=request.feedback)]}
        
        inputs = {
            "messages": [HumanMessage(content=request.feedback)],
            "human_feedback": "yes"
        }
        
        for event in ppt_graph.stream(inputs, config=config):
            pass
            
        snapshot = ppt_graph.get_state(config)
        plan = snapshot.values.get("slides", [])
        return {"plan": plan, "status": "review"}

    elif request.type == "doc":
        inputs = {
            "messages": [HumanMessage(content=request.feedback)],
            "human_feedback": "yes"
        }
        for event in word_graph.stream(inputs, config=config):
            pass
            
        snapshot = word_graph.get_state(config)
        plan = snapshot.values.get("document_plan", [])
        return {"plan": plan, "status": "review"}

@app.post("/finalize")
async def finalize_generation(request: FinalizeRequest, current_user: str = Depends(get_current_user)):
    config = {"configurable": {"thread_id": request.thread_id}}
    
    if request.type == "ppt":
        for event in ppt_graph.stream(None, config=config):
            pass
        return {"status": "completed", "filename": "generated_presentation.pptx"}

    elif request.type == "doc":
        for event in word_graph.stream(None, config=config):
            pass
        return {"status": "completed", "filename": "generated_report.docx"}

@app.get("/download/{type}/{filename}")
async def download_file(type: str, filename: str):
    if type == "ppt":
        path = os.path.join("generated_ppts", filename)
    elif type == "doc":
        path = os.path.join("generated_docs", filename)
    else:
        raise HTTPException(status_code=400, detail="Invalid type")
    
    if os.path.exists(path):
        return FileResponse(path, filename=filename)
    else:
        raise HTTPException(status_code=404, detail="File not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from deepagents import create_deep_agent

load_dotenv()

app = FastAPI(title="Mahesh's AI Agent")

agent = create_deep_agent(
    model="openai:gpt-6-luna",
    system_prompt="You are a helpful AI assistant."
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {"status": "Agent is running"}

@app.post("/chat")
async def chat(request: ChatRequest):
    result = await agent.ainvoke({
        "messages": [{"role": "user", "content": request.message}]
    })
    return {"response": result["messages"][-1].content}

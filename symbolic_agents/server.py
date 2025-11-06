"""
FastAPI server for Symbolic Agents interaction
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from symbolic_agents.automaton.models import CompiledLTS, LTS, State, Edge, Globals
from symbolic_agents.model import get_model, Model


app = FastAPI(title="Symbolic Agents API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global agent instance
agent: CompiledLTS | None = None

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    current_state: str

class InitializeRequest(BaseModel):
    model_provider: str = "groq"
    model_name: str = "openai/gpt-oss-20b"
    agent_type: str | None = None

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok", "agent_initialized": agent is not None}

def load_agent(agent_type: str | None, model_provider: str, model_name: str) -> CompiledLTS:
    """Load an agent based on type"""
    # Check environment variable if agent_type not provided
    import os
    agent_type = agent_type or os.getenv('AGENT_TYPE') or "default"
    
    if agent_type == "ecommerce":
        from symbolic_agents.examples.ecommerce_agent.agent import get_lts
        agent = get_lts()
        if model_provider != "groq" or model_name != "openai/gpt-oss-20b":
            model = get_model(model_provider, model_name)
            agent = agent.lts.compile(model)
        return agent
    else:
        start_state = State(name="START", allowed_tools=None)
        chat_state = State(name="CHAT", allowed_tools=None)
        end_state = State(name="END", allowed_tools=None)
        
        states = {
            "START": start_state,
            "CHAT": chat_state,
            "END": end_state,
        }
        
        edges = [
            Edge(edges=(start_state, chat_state)),
            Edge(edges=(chat_state, chat_state)),  # Self-loop for continuous chat
            Edge(edges=(chat_state, end_state)),
        ]
        
        globals = Globals(description="Chatbot Agent")
        
        lts = LTS(states=states, transitions=edges, globals=globals)
        
        # Compile with the specified model
        model = get_model(model_provider, model_name)
        return lts.compile(model)

@app.post("/initialize")
async def initialize_agent(request: InitializeRequest):
    """Initialize the Symbolic Agent"""
    global agent
    try:
        # Check what agent type will be used
        import os
        actual_agent_type = request.agent_type or os.getenv('AGENT_TYPE') or "default"
        
        # Load agent based on type
        agent = load_agent(request.agent_type, request.model_provider, request.model_name)
        
        return {
            "status": "initialized",
            "current_state": agent.current_state.name,
            "agent_type": actual_agent_type
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize agent: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a message to the agent and get a response"""
    global agent
    
    if agent is None:
        raise HTTPException(status_code=400, detail="Agent not initialized. Please call /initialize first.")
    
    try:
        response = agent.reply(request.message)
        current_state = agent.get_state().name
        
        return ChatResponse(
            response=response,
            current_state=current_state
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing message: {str(e)}")

@app.get("/state")
async def get_state():
    """Get the current state of the agent"""
    global agent
    
    if agent is None:
        raise HTTPException(status_code=400, detail="Agent not initialized")
    
    return {
        "current_state": agent.get_state().name,
        "state_details": {
            "name": agent.get_state().name,
            "aps": [ap.name for ap in agent.get_state().aps] if agent.get_state().aps else [],
            "allowed_tools": list(agent.get_state().allowed_tools.keys()) if agent.get_state().allowed_tools else None,
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


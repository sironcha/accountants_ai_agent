from pydantic import BaseModel

class AgentRequest(BaseModel):
    document_text: str
    query: str

class AgentResponse(BaseModel):
    answer: str
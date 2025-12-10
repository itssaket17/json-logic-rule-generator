from typing import List, Optional, Any, Dict
from pydantic import BaseModel

class GenerateRuleRequest(BaseModel):
    prompt: str
    context_docs: Optional[List[str]] = None

class KeyMapping(BaseModel):
    user_phrase: str
    mapped_to: str
    similarity: float

class GenerateRuleResponse(BaseModel):
    json_logic: Dict[str, Any]
    explanation: str
    used_keys: List[str]
    key_mappings: List[KeyMapping]
    confidence_score: float

class MappingErrorResponse(BaseModel):
    error: str
    top_suggestions: List[KeyMapping]

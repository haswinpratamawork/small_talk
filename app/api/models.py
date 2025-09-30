from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class RequestBody(BaseModel):
    session_id: str
    user_name: str
    segment_key: Optional[str] = ""
    user_state: Optional[str] = "chitchat"
    user_message: str
    product_key: Optional[str] = ""
    chat_history: List[Dict[str, Any]] = []

class ResponseData(BaseModel):
    session_id: str
    user_name: str
    replies: List[str]
    # safety_flags: Optional[List[str]] = []

class ResponseBody(BaseModel):
    status_code: int
    response_message: str
    error_message: Optional[str]=None
    data: ResponseData
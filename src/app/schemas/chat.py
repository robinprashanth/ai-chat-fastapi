from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime


class MessageBase(BaseModel):
    role: str
    content: str
    message_metadata: Optional[Dict[str, Any]] = None


class MessageCreate(MessageBase):
    pass


class Message(MessageBase):
    id: int
    conversation_id: int
    created_at: datetime
    
    # Enhanced metadata fields
    model_used: Optional[str] = None
    provider_used: Optional[str] = None
    tokens_consumed: Optional[int] = None
    cost: Optional[float] = None
    processing_time_ms: Optional[int] = None
    tool_calls: Optional[Any] = None  # Can be Dict, List, or other types
    tool_results: Optional[Any] = None  # Can be Dict, List, or other types
    error_occurred: Optional[bool] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    title: str


class ConversationCreate(ConversationBase):
    pass


class Conversation(ConversationBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    messages: List[Message] = []
    
    # Enhanced metadata for analytics
    total_messages: Optional[int] = None
    total_tokens_consumed: Optional[int] = None
    total_cost: Optional[float] = None
    primary_model_used: Optional[str] = None
    tools_used: Optional[Any] = None  # Can be List[str], Dict, or other JSON types
    conversation_summary: Optional[str] = None
    is_archived: Optional[bool] = None
    
    class Config:
        from_attributes = True


class ConversationWithAnalytics(Conversation):
    """Extended conversation schema with detailed analytics"""
    analytics: Optional[Dict[str, Any]] = None
    token_usage_summary: Optional[Dict[str, Any]] = None
    tool_usage_summary: Optional[Dict[str, Any]] = None
    cost_breakdown: Optional[Dict[str, Any]] = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    use_tools: bool = False
    model_name: Optional[str] = None  # Allow users to specify which model to use


class ChatResponse(BaseModel):
    response: str
    conversation_id: int
    message_id: int
    response_metadata: Optional[Dict[str, Any]] = None
    
    # Enhanced response metadata
    tokens_consumed: Optional[int] = None
    cost: Optional[float] = None
    model_used: Optional[str] = None
    provider_used: Optional[str] = None
    processing_time_ms: Optional[int] = None
    tools_called: Optional[List[Dict[str, Any]]] = None


class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class User(UserBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# Enhanced schemas for model management and token usage
class ModelInfo(BaseModel):
    """Information about an available model"""
    model_key: str  # e.g., "openai:gpt-4o"
    provider: str   # e.g., "openai"
    model: str      # e.g., "gpt-4o"
    max_tokens: int
    cost_per_1k_tokens: Dict[str, float]  # {"input": 0.005, "output": 0.015}


class TokenUsageInfo(BaseModel):
    """Enhanced token usage information for billing and analytics"""
    id: int
    user_id: int
    conversation_id: Optional[int]
    message_id: Optional[int]
    model_name: str
    provider: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    input_cost: float
    output_cost: float
    total_cost: float
    usage_type: str
    request_id: Optional[str] = None
    response_time_ms: Optional[int] = None
    success: Optional[bool] = None
    error_details: Optional[Dict[str, Any]] = None
    rate_limit_info: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationAnalyticsInfo(BaseModel):
    """Conversation-level analytics and insights"""
    id: int
    conversation_id: int
    user_id: int
    total_tokens: int
    total_cost: float
    message_count: int
    models_used: Optional[Dict[str, Any]] = None
    tools_used: Optional[Dict[str, Any]] = None
    average_response_time_ms: Optional[float] = None
    total_processing_time_ms: int
    user_satisfaction_score: Optional[float] = None
    error_rate: float
    first_message_at: Optional[datetime] = None
    last_message_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class UserTokenUsageSummary(BaseModel):
    """Summary of token usage for a user"""
    user_id: int
    total_tokens: int
    total_cost: float
    usage_by_model: Dict[str, Dict[str, Any]]  # Grouped by model
    usage_by_month: Dict[str, Dict[str, Any]]  # Grouped by month
    usage_by_conversation: Dict[str, Dict[str, Any]]  # Grouped by conversation


class ToolUsageInfo(BaseModel):
    """Information about tool usage in conversations"""
    tool_name: str
    total_calls: int
    success_rate: float
    average_response_time_ms: float
    total_tokens_consumed: int
    total_cost: float
    last_used: Optional[datetime] = None


class ConversationSummary(BaseModel):
    """Summary information for a conversation"""
    id: int
    title: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    total_messages: int
    total_tokens: int
    total_cost: float
    primary_model: Optional[str] = None
    tools_used: List[str] = []
    summary: Optional[str] = None

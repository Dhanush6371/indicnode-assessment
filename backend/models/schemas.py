from pydantic import BaseModel, Field
from typing import List, Optional


class QueryRequest(BaseModel):
    """User query request"""
    query: str = Field(..., min_length=1, max_length=1000)


class QueryResponse(BaseModel):
    """Response with answer and metadata"""
    answer: str
    sources: List[str]
    confidence: float
    tokens_used: int
    retrieval_time_ms: float
    generation_time_ms: float
    classification: Optional[str] = None  # SAFE, INJECTION, OUT_OF_SCOPE
    rejection_reason: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response"""
    error: str
    detail: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    index_loaded: bool
    documents_count: Optional[int] = None


class MetricsResponse(BaseModel):
    """System metrics"""
    total_queries: int
    rejected_queries: int
    avg_response_time_ms: float
    avg_confidence: float

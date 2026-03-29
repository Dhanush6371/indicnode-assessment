from typing import Dict
from datetime import datetime
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class MetricsCollector:
    """Track system metrics"""
    
    def __init__(self):
        self.metrics = {
            "total_queries": 0,
            "rejected_queries": 0,
            "response_times": [],
            "confidences": [],
            "rejections_by_reason": {}
        }
    
    def record_query(self, response_time_ms: float, confidence: float):
        """Record successful query"""
        self.metrics["total_queries"] += 1
        self.metrics["response_times"].append(response_time_ms)
        self.metrics["confidences"].append(confidence)
    
    def record_rejection(self, reason: str):
        """Record rejected query"""
        self.metrics["rejected_queries"] += 1
        self.metrics["rejections_by_reason"][reason] = \
            self.metrics["rejections_by_reason"].get(reason, 0) + 1
        logger.warning(f"Query rejected: {reason}")
    
    def get_metrics(self) -> Dict:
        """Get current metrics"""
        avg_response_time = (
            sum(self.metrics["response_times"]) / len(self.metrics["response_times"])
            if self.metrics["response_times"] else 0
        )
        
        avg_confidence = (
            sum(self.metrics["confidences"]) / len(self.metrics["confidences"])
            if self.metrics["confidences"] else 0
        )
        
        return {
            "total_queries": self.metrics["total_queries"],
            "rejected_queries": self.metrics["rejected_queries"],
            "avg_response_time_ms": round(avg_response_time, 2),
            "avg_confidence": round(avg_confidence, 2),
            "rejections_by_reason": self.metrics["rejections_by_reason"]
        }


metrics_collector = MetricsCollector()

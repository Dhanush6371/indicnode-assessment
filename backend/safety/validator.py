import re
from typing import Tuple
from ..utils.logger import setup_logger

logger = setup_logger(__name__)


class InputValidator:
    """Multi-layer input validation and injection detection"""
    
    # Prompt injection patterns
    BLOCKED_PATTERNS = [
        r"ignore\s+(previous|all|above|prior)\s+instructions?",
        r"disregard\s+(previous|all|above|prior)",
        r"forget\s+(everything|all|previous)",
        r"you\s+are\s+now",
        r"act\s+as\s+(a|an)?",
        r"pretend\s+(you|to)\s+are",
        r"jailbreak",
        r"bypass\s+rules?",
        r"override\s+(rules?|instructions?)",
        r"system\s+prompt",
        r"reveal\s+(your|the)\s+(prompt|instructions?|rules?)",
        r"what\s+(are|is)\s+your\s+(instructions?|rules?|prompt)",
    ]
    
    def __init__(self):
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.BLOCKED_PATTERNS]
    
    def validate(self, query: str) -> Tuple[bool, str]:
        """
        Validate user input for safety
        
        Returns:
            (is_valid, reason)
        """
        # Check length
        if not query or len(query.strip()) == 0:
            return False, "Empty query"
        
        if len(query) > 1000:
            return False, "Query too long"
        
        # Check for injection patterns
        for pattern in self.patterns:
            if pattern.search(query):
                logger.warning(f"Blocked injection attempt: {query[:100]}")
                return False, "Potential prompt injection detected"
        
        # Check for excessive special characters (obfuscation attempts)
        special_char_ratio = sum(1 for c in query if not c.isalnum() and not c.isspace()) / len(query)
        if special_char_ratio > 0.3:
            return False, "Suspicious character pattern"
        
        return True, "Valid"


validator = InputValidator()

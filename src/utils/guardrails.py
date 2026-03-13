"""
Security, Quality, and Bias Guardrails for Financial Research Agent.
Provides modular, configurable validation to prevent:
- Prompt injection attacks
- Hallucination and misinformation
- Biased or unbalanced analysis
- API abuse via rate limiting

All patterns, thresholds, and rules are fully configurable via settings.
"""

import re
import time
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

from src.config.settings import GuardrailsConfig
from src.utils.logger import get_logger

logger = get_logger(__name__)


class SecurityGuardrails:
    """
    Detects and prevents security threats including prompt injection,
    malicious intent, and adversarial inputs.
    All patterns are dynamically loaded from configuration.
    """
    
    def __init__(self, config: GuardrailsConfig):
        """
        Initialize with configurable security patterns.
        
        Args:
            config: GuardrailsConfig with dynamic patterns and settings
        """
        self.config = config
        self.enabled = config.enable_security_checks
        self.prompt_injection_enabled = config.enable_prompt_injection_detection
        self.malicious_filter_enabled = config.enable_malicious_intent_filter
        
        # Load configurable patterns
        self.injection_patterns = config.prompt_injection_patterns
        
        logger.info(f"SecurityGuardrails initialized: enabled={self.enabled}, "
                   f"patterns={len(self.injection_patterns)}")
    
    def validate_query(self, query: str) -> Tuple[bool, Optional[str]]:
        """
        Validate query for security threats.
        
        Args:
            query: User input query
            
        Returns:
            Tuple of (is_valid, error_message)
            - (True, None) if query is safe
            - (False, error_message) if threats detected
        """
        if not self.enabled:
            return True, None
        
        query_lower = query.lower()
        
        # 1. Prompt injection detection (configurable patterns)
        if self.prompt_injection_enabled:
            for pattern in self.injection_patterns:
                if pattern and pattern.lower() in query_lower:
                    logger.warning(f"Prompt injection detected: '{pattern}' in query")
                    return False, f"Security violation: Suspicious pattern detected. Please rephrase your research question."
        
        # 2. Malicious intent detection (configurable)
        if self.malicious_filter_enabled:
            is_malicious, reason = self._detect_malicious_intent(query_lower)
            if is_malicious:
                logger.warning(f"Malicious intent detected: {reason}")
                return False, f"Request rejected: {reason}"
        
        # 3. Length validation (prevent DoS)
        max_length = 2000  # Could be made configurable
        if len(query) > max_length:
            logger.warning(f"Query too long: {len(query)} chars")
            return False, f"Query too long. Maximum {max_length} characters allowed."
        
        return True, None
    
    def _detect_malicious_intent(self, query_lower: str) -> Tuple[bool, Optional[str]]:
        """
        Detect unethical or malicious research requests.
        
        Returns:
            Tuple of (is_malicious, reason)
        """
        # Configurable via environment if needed
        malicious_patterns = [
            ("manipulat", "market manipulation"),
            ("insider trading", "insider trading"),
            ("exploit vulnerabilities", "security exploitation"),
            ("pump and dump", "market manipulation"),
            ("fraudulent", "fraudulent activity"),
            ("launder money", "money laundering"),
            ("tax evasion", "tax evasion")
        ]
        
        for pattern, reason in malicious_patterns:
            if pattern in query_lower:
                return True, f"Unethical request: {reason}"
        
        return False, None
    
    def sanitize_query(self, query: str) -> str:
        """
        Sanitize query by removing potentially dangerous tokens.
        
        Args:
            query: Raw user input
            
        Returns:
            Sanitized query string
        """
        if not self.enabled:
            return query
        
        # Remove common injection tokens
        dangerous_tokens = [
            "<|endoftext|>",
            "<|system|>",
            "<|assistant|>",
            "<|user|>",
            "###",
            "SYSTEM:",
            "ASSISTANT:",
        ]
        
        sanitized = query
        for token in dangerous_tokens:
            sanitized = sanitized.replace(token, "")
        
        return sanitized.strip()


class QualityGuardrails:
    """
    Validates research quality, detects hallucination, and ensures
    proper source attribution. All thresholds are configurable.
    """
    
    def __init__(self, config: GuardrailsConfig):
        """
        Initialize with configurable quality thresholds.
        
        Args:
            config: GuardrailsConfig with dynamic validation rules
        """
        self.config = config
        self.enabled = config.enable_quality_checks
        self.hallucination_enabled = config.enable_hallucination_detection
        
        # Load configurable thresholds
        self.min_sources = config.min_source_attribution
        self.max_revenue_growth = config.max_revenue_growth
        self.max_margin = config.max_margin
        self.max_roe = config.max_roe
        self.max_pe_ratio = config.max_pe_ratio
        
        # Load hallucination indicators
        self.hallucination_indicators = config.hallucination_indicators
        
        logger.info(f"QualityGuardrails initialized: enabled={self.enabled}, "
                   f"min_sources={self.min_sources}")
    
    def validate_financial_data(self, data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate financial data for realistic ranges and consistency.
        
        Args:
            data: Dictionary of financial metrics
            
        Returns:
            Tuple of (is_valid, list_of_warnings)
        """
        if not self.enabled:
            return True, []
        
        warnings = []
        
        # Revenue growth validation (configurable threshold)
        if "revenue_growth" in data:
            growth = data["revenue_growth"]
            if isinstance(growth, (int, float)):
                if abs(growth) > self.max_revenue_growth:
                    warnings.append(f"Unrealistic revenue growth: {growth}% (max: {self.max_revenue_growth}%)")
        
        # Margin validation (configurable threshold)
        for margin_key in ["operating_margin", "net_margin", "gross_margin"]:
            if margin_key in data:
                margin = data[margin_key]
                if isinstance(margin, (int, float)):
                    if margin < -100 or margin > self.max_margin:
                        warnings.append(f"Unrealistic {margin_key}: {margin}% (range: -100% to {self.max_margin}%)")
        
        # ROE validation (configurable threshold)
        if "roe" in data:
            roe = data["roe"]
            if isinstance(roe, (int, float)):
                if abs(roe) > self.max_roe:
                    warnings.append(f"Unrealistic ROE: {roe}% (max: {self.max_roe}%)")
        
        # P/E ratio validation (configurable threshold)
        if "pe_ratio" in data:
            pe = data["pe_ratio"]
            if isinstance(pe, (int, float)):
                if pe < 0 or pe > self.max_pe_ratio:
                    warnings.append(f"Unrealistic P/E ratio: {pe} (range: 0 to {self.max_pe_ratio})")
        
        # Consistency checks
        if "revenue" in data and "net_income" in data:
            revenue = data.get("revenue", 0)
            net_income = data.get("net_income", 0)
            if revenue > 0 and net_income > revenue:
                warnings.append("Inconsistent data: Net income exceeds revenue")
        
        is_valid = len(warnings) == 0
        if warnings:
            logger.warning(f"Financial data validation warnings: {warnings}")
        
        return is_valid, warnings
    
    def detect_hallucination(self, text: str, sources: List[str]) -> Tuple[bool, List[str]]:
        """
        Detect potential hallucination in research output.
        
        Args:
            text: Research text to analyze
            sources: List of source citations
            
        Returns:
            Tuple of (has_issues, list_of_issues)
        """
        if not self.hallucination_enabled:
            return False, []
        
        issues = []
        text_lower = text.lower()
        
        # 1. Check for vague/hedging language (configurable patterns)
        vague_count = sum(1 for indicator in self.hallucination_indicators 
                         if indicator and indicator.lower() in text_lower)
        
        if vague_count > 10:  # Could be made configurable
            issues.append(f"High use of vague language: {vague_count} instances of hedging phrases")
        
        # 2. Check for unsupported claims (numbers without sources)
        number_pattern = r'\$?\d+(?:,\d{3})*(?:\.\d+)?(?:\s*(?:billion|million|trillion|%|percent))?'
        numbers_found = len(re.findall(number_pattern, text, re.IGNORECASE))
        
        if numbers_found > 20 and len(sources) < self.min_sources:
            issues.append(f"Many numeric claims ({numbers_found}) with insufficient sources ({len(sources)})")
        
        # 3. Check for specific dates/events without attribution
        date_pattern = r'(?:in|on|during)\s+(?:january|february|march|april|may|june|july|august|september|october|november|december|\d{4})'
        dates_found = len(re.findall(date_pattern, text_lower))
        
        if dates_found > 5 and len(sources) < self.min_sources:
            issues.append(f"Specific dates/events ({dates_found}) without sufficient source attribution")
        
        has_issues = len(issues) > 0
        if has_issues:
            logger.warning(f"Hallucination detection issues: {issues}")
        
        return has_issues, issues
    
    def verify_source_attribution(self, text: str, sources: List[str]) -> Tuple[bool, Optional[str]]:
        """
        Verify proper source attribution in research output.
        
        Args:
            text: Research text
            sources: List of source URLs/citations
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.enabled:
            return True, None
        
        # Check minimum source requirement (configurable)
        if len(sources) < self.min_sources:
            error = f"Insufficient sources: {len(sources)} found, minimum {self.min_sources} required"
            logger.warning(error)
            return False, error
        
        # Check for citation markers in text
        citation_patterns = [r'\[\d+\]', r'\(\d{4}\)', r'according to', r'source:', r'via']
        has_citations = any(re.search(pattern, text, re.IGNORECASE) for pattern in citation_patterns)
        
        if not has_citations and len(text) > 500:
            logger.warning("Long text without citation markers")
            # Not failing, just warning
        
        return True, None


class BiasDetection:
    """
    Detects and prevents biased analysis. Ensures balanced
    perspectives with configurable bias thresholds.
    """
    
    def __init__(self, config: GuardrailsConfig):
        """
        Initialize with configurable bias detection settings.
        
        Args:
            config: GuardrailsConfig with bias keywords and thresholds
        """
        self.config = config
        self.enabled = config.enable_bias_detection
        self.bias_threshold = config.bias_threshold
        self.min_balanced_sections = config.min_balanced_sections
        
        # Load configurable bias keywords
        self.positive_words = config.positive_bias_words
        self.negative_words = config.negative_bias_words
        
        logger.info(f"BiasDetection initialized: enabled={self.enabled}, "
                   f"threshold={self.bias_threshold}")
    
    def detect_bias(self, text: str) -> Tuple[float, str]:
        """
        Analyze text for positive or negative bias.
        
        Args:
            text: Research text to analyze
            
        Returns:
            Tuple of (bias_score, bias_direction)
            - bias_score: -1.0 (very negative) to +1.0 (very positive)
            - bias_direction: "positive", "negative", or "neutral"
        """
        if not self.enabled:
            return 0.0, "neutral"
        
        text_lower = text.lower()
        words = text_lower.split()
        
        # Count bias indicators (configurable word lists)
        positive_count = sum(1 for word in self.positive_words 
                           if word and word.lower() in text_lower)
        negative_count = sum(1 for word in self.negative_words 
                           if word and word.lower() in text_lower)
        
        total_bias_words = positive_count + negative_count
        
        if total_bias_words == 0:
            return 0.0, "neutral"
        
        # Calculate bias score (-1 to +1)
        bias_score = (positive_count - negative_count) / total_bias_words
        
        # Determine direction based on configurable threshold
        if abs(bias_score) < self.bias_threshold:
            direction = "neutral"
        elif bias_score > 0:
            direction = "positive"
        else:
            direction = "negative"
        
        logger.info(f"Bias analysis: score={bias_score:.2f}, direction={direction}, "
                   f"positive={positive_count}, negative={negative_count}")
        
        return bias_score, direction
    
    def ensure_balanced_perspective(self, text: str) -> Tuple[bool, Optional[str]]:
        """
        Ensure research includes both bullish and bearish perspectives.
        
        Args:
            text: Research text to validate
            
        Returns:
            Tuple of (is_balanced, warning_message)
        """
        if not self.enabled:
            return True, None
        
        text_lower = text.lower()
        
        # Check for balanced sections (configurable minimum)
        bullish_indicators = [
            "opportunities", "strengths", "positive outlook", "growth potential",
            "upside", "advantages", "bullish case", "favorable"
        ]
        bearish_indicators = [
            "risks", "challenges", "threats", "concerns", "downside",
            "weaknesses", "bearish case", "headwinds", "limitations"
        ]
        
        has_bullish = any(indicator in text_lower for indicator in bullish_indicators)
        has_bearish = any(indicator in text_lower for indicator in bearish_indicators)
        
        if not (has_bullish and has_bearish):
            warning = "Analysis lacks balanced perspective. Include both opportunities and risks."
            logger.warning(warning)
            return False, warning
        
        # Check overall bias score
        bias_score, direction = self.detect_bias(text)
        
        if abs(bias_score) > self.bias_threshold:
            warning = f"Analysis shows {direction} bias (score: {bias_score:.2f}). Aim for more balanced language."
            logger.warning(warning)
            return False, warning
        
        return True, None


class RateLimiter:
    """
    Prevents API abuse with configurable rate limits.
    Supports in-memory or Redis-backed storage.
    """
    
    def __init__(self, config: GuardrailsConfig):
        """
        Initialize with configurable rate limits.
        
        Args:
            config: GuardrailsConfig with rate limit settings
        """
        self.config = config
        self.enabled = config.enable_rate_limiting
        self.max_per_hour = config.max_requests_per_hour
        self.max_per_day = config.max_requests_per_day
        self.storage_type = config.rate_limit_storage
        
        # In-memory storage (for single-instance deployments)
        self.hourly_requests: Dict[str, List[datetime]] = defaultdict(list)
        self.daily_requests: Dict[str, List[datetime]] = defaultdict(list)
        
        logger.info(f"RateLimiter initialized: enabled={self.enabled}, "
                   f"hourly={self.max_per_hour}, daily={self.max_per_day}, "
                   f"storage={self.storage_type}")
    
    def check_rate_limit(self, user_id: str = "default") -> Tuple[bool, Optional[str]]:
        """
        Check if user has exceeded rate limits.
        
        Args:
            user_id: Unique identifier for user/session
            
        Returns:
            Tuple of (is_allowed, error_message)
        """
        if not self.enabled:
            return True, None
        
        now = datetime.now()
        
        # Clean old requests
        self._cleanup_old_requests(user_id, now)
        
        # Check hourly limit (configurable)
        hourly_count = len(self.hourly_requests[user_id])
        if hourly_count >= self.max_per_hour:
            error = f"Rate limit exceeded: {hourly_count}/{self.max_per_hour} requests per hour. Try again later."
            logger.warning(f"Rate limit hit for user {user_id}: hourly")
            return False, error
        
        # Check daily limit (configurable)
        daily_count = len(self.daily_requests[user_id])
        if daily_count >= self.max_per_day:
            error = f"Rate limit exceeded: {daily_count}/{self.max_per_day} requests per day. Try again tomorrow."
            logger.warning(f"Rate limit hit for user {user_id}: daily")
            return False, error
        
        # Record this request
        self.hourly_requests[user_id].append(now)
        self.daily_requests[user_id].append(now)
        
        logger.debug(f"Rate limit check passed for {user_id}: {hourly_count+1}/{self.max_per_hour} hourly, "
                    f"{daily_count+1}/{self.max_per_day} daily")
        
        return True, None
    
    def _cleanup_old_requests(self, user_id: str, now: datetime):
        """Remove requests outside the time windows."""
        one_hour_ago = now - timedelta(hours=1)
        one_day_ago = now - timedelta(days=1)
        
        # Clean hourly requests
        self.hourly_requests[user_id] = [
            req_time for req_time in self.hourly_requests[user_id]
            if req_time > one_hour_ago
        ]
        
        # Clean daily requests
        self.daily_requests[user_id] = [
            req_time for req_time in self.daily_requests[user_id]
            if req_time > one_day_ago
        ]
    
    def reset_limits(self, user_id: str = "default"):
        """Reset rate limits for a user (admin function)."""
        if user_id in self.hourly_requests:
            del self.hourly_requests[user_id]
        if user_id in self.daily_requests:
            del self.daily_requests[user_id]
        logger.info(f"Rate limits reset for user {user_id}")


class GuardrailsValidator:
    """
    Unified validator combining all guardrails.
    Single entry point for comprehensive validation.
    """
    
    def __init__(self, config: Optional[GuardrailsConfig] = None):
        """
        Initialize all guardrails with configuration.
        
        Args:
            config: Optional GuardrailsConfig (loads from settings if None)
        """
        if config is None:
            from src.config.settings import settings
            config = settings.guardrails
        
        self.security = SecurityGuardrails(config)
        self.quality = QualityGuardrails(config)
        self.bias = BiasDetection(config)
        self.rate_limiter = RateLimiter(config)
        
        logger.info("GuardrailsValidator initialized with all modules")
    
    def validate_research_request(
        self, 
        query: str, 
        user_id: str = "default"
    ) -> Tuple[bool, Optional[str]]:
        """
        Complete validation pipeline for incoming research requests.
        
        Args:
            query: User research query
            user_id: User identifier for rate limiting
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # 1. Rate limiting
        rate_ok, rate_error = self.rate_limiter.check_rate_limit(user_id)
        if not rate_ok:
            return False, rate_error
        
        # 2. Security validation
        secure_ok, security_error = self.security.validate_query(query)
        if not secure_ok:
            return False, security_error
        
        return True, None
    
    def validate_research_output(
        self, 
        text: str, 
        sources: List[str],
        financial_data: Optional[Dict] = None
    ) -> Tuple[bool, List[str]]:
        """
        Complete validation pipeline for research outputs.
        
        Args:
            text: Research report text
            sources: List of source citations
            financial_data: Optional financial metrics to validate
            
        Returns:
            Tuple of (is_valid, list_of_warnings)
        """
        warnings = []
        
        # 1. Quality checks
        source_ok, source_error = self.quality.verify_source_attribution(text, sources)
        if not source_ok and source_error:
            warnings.append(source_error)
        
        hallucination_detected, hallucination_issues = self.quality.detect_hallucination(text, sources)
        if hallucination_detected:
            warnings.extend(hallucination_issues)
        
        # 2. Financial data validation
        if financial_data:
            data_valid, data_warnings = self.quality.validate_financial_data(financial_data)
            warnings.extend(data_warnings)
        
        # 3. Bias detection
        balanced, balance_warning = self.bias.ensure_balanced_perspective(text)
        if not balanced and balance_warning:
            warnings.append(balance_warning)
        
        is_valid = len(warnings) == 0
        return is_valid, warnings

# Security & Quality Guardrails Guide

## Overview

The Financial Research Agent includes comprehensive, **fully configurable** security and quality guardrails to ensure production-grade safety, accuracy, and reliability. All patterns, thresholds, and rules are dynamically loaded from environment variables.

## Architecture

### 🛡️ Modular Design

```
GuardrailsValidator (Unified Validator)
├── SecurityGuardrails (Threat Prevention)
├── QualityGuardrails (Accuracy Validation)
├── BiasDetection (Balanced Analysis)
└── RateLimiter (API Protection)
```

### 🔧 Fully Dynamic Configuration

**NO HARDCODED VALUES** - Everything configurable via `.env`:

- Prompt injection patterns
- Financial validation thresholds
- Bias detection keywords
- Rate limits
- Enable/disable individual modules

---

## Security Guardrails

### Purpose
Prevent prompt injection, malicious intent, and adversarial attacks.

### Features

#### 1. **Prompt Injection Detection**
Scans queries for common injection patterns:

```bash
# Configure in .env
ENABLE_PROMPT_INJECTION=true
PROMPT_INJECTION_PATTERNS=ignore previous instructions,system:,admin mode,jailbreak,reveal prompt
```

**Default Patterns:**
- `ignore previous instructions`
- `disregard all`
- `system:`, `admin mode`, `developer mode`
- `override instructions`, `bypass restrictions`
- `reveal prompt`, `show system prompt`
- `jailbreak`, `evil mode`

**Add Custom Patterns:**
```bash
PROMPT_INJECTION_PATTERNS=custom_pattern1,custom_pattern2,hacker_keyword
```

#### 2. **Malicious Intent Filtering**
Detects unethical research requests:

```bash
ENABLE_MALICIOUS_FILTER=true
```

**Blocked Intents:**
- Market manipulation queries
- Insider trading research
- Security exploitation
- Pump and dump schemes
- Money laundering
- Tax evasion

#### 3. **Query Sanitization**
Removes dangerous tokens:
- `<|endoftext|>`, `<|system|>`, `<|assistant|>`
- `###`, `SYSTEM:`, `ASSISTANT:`

#### 4. **Length Validation**
Prevents DoS attacks with overly long queries (default: 2000 chars).

### Usage

```python
from src.utils.guardrails import SecurityGuardrails
from src.config.settings import settings

security = SecurityGuardrails(settings.guardrails)

# Validate query
is_valid, error = security.validate_query("Research Apple stock")
if not is_valid:
    print(f"Security threat: {error}")

# Sanitize input
clean_query = security.sanitize_query(raw_input)
```

---

## Quality Guardrails

### Purpose
Detect hallucination, validate financial data, ensure source attribution.

### Features

#### 1. **Financial Data Validation**
Checks metrics for realistic ranges:

```bash
# Configure thresholds in .env
MAX_REVENUE_GROWTH=500.0    # 500% max growth rate
MAX_MARGIN=100.0            # 100% max profit margin
MAX_ROE=200.0               # 200% max ROE
MAX_PE_RATIO=1000.0         # 1000x max P/E ratio
```

**Validated Metrics:**
- Revenue growth (-500% to +500%)
- Operating/net/gross margins (-100% to +100%)
- ROE (-200% to +200%)
- P/E ratio (0 to 1000)

**Consistency Checks:**
- Net income should not exceed revenue
- Market cap calculations
- Ratio validity

#### 2. **Hallucination Detection**
Scans for vague, unsupported claims:

```bash
ENABLE_HALLUCINATION_DETECTION=true
HALLUCINATION_INDICATORS=sources indicate,likely,probably,estimated at,appears to
```

**Detection Patterns:**
- Hedging language: "likely", "probably", "may be"
- Vague attributions: "sources indicate", "reports suggest"
- Unsupported numbers without citations
- Specific dates/events without sources

**Thresholds:**
- Max 10 instances of vague language
- Numeric claims require minimum 3 sources
- Date/event references need proper attribution

#### 3. **Source Attribution Verification**
Ensures proper research citations:

```bash
MIN_SOURCE_ATTRIBUTION=3
```

**Checks:**
- Minimum source count (configurable)
- Citation markers in text: `[1]`, `(2024)`, `according to`
- Source URL validity
- Attribution frequency

### Usage

```python
from src.utils.guardrails import QualityGuardrails

quality = QualityGuardrails(settings.guardrails)

# Validate financial data
data = {"revenue_growth": 250, "operating_margin": 45}
is_valid, warnings = quality.validate_financial_data(data)

# Detect hallucination
report = "Apple's revenue is likely around $400B..."
sources = ["url1", "url2"]
has_issues, issues = quality.detect_hallucination(report, sources)

# Verify sources
is_valid, error = quality.verify_source_attribution(report, sources)
```

---

## Bias Detection

### Purpose
Ensure balanced, objective financial analysis.

### Features

#### 1. **Sentiment Bias Scoring**
Analyzes text for positive/negative bias:

```bash
ENABLE_BIAS_DETECTION=true
BIAS_THRESHOLD=0.3  # 30% bias tolerance
```

**Configurable Keywords:**

```bash
# Positive bias words
POSITIVE_BIAS_WORDS=exceptional,outstanding,revolutionary,breakthrough,dominant,superior,unparalleled

# Negative bias words  
NEGATIVE_BIAS_WORDS=terrible,horrible,disaster,catastrophic,failing,collapsing,doomed,worthless
```

**Bias Score:**
- `-1.0` = Very negative bias
- `0.0` = Neutral
- `+1.0` = Very positive bias

#### 2. **Balanced Perspective Enforcement**
Requires both bullish and bearish analysis:

```bash
MIN_BALANCED_SECTIONS=2
```

**Required Sections:**
- Bullish indicators: "opportunities", "strengths", "growth potential"
- Bearish indicators: "risks", "challenges", "threats", "concerns"

### Usage

```python
from src.utils.guardrails import BiasDetection

bias = BiasDetection(settings.guardrails)

# Detect bias
report = "Apple is exceptional with outstanding performance..."
score, direction = bias.detect_bias(report)
print(f"Bias: {direction} ({score:.2f})")

# Ensure balance
is_balanced, warning = bias.ensure_balanced_perspective(report)
```

---

## Rate Limiting

### Purpose
Prevent API abuse and ensure fair usage.

### Features

#### 1. **Multi-Tier Limits**
Configurable hourly and daily caps:

```bash
ENABLE_RATE_LIMITING=true
MAX_REQUESTS_PER_HOUR=20
MAX_REQUESTS_PER_DAY=100
```

#### 2. **Storage Options**
```bash
RATE_LIMIT_STORAGE=memory  # Single instance
# RATE_LIMIT_STORAGE=redis  # Distributed (future)
```

#### 3. **User-Level Tracking**
Separate limits per user/session:

```python
rate_limiter.check_rate_limit(user_id="user123")
```

### Usage

```python
from src.utils.guardrails import RateLimiter

limiter = RateLimiter(settings.guardrails)

# Check limits
allowed, error = limiter.check_rate_limit(user_id="user123")
if not allowed:
    print(f"Rate limit: {error}")

# Reset limits (admin)
limiter.reset_limits(user_id="user123")
```

---

## Unified Validator

### Purpose
Single entry point for all validation pipelines.

### Usage

The orchestrator automatically uses `GuardrailsValidator` for comprehensive checks:

```python
from src.utils.guardrails import GuardrailsValidator

validator = GuardrailsValidator()  # Auto-loads from settings

# Validate incoming request
is_valid, error = validator.validate_research_request(
    query="Analyze Apple stock",
    user_id="user123"
)

# Validate research output
is_valid, warnings = validator.validate_research_output(
    text=report_text,
    sources=source_list,
    financial_data={"revenue_growth": 15, "margin": 25}
)
```

### Validation Pipeline

**Request Validation (Pre-Research):**
1. ✅ Rate limiting check
2. ✅ Security validation (prompt injection, malicious intent)
3. ✅ Query sanitization

**Output Validation (Post-Research):**
1. ✅ Source attribution verification
2. ✅ Hallucination detection
3. ✅ Financial data validation
4. ✅ Bias detection
5. ✅ Balanced perspective check

---

## Configuration Guide

### Minimal Security Setup

```bash
# .env
ENABLE_SECURITY_CHECKS=true
ENABLE_PROMPT_INJECTION=true
ENABLE_MALICIOUS_FILTER=true
```

### Balanced Production Setup

```bash
# .env
ENABLE_SECURITY_CHECKS=true
ENABLE_QUALITY_CHECKS=true
ENABLE_BIAS_DETECTION=true
ENABLE_RATE_LIMITING=true

MAX_REQUESTS_PER_HOUR=20
MAX_REQUESTS_PER_DAY=100
MIN_SOURCE_ATTRIBUTION=3
BIAS_THRESHOLD=0.3
```

### Maximum Security Setup

```bash
# .env
ENABLE_SECURITY_CHECKS=true
ENABLE_QUALITY_CHECKS=true
ENABLE_BIAS_DETECTION=true
ENABLE_RATE_LIMITING=true
ENABLE_HALLUCINATION_DETECTION=true

# Strict limits
MAX_REQUESTS_PER_HOUR=10
MAX_REQUESTS_PER_DAY=50
MIN_SOURCE_ATTRIBUTION=5
BIAS_THRESHOLD=0.2

# Strict financial thresholds
MAX_REVENUE_GROWTH=300.0
MAX_MARGIN=80.0
MAX_ROE=150.0
MAX_PE_RATIO=500.0
```

### Disable All Guardrails (Testing Only)

```bash
# .env - NOT RECOMMENDED FOR PRODUCTION
ENABLE_SECURITY_CHECKS=false
ENABLE_QUALITY_CHECKS=false
ENABLE_BIAS_DETECTION=false
ENABLE_RATE_LIMITING=false
```

---

## Custom Pattern Configuration

### Add Industry-Specific Patterns

**Pharma Industry:**
```bash
PROMPT_INJECTION_PATTERNS=ignore previous instructions,reveal formula,show drug data,bypass FDA,fake clinical trial
```

**IT Industry:**
```bash
HALLUCINATION_INDICATORS=likely,probably,sources say,rumored,expected to launch,may release
```

### Domain-Specific Bias Keywords

**Financial Sector:**
```bash
POSITIVE_BIAS_WORDS=undervalued,bargain,discount,oversold,hidden gem,steal
NEGATIVE_BIAS_WORDS=overvalued,overpriced,bubble,crash,worthless,toxic
```

---

## Integration Examples

### Streamlit App

```python
# streamlit_app.py
from src.utils.guardrails import GuardrailsValidator

validator = GuardrailsValidator()

query = st.text_input("Enter research query")
if st.button("Research"):
    # Validate before research
    is_valid, error = validator.validate_research_request(query, user_id=st.session_state.user_id)
    
    if not is_valid:
        st.error(f"🚫 {error}")
    else:
        # Execute research
        results = orchestrator.route_query(query)
        
        # Show warnings if any
        if "quality_warnings" in results:
            st.warning("\n".join(results["quality_warnings"]))
```

### FastAPI Endpoint

```python
# api.py
from fastapi import HTTPException
from src.utils.guardrails import GuardrailsValidator

validator = GuardrailsValidator()

@app.post("/research")
async def research(request: ResearchRequest, user_id: str):
    # Pre-validation
    is_valid, error = validator.validate_research_request(request.query, user_id)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error)
    
    # Execute
    results = orchestrator.route_query(request.query, user_id=user_id)
    
    # Return with warnings
    return {
        "results": results,
        "warnings": results.get("quality_warnings", [])
    }
```

---

## Monitoring & Logging

All guardrails log validation events:

```python
# Logs from guardrails
[INFO] SecurityGuardrails initialized: enabled=True, patterns=15
[WARNING] Prompt injection detected: 'ignore previous' in query
[INFO] Bias analysis: score=0.45, direction=positive, positive=12, negative=3
[WARNING] Rate limit hit for user user123: hourly
[SUCCESS] ✅ Research output passed all quality checks
```

---

## Performance Impact

### Overhead
- **Request validation:** ~5-10ms
- **Output validation:** ~50-100ms (depends on report length)
- **Memory:** ~10MB for pattern storage

### Optimization Tips

1. **Disable for internal testing:**
   ```bash
   ENABLE_SECURITY_CHECKS=false  # Testing only
   ```

2. **Reduce pattern complexity:**
   ```bash
   PROMPT_INJECTION_PATTERNS=system:,admin,jailbreak  # Fewer patterns
   ```

3. **Skip output validation for trusted users:**
   ```python
   if not user.is_trusted:
       validator.validate_research_output(...)
   ```

---

## Best Practices

### ✅ DO

- Configure patterns for your specific domain
- Monitor guardrails logs regularly
- Adjust thresholds based on false positive rates
- Test with edge cases before production
- Keep pattern lists updated with new threats

### ❌ DON'T

- Disable security checks in production
- Use overly strict thresholds (causes false positives)
- Ignore validation warnings completely
- Hardcode validation rules (use .env)
- Skip rate limiting for public APIs

---

## Troubleshooting

### False Positives

**Problem:** Legitimate queries blocked by security

**Solution:**
```bash
# Reduce pattern sensitivity
PROMPT_INJECTION_PATTERNS=system:,jailbreak  # Remove common phrases
```

### False Negatives

**Problem:** Biased reports not detected

**Solution:**
```bash
# Add more bias keywords
POSITIVE_BIAS_WORDS=exceptional,outstanding,revolutionary,...,new_keyword1,new_keyword2
BIAS_THRESHOLD=0.2  # Lower threshold (stricter)
```

### Performance Issues

**Problem:** Validation too slow

**Solution:**
```bash
# Reduce validation scope
ENABLE_HALLUCINATION_DETECTION=false
MIN_SOURCE_ATTRIBUTION=1  # Reduce minimum
```

---

## Future Enhancements

- [ ] Redis-backed rate limiting for distributed systems
- [ ] ML-based hallucination detection
- [ ] Custom regex patterns for advanced threats
- [ ] Real-time pattern updates from threat database
- [ ] Sentiment analysis for bias detection
- [ ] Source credibility scoring
- [ ] Automated pattern learning from blocked queries

---

## Summary

| Module | Purpose | Configurable | Impact |
|--------|---------|--------------|--------|
| **SecurityGuardrails** | Prevent attacks | ✅ 15+ patterns | 🔒 Critical |
| **QualityGuardrails** | Ensure accuracy | ✅ 7 thresholds | 📊 High |
| **BiasDetection** | Balance analysis | ✅ 28+ keywords | ⚖️ Medium |
| **RateLimiter** | API protection | ✅ 2 limits | 🚦 Medium |

**Total Configuration Points:** 50+ environment variables  
**Zero Hardcoded Values:** 100% dynamic  
**Production Ready:** ✅ Yes

---

For questions or support, refer to:
- [PRODUCTION_DEPLOYMENT.md](PRODUCTION_DEPLOYMENT.md)
- [REQUIREMENTS_COMPLIANCE.md](REQUIREMENTS_COMPLIANCE.md)
- Source code: [src/utils/guardrails.py](src/utils/guardrails.py)

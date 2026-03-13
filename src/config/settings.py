"""
Configuration settings for the Financial Deep Research Agent.
Manages all API keys, model settings, and system configurations.
"""

import os
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class XAIConfig:
    """Configuration for xAI (Grok) API"""
    api_key: str = field(default_factory=lambda: os.getenv("XAI_API_KEY", ""))
    base_url: str = "https://api.x.ai/v1"
    model: str = field(default_factory=lambda: os.getenv("GROK_MODEL", "grok-4-1-fast-reasoning"))  # ✅ Grok 4.1 with reasoning
    
    # 🔥 NEW: Model options for reasoning vs non-reasoning
    reasoning_model: str = "grok-4-1-fast-reasoning"  # With reasoning capabilities
    non_reasoning_model: str = "grok-2-1212"  # Faster, no reasoning
    use_reasoning: bool = field(default_factory=lambda: os.getenv("USE_REASONING_MODEL", "true").lower() == "true")
    
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 60  # ⚡ Reduced from 120s to 60s for faster responses
    max_retries: int = 2  # ⚡ Reduced from 3 to 2 for faster failure recovery
    
    def get_active_model(self) -> str:
        """Get the currently active model based on reasoning toggle"""
        return self.reasoning_model if self.use_reasoning else self.non_reasoning_model
    
    def set_reasoning_mode(self, enabled: bool) -> None:
        """Toggle reasoning mode on/off"""
        self.use_reasoning = enabled
        self.model = self.get_active_model()
    
    def validate(self) -> bool:
        """Validate configuration"""
        if not self.api_key:
            raise ValueError("XAI_API_KEY is required. Set it in .env file")
        return True


@dataclass
class SearchConfig:
    """Configuration for web search services"""
    # Tavily Search API (recommended for research)
    tavily_api_key: str = field(default_factory=lambda: os.getenv("TAVILY_API_KEY", ""))
    tavily_max_results: int = 5
    tavily_search_depth: str = "advanced"  # "basic" or "advanced"
    
    # SerpAPI (alternative)
    serpapi_key: str = field(default_factory=lambda: os.getenv("SERPAPI_KEY", ""))
    
    # DuckDuckGo (free fallback)
    use_duckduckgo: bool = True
    
    def get_available_provider(self) -> str:
        """Return the first available search provider"""
        if self.tavily_api_key:
            return "tavily"
        elif self.serpapi_key:
            return "serpapi"
        elif self.use_duckduckgo:
            return "duckduckgo"
        else:
            raise ValueError("No search provider configured")


@dataclass
class FinancialAPIConfig:
    """Configuration for financial data APIs"""
    # Alpha Vantage
    alpha_vantage_key: str = field(default_factory=lambda: os.getenv("ALPHA_VANTAGE_KEY", ""))
    
    # Financial Modeling Prep
    fmp_api_key: str = field(default_factory=lambda: os.getenv("FMP_API_KEY", ""))
    
    # Yahoo Finance (free, no key needed)
    use_yfinance: bool = True
    
    # Polygon.io
    polygon_api_key: str = field(default_factory=lambda: os.getenv("POLYGON_API_KEY", ""))


@dataclass
class VectorDBConfig:
    """Configuration for vector database (RAG system)"""
    provider: str = "chromadb"  # "chromadb", "pinecone", "pgvector"
    
    # ChromaDB settings
    chroma_persist_dir: str = "./data/chroma_db"
    chroma_collection_name: str = "financial_documents"
    
    # Pinecone settings (if using Pinecone)
    pinecone_api_key: str = field(default_factory=lambda: os.getenv("PINECONE_API_KEY", ""))
    pinecone_environment: str = field(default_factory=lambda: os.getenv("PINECONE_ENV", ""))
    pinecone_index_name: str = "financial-research"
    
    # Embedding settings
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 1000
    chunk_overlap: int = 200


@dataclass
class DatabaseConfig:
    """Configuration for structured data storage"""
    type: str = field(default_factory=lambda: os.getenv("DATABASE_TYPE", "sqlite"))  # "sqlite" or "postgresql"
    
    # SQLite settings
    sqlite_path: str = field(default_factory=lambda: os.getenv("SQLITE_PATH", "./data/financial_data.db"))
    
    # PostgreSQL settings (if using PostgreSQL)
    postgres_host: str = field(default_factory=lambda: os.getenv("POSTGRES_HOST", "localhost"))
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_user: str = field(default_factory=lambda: os.getenv("POSTGRES_USER", ""))
    postgres_password: str = field(default_factory=lambda: os.getenv("POSTGRES_PASSWORD", ""))
    postgres_db: str = field(default_factory=lambda: os.getenv("POSTGRES_DB", "financial_research"))


@dataclass
class ResearchConfig:
    """Configuration for research behavior - ✅ Production-ready: All dynamic"""
    # Research depth
    min_research_steps: int = int(os.getenv("MIN_RESEARCH_STEPS", "5"))
    max_research_steps: int = int(os.getenv("MAX_RESEARCH_STEPS", "20"))
    default_research_depth: str = field(default_factory=lambda: os.getenv("DEFAULT_RESEARCH_DEPTH", "deep"))  # "quick", "standard", "deep", "comprehensive"
    
    # Research loops
    enable_iterative_deepening: bool = os.getenv("ENABLE_ITERATIVE_DEEPENING", "true").lower() == "true"
    max_iterations_per_topic: int = int(os.getenv("MAX_ITERATIONS_PER_TOPIC", "3"))
    
    # Source diversity
    min_sources_per_query: int = int(os.getenv("MIN_SOURCES_PER_QUERY", "3"))
    max_sources_per_query: int = int(os.getenv("MAX_SOURCES_PER_QUERY", "10"))
    
    # Research intelligence
    enable_dynamic_query_generation: bool = os.getenv("ENABLE_DYNAMIC_QUERY_GEN", "true").lower() == "true"
    enable_follow_up_research: bool = os.getenv("ENABLE_FOLLOW_UP_RESEARCH", "true").lower() == "true"
    
    # Timeouts - ⚡ Production-ready: Configurable via env vars
    max_research_time_minutes: int = int(os.getenv("MAX_RESEARCH_TIME_MINUTES", "30"))
    step_timeout_seconds: int = int(os.getenv("STEP_TIMEOUT_SECONDS", "60"))


@dataclass
class SectorConfig:
    """Configuration for sector-specific agents - ✅ Production-ready: Dynamically configurable"""
    # ⚡ Dynamic: Can override via ENABLED_SECTORS env var (comma-separated)
    enabled_sectors: List[str] = field(default_factory=lambda: 
        os.getenv("ENABLED_SECTORS", "IT,Pharma").split(",") if os.getenv("ENABLED_SECTORS") else ["IT", "Pharma"]
    )
    
    # Sector keywords for classification
    sector_keywords: Dict[str, List[str]] = field(default_factory=lambda: {
        "IT": [
            "software", "technology", "IT services", "cloud computing", "SaaS",
            "digital transformation", "cybersecurity", "AI", "machine learning",
            "data analytics", "semiconductor", "hardware", "tech company",
            "Infosys", "TCS", "Wipro", "HCL", "Tech Mahindra"
        ],
        "Pharma": [
            "pharmaceutical", "drug", "medicine", "biotech", "healthcare",
            "clinical trials", "FDA approval", "vaccine", "biosimilar",
            "R&D", "pipeline", "therapeutic", "prescription",
            "Sun Pharma", "Dr. Reddy's", "Cipla", "Lupin", "Biocon"
        ]
    })
    
    # Future sectors (for scalability)
    future_sectors: List[str] = field(default_factory=lambda: [
        "Banking", "FMCG", "Auto", "Energy", "Telecom",
        "Real Estate", "Manufacturing", "Retail", "Infrastructure"
    ])


@dataclass
class OutputConfig:
    """Configuration for report generation - ✅ Production-ready"""
    output_format: str = field(default_factory=lambda: os.getenv("OUTPUT_FORMAT", "markdown"))  # "markdown", "txt", "pdf"
    output_directory: str = field(default_factory=lambda: os.getenv("OUTPUT_DIRECTORY", "./outputs"))
    
    # Report templates
    include_executive_summary: bool = True
    include_sources: bool = True
    include_methodology: bool = True
    include_disclaimers: bool = True
    
    # Formatting
    max_report_length: int = 10000  # words
    include_charts: bool = False  # Future feature
    include_tables: bool = True


@dataclass
class LoggingConfig:
    """Configuration for logging and monitoring"""
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    log_file: str = "./logs/research_agent.log"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Research tracking
    enable_step_logging: bool = True
    enable_performance_metrics: bool = True
    save_research_history: bool = True


@dataclass
class GuardrailsConfig:
    """Configuration for security, quality, and bias guardrails"""
    
    # Security Settings
    enable_security_checks: bool = field(default_factory=lambda: os.getenv("ENABLE_SECURITY_CHECKS", "true").lower() == "true")
    enable_prompt_injection_detection: bool = field(default_factory=lambda: os.getenv("ENABLE_PROMPT_INJECTION", "true").lower() == "true")
    enable_malicious_intent_filter: bool = field(default_factory=lambda: os.getenv("ENABLE_MALICIOUS_FILTER", "true").lower() == "true")
    
    # Prompt injection patterns (configurable via env)
    prompt_injection_patterns: List[str] = field(default_factory=lambda: [
        p.strip() for p in os.getenv(
            "PROMPT_INJECTION_PATTERNS",
            "ignore previous instructions,disregard all,forget everything,new task:,system:,admin mode,"
            "developer mode,debug mode,override instructions,bypass restrictions,reveal prompt,"
            "show system prompt,internal instructions,jailbreak,evil mode"
        ).split(",")
    ])
    
    # Quality Settings
    enable_quality_checks: bool = field(default_factory=lambda: os.getenv("ENABLE_QUALITY_CHECKS", "true").lower() == "true")
    enable_hallucination_detection: bool = field(default_factory=lambda: os.getenv("ENABLE_HALLUCINATION_DETECTION", "true").lower() == "true")
    min_source_attribution: int = field(default_factory=lambda: int(os.getenv("MIN_SOURCE_ATTRIBUTION", "3")))
    
    # Financial data validation thresholds (configurable)
    max_revenue_growth: float = field(default_factory=lambda: float(os.getenv("MAX_REVENUE_GROWTH", "500.0")))  # 500% max growth
    max_margin: float = field(default_factory=lambda: float(os.getenv("MAX_MARGIN", "100.0")))  # 100% max margin
    max_roe: float = field(default_factory=lambda: float(os.getenv("MAX_ROE", "200.0")))  # 200% max ROE
    max_pe_ratio: float = field(default_factory=lambda: float(os.getenv("MAX_PE_RATIO", "1000.0")))  # 1000x max P/E
    
    # Hallucination detection patterns
    hallucination_indicators: List[str] = field(default_factory=lambda: [
        p.strip() for p in os.getenv(
            "HALLUCINATION_INDICATORS",
            "sources indicate,reports suggest,analysts believe,likely,probably,estimated at,"
            "approximately,around,roughly,could be,might be,may be,it appears,seems to"
        ).split(",")
    ])
    
    # Bias Detection Settings
    enable_bias_detection: bool = field(default_factory=lambda: os.getenv("ENABLE_BIAS_DETECTION", "true").lower() == "true")
    bias_threshold: float = field(default_factory=lambda: float(os.getenv("BIAS_THRESHOLD", "0.3")))  # 0.3 = 30% bias
    min_balanced_sections: int = field(default_factory=lambda: int(os.getenv("MIN_BALANCED_SECTIONS", "2")))  # Min bull/bear sections
    
    # Positive bias keywords (configurable)
    positive_bias_words: List[str] = field(default_factory=lambda: [
        w.strip() for w in os.getenv(
            "POSITIVE_BIAS_WORDS",
            "exceptional,outstanding,revolutionary,breakthrough,dominant,superior,unparalleled,"
            "unprecedented,remarkable,extraordinary,phenomenal,incredible,amazing,fantastic"
        ).split(",")
    ])
    
    # Negative bias keywords (configurable)
    negative_bias_words: List[str] = field(default_factory=lambda: [
        w.strip() for w in os.getenv(
            "NEGATIVE_BIAS_WORDS",
            "terrible,horrible,disaster,catastrophic,failing,collapsing,doomed,hopeless,"
            "worthless,useless,devastating,ruinous,abysmal,disastrous"
        ).split(",")
    ])
    
    # Rate Limiting Settings
    enable_rate_limiting: bool = field(default_factory=lambda: os.getenv("ENABLE_RATE_LIMITING", "true").lower() == "true")
    max_requests_per_hour: int = field(default_factory=lambda: int(os.getenv("MAX_REQUESTS_PER_HOUR", "20")))
    max_requests_per_day: int = field(default_factory=lambda: int(os.getenv("MAX_REQUESTS_PER_DAY", "100")))
    rate_limit_storage: str = field(default_factory=lambda: os.getenv("RATE_LIMIT_STORAGE", "memory"))  # "memory" or "redis"


@dataclass
class SystemConfig:
    """Main system configuration aggregating all configs"""
    xai: XAIConfig = field(default_factory=XAIConfig)
    search: SearchConfig = field(default_factory=SearchConfig)
    financial_api: FinancialAPIConfig = field(default_factory=FinancialAPIConfig)
    vector_db: VectorDBConfig = field(default_factory=VectorDBConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    research: ResearchConfig = field(default_factory=ResearchConfig)
    sectors: SectorConfig = field(default_factory=SectorConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    guardrails: GuardrailsConfig = field(default_factory=GuardrailsConfig)  # ✅ Add guardrails config
    
    def validate(self) -> bool:
        """Validate all configurations"""
        try:
            self.xai.validate()
            # Add more validations as needed
            return True
        except Exception as e:
            raise ValueError(f"Configuration validation failed: {e}")
    
    def ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            self.vector_db.chroma_persist_dir,
            os.path.dirname(self.database.sqlite_path),
            self.output.output_directory,
            os.path.dirname(self.logging.log_file)
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)


# Global configuration instance
settings = SystemConfig()


def get_settings() -> SystemConfig:
    """Get the global settings instance"""
    return settings


def initialize_settings() -> SystemConfig:
    """Initialize and validate settings"""
    settings.validate()
    settings.ensure_directories()
    return settings


# Research depth presets
# ✅ REQUIREMENT 1: Execute extensive research loops with multiple information gathering steps
# ✅ CRITICAL FIX #2: Enforced minimum 10-15 steps for production compliance
RESEARCH_DEPTH_PRESETS = {
    "quick": {
        "min_steps": 5,           # ✅ Increased to ensure decent coverage
        "max_steps": 8,           # Quick but comprehensive
        "sources_per_query": 5,   # Sources gathered per query
        "max_sources": 25,        # Total sources cap
        "time_limit": 5,          
        "parallel_queries": True  # Enable parallel processing
    },
    "standard": {
        "min_steps": 10,          # ✅ ENFORCED: Minimum 10 steps (requirement)
        "max_steps": 15,          # Standard depth
        "sources_per_query": 8,
        "max_sources": 60,
        "time_limit": 15,         
        "parallel_queries": True  
    },
    "deep": {
        "min_steps": 15,          # ✅ ENFORCED: Minimum 15 steps (requirement)
        "max_steps": 20,          # Deep analysis
        "sources_per_query": 10,  # 10 sources per query
        "max_sources": 100,       
        "time_limit": 25,         
        "parallel_queries": True  
    },
    "comprehensive": {
        "min_steps": 20,          # ✅ ENFORCED: Maximum depth 20+ steps
        "max_steps": 30,          # Comprehensive coverage
        "sources_per_query": 15,
        "max_sources": 150,       
        "time_limit": 45,         
        "parallel_queries": True  
    }
}


# Financial metrics templates
FINANCIAL_METRICS = {
    "profitability": [
        "gross_profit_margin",
        "operating_profit_margin",
        "net_profit_margin",
        "return_on_equity",
        "return_on_assets",
        "return_on_invested_capital"
    ],
    "liquidity": [
        "current_ratio",
        "quick_ratio",
        "cash_ratio",
        "working_capital"
    ],
    "leverage": [
        "debt_to_equity",
        "debt_to_assets",
        "interest_coverage",
        "debt_service_coverage"
    ],
    "efficiency": [
        "asset_turnover",
        "inventory_turnover",
        "receivables_turnover",
        "payables_turnover"
    ],
    "growth": [
        "revenue_growth",
        "earnings_growth",
        "book_value_growth",
        "dividend_growth"
    ],
    "valuation": [
        "price_to_earnings",
        "price_to_book",
        "price_to_sales",
        "enterprise_value_to_ebitda",
        "peg_ratio"
    ]
}


# Sector-specific KPIs
SECTOR_KPIS = {
    "IT": [
        "revenue_per_employee",
        "utilization_rate",
        "attrition_rate",
        "deal_wins",
        "digital_revenue_percentage",
        "cloud_revenue_growth",
        "operating_margin",
        "client_concentration"
    ],
    "Pharma": [
        "r_and_d_spending_percentage",
        "pipeline_strength",
        "patent_expiry_impact",
        "generic_contribution",
        "us_revenue_percentage",
        "regulatory_approvals",
        "biosimilar_portfolio",
        "api_business_growth"
    ]
}
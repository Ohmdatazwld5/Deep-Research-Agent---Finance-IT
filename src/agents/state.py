"""
State Management for LangGraph-based Research Workflow
Defines the state structure for the deep research agent.
"""

from typing import List, Dict, Any, Optional, TypedDict
from datetime import datetime


class ResearchStep(TypedDict):
    """Individual research step"""
    step_number: int
    step_type: str  # "web_search", "data_fetch", "analysis", "synthesis"
    description: str
    query: Optional[str]
    results: Optional[Dict[str, Any]]
    duration: float
    timestamp: str


class ResearchState(TypedDict):
    """State for the research workflow"""
    # Input
    original_query: str
    query_analysis: Optional[Dict[str, Any]]
    sector: Optional[str]
    query_type: Optional[str]
    
    # Research planning
    research_plan: Optional[str]
    plan_approved: bool
    research_depth: str  # "quick", "standard", "deep", "comprehensive"
    
    # Research execution
    research_steps: List[ResearchStep]  # ✅ FIX: Removed operator.add (manual management)
    current_step: int
    research_context: str  # Accumulated research findings
    
    # Data gathering
    web_search_results: List[Dict[str, Any]]  # ✅ FIX: Removed operator.add (manual management)
    financial_data: Dict[str, Any]
    rag_context: str
    
    # Analysis
    financial_analysis: Optional[Dict[str, Any]]
    sector_kpis: Optional[Dict[str, Any]]
    key_findings: List[str]  # ✅ FIX: Removed operator.add (manual management)
    
    # Output
    final_report: Optional[str]
    report_path: Optional[str]
    
    # Metadata
    started_at: datetime
    completed_at: Optional[datetime]
    status: str  # "planning", "researching", "analyzing", "reporting", "completed", "failed"
    error: Optional[str]
    
    # Research intelligence
    topics_explored: List[str]  # ✅ FIX: Removed operator.add (manual management)
    follow_up_queries: List[str]  # ✅ FIX: Removed operator.add (manual management)
    iteration_count: int
    research_reasoning: List[Dict[str, Any]]  # ✅ FIX: Removed operator.add (manual management)
    
    # Source tracking (for inline citations)
    sources: List[Dict[str, Any]]  # ✅ FIX: Removed operator.add (manual management)
    source_counter: int  # Auto-incrementing source ID
    
    # Research quality tracking
    research_gaps: List[str]  # Detected missing information
    confidence_scores: Dict[str, str]  # confidence per topic


def create_initial_state(query: str, research_depth: str = "deep") -> ResearchState:
    """Create initial research state"""
    return ResearchState(
        # Input
        original_query=query,
        query_analysis=None,
        sector=None,
        query_type=None,
        
        # Planning
        research_plan=None,
        plan_approved=False,
        research_depth=research_depth,
        
        # Execution
        research_steps=[],
        current_step=0,
        research_context="",
        
        # Data
        web_search_results=[],
        financial_data={},
        rag_context="",
        
        # Analysis
        financial_analysis=None,
        sector_kpis=None,
        key_findings=[],
        
        # Output
        final_report=None,
        report_path=None,
        
        # Metadata
        started_at=datetime.now(),
        completed_at=None,
        status="planning",
        error=None,
        
        # Intelligence
        topics_explored=[],
        follow_up_queries=[],
        iteration_count=0,
        research_reasoning=[],
        
        # Source tracking
        sources=[],
        source_counter=0,
        
        # Quality
        research_gaps=[],
        confidence_scores={}
    )

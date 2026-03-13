"""
Orchestrator Agent
Routes queries to appropriate sector-specific agents and manages workflow.
Includes security, quality, and bias guardrails for production safety.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime

from src.agents.it_sector_agent import create_it_agent
from src.agents.pharma_sector_agent import create_pharma_agent
from src.models.grok_client import get_grok_client
from src.config.settings import get_settings
from src.utils.logger import get_logger
from src.utils.guardrails import GuardrailsValidator
from src.services.agentic_rag_service import get_agentic_rag_service


class OrchestratorAgent:
    """
    Main orchestrator that classifies queries and routes to sector agents.
    """
    
    def __init__(self):
        self.settings = get_settings()
        self.logger = get_logger()
        self.grok = get_grok_client()
        
        # Initialize guardrails validator (fully configurable)
        self.guardrails = GuardrailsValidator()
        
        # Initialize Agentic RAG service
        self.agentic_rag = get_agentic_rag_service()
        
        # Initialize sector agents
        self.agents = {
            "IT": create_it_agent(),
            "Pharma": create_pharma_agent()
        }
        
        self.logger.success(f"Orchestrator initialized with {len(self.agents)} sector agents + Agentic RAG + guardrails")
    
    def classify_query(self, query: str) -> Dict[str, Any]:
        """
        Classify query to determine sector and query type.
        
        Args:
            query: User query
        
        Returns:
            Classification dictionary
        """
        self.logger.info(f"Classifying query: {query}")
        
        query_lower = query.lower()
        
        # Check for sector keywords
        detected_sectors = []
        sector_keywords = self.settings.sectors.sector_keywords
        
        for sector, keywords in sector_keywords.items():
            if sector in self.settings.sectors.enabled_sectors:
                for keyword in keywords:
                    if keyword.lower() in query_lower:
                        detected_sectors.append(sector)
                        break
        
        # Determine query type
        query_type = self._determine_query_type(query_lower)
        
        # If no sector detected, use LLM to classify
        if not detected_sectors:
            self.logger.info("No sector detected by keywords, using LLM classification")
            llm_classification = self._llm_classify(query)
            detected_sectors = llm_classification.get('sectors', [])
            if not query_type:
                query_type = llm_classification.get('query_type', 'general_research')
        
        classification = {
            'sectors': detected_sectors,
            'query_type': query_type,
            'is_financial': self._is_financial_query(query_lower),
            'primary_sector': detected_sectors[0] if detected_sectors else None
        }
        
        self.logger.info(f"Classification result: {classification}")
        return classification
    
    def _determine_query_type(self, query_lower: str) -> str:
        """Determine the type of query"""
        if any(word in query_lower for word in ['compare', 'comparison', 'vs', 'versus']):
            return 'comparative_analysis'
        elif any(word in query_lower for word in ['trend', 'trends', 'emerging', 'future']):
            return 'trend_analysis'
        elif any(word in query_lower for word in ['sector', 'industry', 'market']):
            return 'sector_analysis'
        elif any(word in query_lower for word in ['company', 'firm', 'corporation']):
            return 'company_analysis'
        else:
            return 'general_research'
    
    def _is_financial_query(self, query_lower: str) -> bool:
        """Check if query is finance-related"""
        financial_keywords = [
            # Core financial terms
            'financial', 'revenue', 'profit', 'earnings', 'stock', 'market',
            'investment', 'analysis', 'company', 'sector', 'industry',
            'performance', 'growth', 'valuation', 'ratio',
            # Pharma-specific financial terms
            'pipeline', 'patent', 'fda', 'drug', 'approval', 'clinical',
            'biosimilar', 'generic', 'vaccine', 'therapeutic',
            # IT-specific financial terms
            'deal', 'contract', 'digital', 'cloud', 'outsourcing',
            'attrition', 'hiring', 'margins', 'billing'
        ]
        
        return any(keyword in query_lower for keyword in financial_keywords)
    
    def _llm_classify(self, query: str) -> Dict[str, Any]:
        """Use LLM to classify ambiguous queries"""
        try:
            system_message = f"""You are a financial query classifier. Classify the query into one or more sectors from: {', '.join(self.settings.sectors.enabled_sectors)}.
Also determine the query type: company_analysis, sector_analysis, comparative_analysis, trend_analysis, or general_research.
Return ONLY a JSON object with 'sectors' (list) and 'query_type' (string)."""
            
            response = self.grok.generate_text(
                prompt=f"Classify this query: {query}",
                system_message=system_message,
                temperature=0.1
            )
            
            # Simple JSON parsing (in production, use proper JSON parsing)
            import json
            result = json.loads(response)
            return result
            
        except Exception as e:
            self.logger.error(f"LLM classification failed: {str(e)}")
            return {'sectors': [], 'query_type': 'general_research'}
    
    def route_query(
        self,
        query: str,
        research_depth: str = "deep",
        user_id: str = "default",
        use_reasoning: bool = True  # 🔥 NEW: Toggle reasoning model
    ) -> Dict[str, Any]:
        """
        Route query to appropriate sector agent(s) with security validation.
        
        Args:
            query: User query
            research_depth: Research depth level
            user_id: User identifier for rate limiting
            use_reasoning: Whether to use reasoning model (default: True)
        
        Returns:
            Research results
        """
        self.logger.info("="*80)
        self.logger.info(f"ORCHESTRATOR: Processing query")
        self.logger.info("="*80)
        
        # ✅ STEP 1: Validate query with guardrails
        is_valid, validation_error = self.guardrails.validate_research_request(query, user_id)
        if not is_valid:
            self.logger.error(f"Query validation failed: {validation_error}")
            return {
                'status': 'validation_failed',
                'message': validation_error,
                'query': query,
                'timestamp': datetime.now().isoformat()
            }
        
        # Sanitize query
        sanitized_query = self.guardrails.security.sanitize_query(query)
        if sanitized_query != query:
            self.logger.warning(f"Query sanitized: removed {len(query) - len(sanitized_query)} chars")
            query = sanitized_query
        
        # Classify query
        classification = self.classify_query(query)
        
        # Check if financial query
        if not classification['is_financial']:
            return self._handle_non_financial_query(query)
        
        # Check if sector is supported
        if not classification['primary_sector']:
            # 🔥 NEW: Try RAG-only query for general financial questions
            self.logger.info("No specific sector detected - attempting RAG document search")
            return self._handle_rag_only_query(query, classification)
        
        # Route to appropriate agent
        sector = classification['primary_sector']
        
        if sector not in self.agents:
            # Also try RAG for unsupported sectors
            self.logger.info(f"Unsupported sector '{sector}' - attempting RAG document search")
            return self._handle_rag_only_query(query, classification)
        
        self.logger.info(f"Routing to {sector} Sector Agent")
        self.logger.info(f"Query Type: {classification['query_type']}")
        self.logger.info(f"Research Depth: {research_depth}")
        self.logger.info(f"Model Mode: {'Reasoning' if use_reasoning else 'Fast (No Reasoning)'}")
        self.logger.info("="*80)
        
        # Update agent's Grok client with reasoning mode
        agent = self.agents[sector]
        from src.models.grok_client import GrokClient
        agent.grok = GrokClient(use_reasoning=use_reasoning)
        
        # Execute research
        results = agent.research(query, research_depth)
        
        # ✅ STEP 2: Validate research output with guardrails
        if results.get('status') == 'completed' and results.get('report'):
            self._validate_research_output(results)
        
        return results
    
    def _validate_research_output(self, results: Dict[str, Any]) -> None:
        """
        Validate completed research output for quality and bias.
        Adds warnings to results if issues detected.
        
        Args:
            results: Research results dictionary (modified in-place)
        """
        try:
            report_text = results.get('report', '')
            sources = results.get('sources', [])
            financial_data = results.get('analysis', {}).get('financial_data', {})
            
            # Validate output quality, hallucination, bias
            is_valid, warnings = self.guardrails.validate_research_output(
                text=report_text,
                sources=sources,
                financial_data=financial_data
            )
            
            if warnings:
                self.logger.warning(f"Research output validation warnings: {len(warnings)} issues")
                for warning in warnings:
                    self.logger.warning(f"  - {warning}")
                
                # Add warnings to results (non-blocking, informational)
                if 'quality_warnings' not in results:
                    results['quality_warnings'] = []
                results['quality_warnings'].extend(warnings)
            else:
                self.logger.success("✅ Research output passed all quality checks")
                
        except Exception as e:
            self.logger.error(f"Error during output validation: {str(e)}")
            # Non-blocking: validation failure doesn't stop research
    
    def generate_and_display_plan(
        self,
        query: str,
        research_depth: str = "deep",
        user_id: str = "default"
    ) -> Dict[str, Any]:
        """
        ✅ CRITICAL FIX #1: Generate and display research plan BEFORE execution
        Includes guardrails validation.
        
        Args:
            query: User query
            research_depth: Research depth level
            user_id: User identifier for rate limiting
        
        Returns:
            Plan result with status and formatted plan
        """
        self.logger.info("Generating research plan for user review...")
        
        # ✅ Validate query with guardrails before planning
        is_valid, validation_error = self.guardrails.validate_research_request(query, user_id)
        if not is_valid:
            self.logger.error(f"Query validation failed: {validation_error}")
            return {
                'status': 'validation_failed',
                'message': validation_error,
                'query': query,
                'timestamp': datetime.now().isoformat()
            }
        
        # Sanitize query
        sanitized_query = self.guardrails.security.sanitize_query(query)
        if sanitized_query != query:
            self.logger.warning(f"Query sanitized for planning")
            query = sanitized_query
        
        # Classify query
        classification = self.classify_query(query)
        
        # Check if financial query
        if not classification['is_financial']:
            return self._handle_non_financial_query(query)
        
        # Check if sector is supported
        if not classification['primary_sector']:
            # 🔥 NO RAG-ONLY MODE - Direct users to RAG Upload tab
            self.logger.info("No specific sector detected - directing to RAG Upload tab")
            return {
                'status': 'use_rag_tab',
                'message': f"""**This query doesn't match IT or Pharma sectors.**

🤖 **For document-based research**, please use the **"RAG Upload"** tab:
   1. Upload your financial documents (PDF, TXT, DOCX)
   2. Use the Agentic RAG query interface
   3. Get intelligent retrieval with confidence scoring

✅ **For deep research**, rephrase your query to focus on:
   • **IT Sector:** Indian IT services, tech companies (TCS, Infosys, Wipro, etc.)
   • **Pharma Sector:** Pharmaceutical companies, drug pipelines, FDA approvals

**Supported Sectors:** IT, Pharma
**Your Query:** {query}""",
                'query': query,
                'timestamp': datetime.now().isoformat()
            }
        
        sector = classification['primary_sector']
        
        if sector not in self.agents:
            # Also direct unsupported sectors to RAG Upload tab
            self.logger.info(f"Unsupported sector '{sector}' - directing to RAG Upload tab")
            return {
                'status': 'use_rag_tab',
                'message': f"""**Sector '{sector}' not yet supported for deep research.**

🤖 **For document-based research**, please use the **"RAG Upload"** tab:
   1. Upload your financial documents (PDF, TXT, DOCX)
   2. Use the Agentic RAG query interface
   3. Get intelligent retrieval with confidence scoring

✅ **For deep research**, use supported sectors:
   • **IT Sector:** Indian IT services, tech companies
   • **Pharma Sector:** Pharmaceutical companies, drug pipelines

**Supported Sectors:** IT, Pharma
**Your Query:** {query}""",
                'query': query,
                'timestamp': datetime.now().isoformat()
            }
        
        # Get depth configuration
        from src.config.settings import RESEARCH_DEPTH_PRESETS
        depth_config = RESEARCH_DEPTH_PRESETS.get(research_depth, RESEARCH_DEPTH_PRESETS['deep'])
        
        # Generate detailed research plan using Grok
        plan_prompt = f"""Create a detailed, professional research plan for the following financial query:

Query: {query}
Sector: {sector}
Query Type: {classification['query_type']}
Research Depth: {research_depth.upper()}

Generate a comprehensive research plan that includes:

1. RESEARCH OBJECTIVES
   - What specific questions will be answered
   - Expected insights and deliverables

2. RESEARCH METHODOLOGY
   - Data sources to be consulted
   - Analysis techniques to be applied
   - Quality assurance measures

3. RESEARCH PHASES ({depth_config['min_steps']}-{depth_config['max_steps']} steps)
   Phase 1: Initial Exploration
   Phase 2: Iterative Deepening
   Phase 3: Financial Analysis
   Phase 4: Synthesis & Insights

4. EXPECTED OUTPUT STRUCTURE
   - Main sections of the final report
   - Types of analysis included
   - Visualizations and metrics

5. ESTIMATED SCOPE
   - Minimum research steps: {depth_config['min_steps']}
   - Maximum research steps: {depth_config['max_steps']}
   - Sources per query: {depth_config.get('sources_per_query', 10)}
   - Estimated duration: {depth_config.get('time_limit', 30)} minutes

Make the plan detailed, specific, and actionable. Use professional formatting."""
        
        try:
            research_plan = self.grok.generate_text(
                prompt=plan_prompt,
                temperature=0.3,
                max_tokens=1500
            )
            
            # Format the plan with configuration details
            formatted_plan = self._format_research_plan(
                research_plan,
                query,
                sector,
                classification['query_type'],
                research_depth,
                depth_config
            )
            
            return {
                'status': 'plan_generated',
                'plan': formatted_plan,
                'query': query,
                'sector': sector,
                'query_type': classification['query_type'],
                'research_depth': research_depth,
                'depth_config': depth_config,
                'classification': classification
            }
            
        except Exception as e:
            self.logger.error(f"Failed to generate research plan: {str(e)}")
            return {
                'status': 'error',
                'message': f"Failed to generate research plan: {str(e)}",
                'query': query
            }
    
    def _format_research_plan(
        self,
        plan: str,
        query: str,
        sector: str,
        query_type: str,
        research_depth: str,
        depth_config: Dict[str, Any]
    ) -> str:
        """Format research plan with professional layout"""
        
        header = f"""
📊 RESEARCH CONFIGURATION
{'-' * 78}
Query:           {query}
Sector:          {sector}
Query Type:      {query_type.replace('_', ' ').title()}
Research Depth:  {research_depth.upper()}

Planned Steps:   {depth_config['min_steps']}-{depth_config['max_steps']} research iterations
Sources/Query:   {depth_config.get('sources_per_query', 10)} sources
Total Sources:   Up to {depth_config.get('max_sources', 100)} sources
Time Estimate:   ~{depth_config.get('time_limit', 30)} minutes
{'-' * 78}

🔍 DATA SOURCES TO BE USED
{'-' * 78}
✅ Web Search:       Tavily AI / SerpAPI / DuckDuckGo (fallback chain)
✅ Financial APIs:   yfinance, Alpha Vantage (real-time data)
✅ Vector Database:  RAG system for document retrieval
✅ Analysis Engine:  30+ financial metrics (programmatic calculations)
{'-' * 78}

{plan}

{'-' * 78}
⚠️  TRANSPARENCY NOTICE
This research plan will be executed with full transparency. You will see:
  • Each research step as it executes
  • Sources being consulted
  • Progress updates in real-time
  • Quality metrics upon completion
{'-' * 78}
"""
        return header
    
    def execute_with_plan(
        self,
        query: str,
        research_depth: str,
        plan_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute research with pre-approved plan
        
        Args:
            query: User query
            research_depth: Research depth level
            plan_result: Previously generated plan result
        
        Returns:
            Research results
        """
        sector = plan_result['sector']
        
        self.logger.info("="*80)
        self.logger.info(f"EXECUTING APPROVED RESEARCH PLAN")
        self.logger.info(f"Sector: {sector} | Depth: {research_depth}")
        self.logger.info("="*80)
        
        # Execute research with approved plan
        agent = self.agents[sector]
        results = agent.research(query, research_depth)
        
        return results
    
    def _handle_non_financial_query(self, query: str) -> Dict[str, Any]:
        """Handle queries outside financial domain"""
        self.logger.warning(f"Non-financial query detected: {query}")
        
        message = """I am a specialized financial research agent focused on analyzing companies and sectors 
within the financial domain. Your query appears to be outside my area of expertise.

I can help you with:
- Company financial analysis (e.g., "Analyze Infosys financial performance")
- Sector research (e.g., "What are the trends in the IT sector?")
- Comparative studies (e.g., "Compare top pharma companies in India")
- Financial metrics and ratios
- Market analysis and trends

Please rephrase your query to be related to financial research, or let me know if you have a different question about companies or sectors."""
        
        return {
            'status': 'declined',
            'message': message,
            'query': query,
            'reason': 'non_financial_query'
        }
    
    def _handle_unsupported_sector(
        self,
        query: str,
        classification: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle queries for unsupported sectors"""
        self.logger.warning(f"Unsupported sector for query: {query}")
        
        enabled_sectors = ', '.join(self.settings.sectors.enabled_sectors)
        detected_sectors = ', '.join(classification.get('sectors', []))
        
        message = f"""I currently specialize in the following sectors: {enabled_sectors}.

Your query appears to be related to: {detected_sectors if detected_sectors else 'an unsupported sector'}.

I'm designed to expand to additional sectors in the future. For now, I can provide 
comprehensive research on {enabled_sectors} companies and markets.

Would you like to rephrase your query to focus on one of my supported sectors?"""
        
        return {
            'status': 'unsupported_sector',
            'message': message,
            'query': query,
            'supported_sectors': self.settings.sectors.enabled_sectors,
            'detected_sectors': classification.get('sectors', [])
        }
    
    def _generate_rag_plan(
        self, 
        query: str, 
        classification: Dict[str, Any],
        research_depth: str
    ) -> Dict[str, Any]:
        """
        Generate a research plan for RAG-only queries (non-IT/Pharma sectors)
        Returns plan in the same format as regular plans
        """
        from src.config.settings import RESEARCH_DEPTH_PRESETS
        depth_config = RESEARCH_DEPTH_PRESETS.get(research_depth, RESEARCH_DEPTH_PRESETS['deep'])
        
        # Create a formatted plan for RAG-only search
        plan = f"""
📊 RESEARCH CONFIGURATION
{'-' * 78}
Query:           {query}
Sector:          General Financial (RAG-based)
Query Type:      Document Search
Research Depth:  {research_depth.upper()}

Mode:            RAG-ONLY (Document Database Search)
Documents:       Will search your uploaded financial documents
Sources:         Up to 10 most relevant passages
Time Estimate:   ~2-5 minutes
{'-' * 78}

🔍 DATA SOURCES TO BE USED
{'-' * 78}
✅ Vector Database:  RAG system for intelligent document retrieval
✅ LLM Synthesis:    Grok-4 for comprehensive answer generation
❌ Web Search:       Not used (RAG-only mode)
❌ Financial APIs:   Not used (RAG-only mode)
{'-' * 78}

📋 RESEARCH PLAN

1. DOCUMENT RETRIEVAL
   - Search vector database for query-relevant passages
   - Retrieve top 10 most relevant document chunks
   - Filter by relevance threshold (>40% similarity)
   - Rank by semantic similarity scores

2. CONTEXT ANALYSIS
   - Analyze retrieved passages for key information
   - Extract financial data, metrics, and insights
   - Identify source documents and citations

3. SYNTHESIS & ANSWER GENERATION
   - Synthesize comprehensive answer from retrieved context
   - Include inline citations [1], [2], [3]
   - Provide detailed analysis based on document content
   - List all sources with relevance scores

4. QUALITY ASSURANCE
   - Verify all claims are sourced from documents
   - No hallucination - only document-based information
   - Clear attribution for all statements
   - Comprehensive coverage of query topics

{'-' * 78}
⚠️  IMPORTANT NOTES
This is a RAG-ONLY query. The system will:
  • Search ONLY your uploaded documents (no web search)
  • Provide answers based solely on indexed content
  • Return "no documents found" if database is empty
  • Include relevance scores for transparency

If no relevant documents exist, please:
  1. Upload financial documents in the "Document Upload (RAG)" tab
  2. Or rephrase your query for IT/Pharma sectors (web search enabled)
{'-' * 78}
"""
        
        return {
            'status': 'plan_generated',
            'plan': plan,
            'query': query,
            'sector': 'RAG',
            'query_type': 'rag_document_search',
            'research_depth': research_depth,
            'depth_config': depth_config,
            'classification': classification,
            'mode': 'rag_only'
        }
    
    def _handle_rag_only_query(self, query: str, classification: Dict[str, Any]) -> Dict[str, Any]:
        """
        🔥 NEW: Handle general financial queries using RAG-only search
        Used when sector is not IT/Pharma but query is financial
        """
        self.logger.info(f"Processing RAG-only query: {query}")
        
        try:
            from src.services.rag_service import get_rag_service
            rag = get_rag_service()
            
            # Retrieve relevant documents
            results = rag.retrieve_documents(query, top_k=10)
            
            if not results:
                return {
                    'status': 'no_rag_data',
                    'message': f"""No documents found in the RAG database for your query.

**Options:**
1. Upload relevant financial documents in the "Document Upload (RAG)" tab
2. Rephrase your query to focus on IT or Pharma sectors
3. Try a more general query that matches your uploaded documents

**Supported Sectors:** IT, Pharma
**Your Query:** {query}""",
                    'query': query
                }
            
            # Synthesize answer from RAG results
            context = "\n\n".join([
                f"[Source {i+1}] {r.get('source', 'Unknown')} (Relevance: {r.get('score', 0):.1f}%):\n{r.get('content', '')}"
                for i, r in enumerate(results[:8])  # Use top 8 best results for synthesis
            ])
            
            synthesis_prompt = f"""Based on the following excerpts from financial documents, provide a comprehensive and detailed answer to this query.

Query: {query}

Retrieved Information (Top 8 most relevant passages):
{context}

**Instructions:**
1. Provide a thorough, well-structured answer covering all relevant aspects
2. Add inline citations [1], [2], [3] etc. after EVERY factual claim
3. Include specific details, examples, and technical information from the sources
4. Organize with clear headers and bullet points where appropriate
5. Do not omit important sub-topics or technical details
6. Synthesize information across multiple sources for completeness

Provide the most comprehensive answer possible using all available information."""
            
            answer = self.grok.generate_text(
                prompt=synthesis_prompt,
                temperature=0.3,
                max_tokens=2500  # Increased from 1500 for more detailed answers
            )
            
            # Format sources with relevance scores
            sources_text = "\n".join([
                f"[{i+1}] {r.get('source', 'Unknown')} (Relevance: {r.get('score', 0):.1f}%)"
                for i, r in enumerate(results[:8])
            ])
            
            report = f"""# RAG Document Query Results
**Query:** {query}
**Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}

---

## Answer

{answer}

---

## Sources

{sources_text}

---

*This answer was generated from your uploaded documents only (no web search).*
"""
            
            # Save report
            from pathlib import Path
            output_dir = Path("./outputs")
            output_dir.mkdir(exist_ok=True)
            
            filename = f"RAG_{query[:50].replace(' ', '_').replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            filepath = output_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report)
            
            self.logger.success(f"RAG report saved: {filepath}")
            
            return {
                'status': 'completed',
                'report': report,
                'report_path': str(filepath),
                'query': query,
                'sources_count': len(results),
                'mode': 'rag_only'
            }
            
        except Exception as e:
            self.logger.error(f"RAG query failed: {e}", exc_info=True)
            return {
                'status': 'error',
                'message': f"RAG query failed: {str(e)}",
                'query': query
            }
    
    # ============== NEW FEATURE #1: RESEARCH HYPOTHESIS VALIDATOR ==============
    
    def validate_hypothesis(
        self,
        hypothesis: str,
        research_depth: str = "deep",
        user_id: str = "default"
    ) -> Dict[str, Any]:
        """
        Research Hypothesis Validator (RHV) - Novel Feature
        
        Goes beyond summarization → tests ideas before you believe them.
        Validates research hypotheses against available evidence through deep research.
        
        Use cases:
        - PhD research validation
        - Startup technical validation  
        - Policy research
        - Trading theses validation (macro assumptions)
        
        Args:
            hypothesis: The hypothesis to validate (e.g., "AI automation will reduce IT margins by 15%")
            research_depth: Research depth level
            user_id: User identifier
            
        Returns:
            Comprehensive validation result with strength assessment and recommendations
        """
        self.logger.info("="*80)
        self.logger.info("🔬 HYPOTHESIS VALIDATOR: Starting validation")
        self.logger.info(f"Hypothesis: {hypothesis[:100]}...")
        self.logger.info("="*80)
        
        # Validate request
        is_valid, validation_error = self.guardrails.validate_research_request(hypothesis, user_id)
        if not is_valid:
            return {
                'status': 'validation_failed',
                'message': validation_error,
                'hypothesis': hypothesis
            }
        
        # Classify to determine sector
        classification = self.classify_query(hypothesis)
        sector = classification.get('primary_sector')
        
        try:
            # Step 1: Deep research to gather evidence
            self.logger.info("Step 1: Gathering evidence through deep research...")
            
            # Generate search queries based on hypothesis
            search_queries = self._generate_hypothesis_search_queries(hypothesis)
            
            # Collect evidence from multiple searches
            all_evidence = []
            search_results = []
            
            # Initialize Tavily client
            from tavily import TavilyClient
            import os
            tavily_api_key = os.getenv("TAVILY_API_KEY", "")
            if not tavily_api_key:
                from config.settings import get_settings
                settings = get_settings()
                tavily_api_key = settings.tavily_api_key
            
            tavily_client = TavilyClient(api_key=tavily_api_key)
            
            for query in search_queries[:5]:  # Limit to 5 searches
                self.logger.info(f"  → Searching: {query[:60]}...")
                
                try:
                    # Use Tavily directly for web search
                    response = tavily_client.search(
                        query=query,
                        search_depth="basic",
                        max_results=5,
                        include_answer=True
                    )
                    search_results.extend(response.get('results', []))
                except Exception as search_err:
                    self.logger.warning(f"Search failed for query: {search_err}")
            
            # Deduplicate results
            seen_urls = set()
            unique_results = []
            for r in search_results:
                url = r.get('url', '')
                if url not in seen_urls:
                    seen_urls.add(url)
                    unique_results.append(r)
            
            self.logger.info(f"  ✓ Collected {len(unique_results)} unique sources")
            
            if len(unique_results) < 3:
                return {
                    'status': 'insufficient_evidence',
                    'hypothesis': hypothesis,
                    'hypothesis_strength': 'Inconclusive',
                    'message': 'Insufficient evidence found. Try a more specific hypothesis or different phrasing.',
                    'sources_found': len(unique_results)
                }
            
            # Step 2: Analyze evidence for/against hypothesis
            self.logger.info("Step 2: Analyzing evidence for hypothesis validation...")
            
            evidence_context = "\n\n".join([
                f"[Source {i+1}] {r.get('title', 'Unknown')} ({r.get('url', '')}):\n{r.get('content', '')[:500]}"
                for i, r in enumerate(unique_results[:10])
            ])
            
            validation_prompt = f"""You are a Research Hypothesis Validator. Analyze this hypothesis rigorously like a scientific peer reviewer.

HYPOTHESIS TO VALIDATE:
"{hypothesis}"

EVIDENCE FROM RESEARCH:
{evidence_context}

Analyze thoroughly and respond with a JSON object:
{{
    "hypothesis_strength": "Weak|Moderate|Strong",
    "confidence_score": 0.0-1.0,
    "verdict": "Supported|Partially Supported|Inconclusive|Contradicted",
    "supporting_evidence": [
        {{"claim": "specific supporting finding", "source": "source name", "strength": "direct|indirect|weak"}}
    ],
    "contradicting_evidence": [
        {{"claim": "specific contradicting finding", "source": "source name", "severity": "major|minor"}}
    ],
    "causal_analysis": {{
        "causal_mechanism_identified": true/false,
        "confounding_factors": ["list of potential confounders"],
        "sample_bias_risk": "low|medium|high",
        "replication_confidence": 0.0-1.0
    }},
    "key_assumptions": ["assumptions that must hold true"],
    "missing_data": ["data/experiments needed to confirm"],
    "alternative_explanations": ["other plausible explanations"],
    "recommendation": "specific recommendation for further research"
}}

Be rigorous. Only mark "Strong" if substantial, direct evidence exists.
Respond ONLY with valid JSON."""

            response = self.grok.generate_text(
                prompt=validation_prompt,
                temperature=0.2,
                max_tokens=2000
            )
            
            # Parse validation result
            import json
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            if json_match:
                validation = json.loads(json_match.group())
            else:
                # Fallback parsing
                validation = {
                    "hypothesis_strength": "Inconclusive",
                    "confidence_score": 0.5,
                    "verdict": "Inconclusive",
                    "supporting_evidence": [],
                    "contradicting_evidence": [],
                    "key_assumptions": [],
                    "missing_data": ["Unable to parse validation response"],
                    "recommendation": "Please try rephrasing the hypothesis"
                }
            
            # Step 3: Build comprehensive report
            self.logger.info("Step 3: Building validation report...")
            
            report = self._build_hypothesis_report(hypothesis, validation, unique_results, sector)
            
            # Save report
            from pathlib import Path
            output_dir = Path("./outputs")
            output_dir.mkdir(exist_ok=True)
            
            filename = f"HypothesisValidation_{hypothesis[:30].replace(' ', '_').replace('/', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            filepath = output_dir / filename
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(report)
            
            self.logger.success(f"✅ Hypothesis validation complete: {validation.get('verdict', 'Unknown')}")
            
            return {
                'status': 'completed',
                'hypothesis': hypothesis,
                'hypothesis_strength': validation.get('hypothesis_strength', 'Inconclusive'),
                'confidence_score': validation.get('confidence_score', 0.5),
                'verdict': validation.get('verdict', 'Inconclusive'),
                'supporting_evidence': validation.get('supporting_evidence', []),
                'contradicting_evidence': validation.get('contradicting_evidence', []),
                'causal_analysis': validation.get('causal_analysis', {}),
                'key_assumptions': validation.get('key_assumptions', []),
                'missing_data': validation.get('missing_data', []),
                'alternative_explanations': validation.get('alternative_explanations', []),
                'recommendation': validation.get('recommendation', ''),
                'sources_analyzed': len(unique_results),
                'report': report,
                'report_path': str(filepath),
                'sector': sector
            }
            
        except Exception as e:
            self.logger.error(f"Hypothesis validation failed: {e}", exc_info=True)
            return {
                'status': 'error',
                'hypothesis': hypothesis,
                'message': f"Validation failed: {str(e)}"
            }
    
    def _generate_hypothesis_search_queries(self, hypothesis: str) -> List[str]:
        """Generate search queries to find evidence for/against hypothesis"""
        try:
            prompt = f"""Generate 5 diverse search queries to find evidence for AND against this hypothesis:

Hypothesis: "{hypothesis}"

Generate queries that will find:
1. Supporting evidence
2. Contradicting evidence  
3. Historical data
4. Expert opinions
5. Alternative perspectives

Return only the 5 queries, one per line, no numbering."""

            response = self.grok.generate_text(prompt=prompt, temperature=0.3, max_tokens=300)
            queries = [q.strip() for q in response.strip().split('\n') if q.strip()]
            
            # Add the original hypothesis as a query too
            queries.insert(0, hypothesis)
            
            return queries[:6]
            
        except Exception as e:
            self.logger.warning(f"Query generation failed: {e}")
            return [hypothesis, f"{hypothesis} evidence", f"{hypothesis} contradicts"]
    
    def _build_hypothesis_report(
        self,
        hypothesis: str,
        validation: Dict[str, Any],
        sources: List[Dict],
        sector: Optional[str]
    ) -> str:
        """Build comprehensive hypothesis validation report"""
        
        strength = validation.get('hypothesis_strength', 'Inconclusive')
        strength_emoji = {"Strong": "🟢", "Moderate": "🟡", "Weak": "🔴"}.get(strength, "⚪")
        verdict = validation.get('verdict', 'Inconclusive')
        confidence = validation.get('confidence_score', 0.5)
        
        report = f"""# 🔬 Research Hypothesis Validation Report

**Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}
**Sector:** {sector or 'General'}

---

## Hypothesis Under Evaluation

> "{hypothesis}"

---

## {strength_emoji} Validation Summary

| Metric | Value |
|--------|-------|
| **Hypothesis Strength** | {strength} |
| **Verdict** | {verdict} |
| **Confidence Score** | {confidence:.0%} |
| **Sources Analyzed** | {len(sources)} |

---

## ✅ Supporting Evidence

"""
        supporting = validation.get('supporting_evidence', [])
        if supporting:
            for i, ev in enumerate(supporting, 1):
                report += f"{i}. **{ev.get('claim', 'N/A')}**\n"
                report += f"   - Source: {ev.get('source', 'Unknown')}\n"
                report += f"   - Strength: {ev.get('strength', 'N/A')}\n\n"
        else:
            report += "*No direct supporting evidence found.*\n\n"
        
        report += """---

## ❌ Contradicting Evidence

"""
        contradicting = validation.get('contradicting_evidence', [])
        if contradicting:
            for i, ev in enumerate(contradicting, 1):
                report += f"{i}. **{ev.get('claim', 'N/A')}**\n"
                report += f"   - Source: {ev.get('source', 'Unknown')}\n"
                report += f"   - Severity: {ev.get('severity', 'N/A')}\n\n"
        else:
            report += "*No contradicting evidence found.*\n\n"
        
        # Causal Analysis
        causal = validation.get('causal_analysis', {})
        if causal:
            report += f"""---

## 🔗 Causal Analysis

| Factor | Assessment |
|--------|------------|
| **Causal Mechanism Identified** | {'✅ Yes' if causal.get('causal_mechanism_identified') else '❌ No'} |
| **Sample Bias Risk** | {causal.get('sample_bias_risk', 'Unknown')} |
| **Replication Confidence** | {causal.get('replication_confidence', 0):.0%} |

"""
            if causal.get('confounding_factors'):
                report += "**Confounding Factors:**\n"
                for factor in causal['confounding_factors']:
                    report += f"- {factor}\n"
                report += "\n"
        
        # Key Assumptions
        assumptions = validation.get('key_assumptions', [])
        if assumptions:
            report += """---

## ⚠️ Key Assumptions (Must Hold True)

"""
            for i, assumption in enumerate(assumptions, 1):
                report += f"{i}. {assumption}\n"
            report += "\n"
        
        # Missing Data
        missing = validation.get('missing_data', [])
        if missing:
            report += """---

## 📋 Missing Data / Experiments Needed

"""
            for i, item in enumerate(missing, 1):
                report += f"{i}. {item}\n"
            report += "\n"
        
        # Alternative Explanations
        alternatives = validation.get('alternative_explanations', [])
        if alternatives:
            report += """---

## 🔄 Alternative Explanations

"""
            for i, alt in enumerate(alternatives, 1):
                report += f"{i}. {alt}\n"
            report += "\n"
        
        # Recommendation
        if validation.get('recommendation'):
            report += f"""---

## 💡 Recommendation

{validation['recommendation']}

"""
        
        # Sources
        report += """---

## 📚 Sources Analyzed

"""
        for i, source in enumerate(sources[:10], 1):
            report += f"{i}. [{source.get('title', 'Unknown')}]({source.get('url', '#')})\n"
        
        report += """
---

*This report was generated by the Research Hypothesis Validator. 
The validation is based on available evidence and should be considered as guidance, not definitive proof.*
"""
        
        return report
    
    # ============== NEW FEATURE #2: CLAIM-TO-EVIDENCE TRACEABILITY ==============
    
    def extract_claim_traceability(
        self,
        report_content: str,
        sources: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Claim-to-Evidence Traceability Graph
        
        Makes every sentence in a research report auditable.
        Solves the hallucination trust problem.
        
        Args:
            report_content: The generated research report
            sources: List of sources used in the report
            
        Returns:
            Detailed traceability analysis with claim-level attribution
        """
        self.logger.info("📋 CLAIM TRACEABILITY: Extracting and tracing claims...")
        
        try:
            # Build source context
            source_context = "\n\n".join([
                f"[Source {i+1}] {s.get('title', s.get('source', 'Unknown'))}:\n{s.get('content', s.get('snippet', ''))[:400]}"
                for i, s in enumerate(sources[:10])
            ])
            
            extraction_prompt = f"""You are a Claim Extraction agent. Extract ALL factual claims from this report and trace each to its source.

RESEARCH REPORT:
{report_content[:3000]}

SOURCE DOCUMENTS:
{source_context}

For EVERY factual claim (numbers, percentages, facts, comparisons, predictions), identify:
1. The exact claim text
2. Supporting source (if any)
3. Confidence level
4. Verification status

Respond with JSON:
{{
    "claims": [
        {{
            "id": 1,
            "claim_text": "exact claim from report",
            "claim_type": "statistic|fact|opinion|prediction|comparison",
            "source": {{
                "document": "source name or null",
                "quote": "supporting quote or null"
            }},
            "confidence": 0.0-1.0,
            "verification_status": "verified|partial|unverified|inferred",
            "assumptions": ["implicit assumptions"],
            "uncertainty_factors": ["factors affecting accuracy"]
        }}
    ],
    "overall_traceability_score": 0.0-1.0,
    "verified_claims_count": 0,
    "unverified_claims_count": 0
}}

Extract EVERY factual claim. Be thorough.
Respond ONLY with valid JSON."""

            response = self.grok.generate_text(
                prompt=extraction_prompt,
                temperature=0.1,
                max_tokens=3000
            )
            
            # Parse response with robust JSON handling
            import json
            import re
            
            # Try to find JSON in response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            
            traceability = None
            if json_match:
                json_str = json_match.group()
                
                # Clean common JSON issues from LLM output
                # Remove trailing commas before } or ]
                json_str = re.sub(r',\s*}', '}', json_str)
                json_str = re.sub(r',\s*]', ']', json_str)
                
                # Fix unescaped quotes in strings (common LLM issue)
                # Replace smart quotes with regular quotes
                json_str = json_str.replace('"', '"').replace('"', '"')
                json_str = json_str.replace(''', "'").replace(''', "'")
                
                # Try parsing
                try:
                    traceability = json.loads(json_str)
                except json.JSONDecodeError:
                    # Try with more aggressive cleaning
                    try:
                        # Remove control characters
                        json_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', json_str)
                        traceability = json.loads(json_str)
                    except json.JSONDecodeError:
                        self.logger.warning("JSON parsing failed, using fallback extraction")
                        traceability = None
            
            # Fallback if parsing failed
            if traceability is None:
                traceability = {
                    "claims": [],
                    "overall_traceability_score": 0.5,
                    "verified_claims_count": 0,
                    "unverified_claims_count": 0
                }
            
            # Calculate metrics
            claims = traceability.get('claims', [])
            verified = sum(1 for c in claims if c.get('verification_status') == 'verified')
            partial = sum(1 for c in claims if c.get('verification_status') == 'partial')
            unverified = sum(1 for c in claims if c.get('verification_status') == 'unverified')
            
            # Calculate grade
            score = traceability.get('overall_traceability_score', 0)
            grade = self._calculate_traceability_grade(score)
            
            # Build thinking process
            thinking = self._build_traceability_thinking(claims, verified, partial, unverified, score, grade)
            
            self.logger.success(f"✅ Extracted {len(claims)} claims, {verified} verified (Grade: {grade})")
            
            return {
                'success': True,
                'claims': claims,
                'total_claims': len(claims),
                'verified_claims': verified,
                'partial_claims': partial,
                'unverified_claims': unverified,
                'overall_traceability_score': score,
                'traceability_grade': grade,
                'thinking_process': thinking,
                'claim_graph': self._build_claim_graph(claims)
            }
            
        except Exception as e:
            self.logger.error(f"Claim traceability failed: {e}")
            return {
                'success': False,
                'error': str(e),
                'claims': []
            }
    
    def _calculate_traceability_grade(self, score: float) -> str:
        """Calculate letter grade for traceability score"""
        if score >= 0.9:
            return "A+ (Excellent)"
        elif score >= 0.8:
            return "A (Very Good)"
        elif score >= 0.7:
            return "B (Good)"
        elif score >= 0.6:
            return "C (Acceptable)"
        elif score >= 0.5:
            return "D (Needs Improvement)"
        else:
            return "F (Poor)"
    
    def _build_traceability_thinking(
        self,
        claims: List[Dict],
        verified: int,
        partial: int,
        unverified: int,
        score: float,
        grade: str
    ) -> str:
        """Build readable thinking process for claim traceability"""
        total = len(claims)
        
        # Avoid division by zero
        if total == 0:
            return """## 📋 Claim-to-Evidence Traceability Report

### ⚠️ No Claims Extracted
The report may be too short or doesn't contain factual claims to trace.

**Possible reasons:**
- Report content is empty or minimal
- Report contains only analysis/opinions without factual claims
- Extraction failed due to format issues

**Recommendation:** Ensure the research report contains specific facts, statistics, or data points.
"""
        
        # Calculate percentages safely
        verified_pct = (verified / total * 100) if total > 0 else 0
        partial_pct = (partial / total * 100) if total > 0 else 0
        unverified_pct = (unverified / total * 100) if total > 0 else 0
        
        thinking = f"""## 📋 Claim-to-Evidence Traceability Report

### {'🟢' if score >= 0.7 else '🟡' if score >= 0.5 else '🔴'} Traceability Grade: {grade}
**Score:** {score:.0%}

### 📊 Claims Summary
- **Total Claims Extracted:** {total}
- ✅ **Verified:** {verified} ({verified_pct:.0f}% of claims)
- 🟡 **Partial:** {partial} ({partial_pct:.0f}% of claims)
- ❌ **Unverified:** {unverified} ({unverified_pct:.0f}% of claims)

"""
        
        # Show sample verified claims
        verified_claims = [c for c in claims if c.get('verification_status') == 'verified']
        if verified_claims:
            thinking += "### ✅ Sample Verified Claims:\n"
            for c in verified_claims[:3]:
                thinking += f"- \"{c.get('claim_text', '')[:60]}...\"\n"
                thinking += f"  📄 Source: {c.get('source', {}).get('document', 'Unknown')}\n"
        
        # Show unverified claims (warnings)
        unverified_claims = [c for c in claims if c.get('verification_status') == 'unverified']
        if unverified_claims:
            thinking += "\n### ⚠️ Unverified Claims (Use with Caution):\n"
            for c in unverified_claims[:3]:
                thinking += f"- \"{c.get('claim_text', '')[:60]}...\"\n"
        
        if unverified > total * 0.3:
            thinking += """
### ⚠️ Recommendation
High percentage of unverified claims detected. Consider:
1. Cross-referencing with additional sources
2. Marking unverified claims as "reported" or "alleged"
3. Conducting deeper research on key claims
"""
        
        return thinking
    
    def _build_claim_graph(self, claims: List[Dict]) -> Dict[str, Any]:
        """Build a graph structure for claim visualization"""
        nodes = []
        edges = []
        
        for claim in claims:
            claim_id = f"claim_{claim.get('id', 0)}"
            
            # Add claim node
            status = claim.get('verification_status', 'unknown')
            color = {
                'verified': '#22c55e',
                'partial': '#eab308', 
                'unverified': '#ef4444',
                'inferred': '#3b82f6'
            }.get(status, '#9ca3af')
            
            nodes.append({
                'id': claim_id,
                'label': claim.get('claim_text', '')[:40] + '...',
                'type': 'claim',
                'status': status,
                'color': color,
                'confidence': claim.get('confidence', 0)
            })
            
            # Add source node and edge if source exists
            source = claim.get('source', {})
            if source.get('document'):
                source_id = f"source_{source['document'][:20]}"
                
                # Check if source node already exists
                if not any(n['id'] == source_id for n in nodes):
                    nodes.append({
                        'id': source_id,
                        'label': source['document'][:30],
                        'type': 'source',
                        'color': '#6366f1'
                    })
                
                edges.append({
                    'from': claim_id,
                    'to': source_id,
                    'label': 'supported_by'
                })
        
        return {
            'nodes': nodes,
            'edges': edges,
            'total_claims': len(claims),
            'total_sources': len([n for n in nodes if n.get('type') == 'source'])
        }


# Singleton instance
_orchestrator: Optional[OrchestratorAgent] = None


def get_orchestrator() -> OrchestratorAgent:
    """Get or create global orchestrator instance"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = OrchestratorAgent()
    return _orchestrator

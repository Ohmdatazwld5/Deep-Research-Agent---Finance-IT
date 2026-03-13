"""
Pharma Sector Research Agent
Specialized agent for Pharmaceutical sector research.
"""

from typing import Dict, Any
import time

from src.agents.base_agent import BaseResearchAgent
from src.agents.state import ResearchState, ResearchStep
from src.utils.logger import get_logger
from src.services.sector_intelligence import FDAApprovalTracker, PatentCliffAnalyzer  # 🔥 NEW


class PharmaSectorAgent(BaseResearchAgent):
    """Specialized research agent for Pharmaceutical sector"""
    
    def __init__(self):
        super().__init__(sector="Pharma")
        self.logger = get_logger()
        
        # 🔥 FEATURE #3: Sector-specific intelligence trackers
        self.fda_tracker = FDAApprovalTracker()
        self.patent_analyzer = PatentCliffAnalyzer()
        
        # ✅ NEW: Sector-specific system prompt
        self.sector_system_prompt = """You are a Pharmaceutical Sector Research Expert.

SECTOR FOCUS: Pharmaceutical & Biotechnology Companies

Core Expertise:
- Drug development pipelines and R&D efficiency
- Regulatory landscape (FDA, EMA, CDSCO approvals)
- Patent analysis and cliff management
- Generic vs. branded drug dynamics
- Biosimilar market opportunities
- API (Active Pharmaceutical Ingredient) manufacturing
- Clinical trial success rates
- Healthcare policy impacts

Key Metrics to Track:
- R&D spending as % of revenue (industry avg: 15-20%)
- Pipeline strength (drugs in Phase I/II/III)
- Patent expiry timeline and revenue impact
- Generic drug contribution to revenue
- US market revenue % (regulatory arbitrage)
- Biosimilar portfolio growth
- API business margins
- Regulatory approval success rate

Market Dynamics:
- Patent cliff risks and mitigation strategies
- Generic competition and pricing pressure
- Emerging therapeutic areas (oncology, immunology, rare diseases)
- Geographic revenue mix (US, EU, India, EM)
- M&A activity and licensing deals
- Regulatory changes impacting pricing/access

Companies to Monitor:
- Indian Pharma: Sun Pharma, Dr. Reddy's, Cipla, Lupin, Biocon, Aurobindo
- Global Leaders: Pfizer, Novartis, Roche, J&J, Merck, AstraZeneca
- Biotech Innovators: Moderna, BioNTech, Regeneron, Vertex

Research Approach:
1. Analyze pipeline strength and upcoming launches
2. Assess patent expiry risks (next 3-5 years)
3. Evaluate R&D ROI and productivity
4. Track regulatory approvals (FDA/EMA PDUFA dates)
5. Monitor generic competition and pricing trends
6. Identify biosimilar opportunities
7. Assess geographic diversification strategy

Always prioritize:
- Drug pipeline quality over quantity
- Regulatory compliance track record
- R&D efficiency (revenue per R&D dollar)
- Patent protection strength
- Manufacturing quality (FDA warning letters)
"""
        
        # Pharma-specific knowledge
        self.major_companies = [
            "Sun Pharma", "Dr. Reddy's Laboratories", "Cipla", "Lupin",
            "Biocon", "Aurobindo Pharma", "Divi's Laboratories",
            "Torrent Pharmaceuticals", "Alkem Laboratories", "Glenmark"
        ]
        
        self.key_metrics = [
            "r_and_d_spending_percentage",
            "pipeline_strength",
            "patent_expiry_impact",
            "generic_contribution",
            "us_revenue_percentage",
            "regulatory_approvals",
            "biosimilar_portfolio"
        ]
        
        self.trends_to_explore = [
            "biosimilars development",
            "FDA approvals",
            "generic drug pricing",
            "R&D pipeline",
            "patent cliff",
            "API manufacturing",
            "vaccine development"
        ]
    
    def analyze_results(self, state: ResearchState) -> ResearchState:
        """
        Pharma sector-specific analysis of research results.
        """
        self.logger.info("Performing Pharma sector-specific analysis")
        
        try:
            # Extract company mentions from research
            companies_mentioned = self._extract_companies(state)
            
            # Fetch financial data for mentioned companies
            financial_data = {}
            for company in companies_mentioned[:5]:  # Limit to top 5
                ticker = self._get_company_ticker(company)
                if ticker:
                    start_time = time.time()
                    data = self.data_fetcher.get_financials(ticker)
                    duration = time.time() - start_time
                    
                    if data and 'error' not in data:
                        financial_data[company] = data
                        
                        # Log step
                        step = ResearchStep(
                            step_number=state['current_step'] + 1,
                            step_type="data_fetch",
                            description=f"Fetched financial data for {company}",
                            query=ticker,
                            results={'company': company},
                            duration=duration,
                            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
                        )
                        state['research_steps'].append(step)
                        state['current_step'] += 1
                        
                        self.logger.log_research_step(
                            state['current_step'],
                            "data_fetch",
                            f"Financial data for {company}",
                            ticker,
                            1,
                            duration
                        )
            
            state['financial_data'] = financial_data
            
            # Perform Pharma sector analysis
            if financial_data:
                sector_analysis = self._perform_sector_analysis(financial_data, state)
                state['financial_analysis'] = sector_analysis
                
                # Extract Pharma-specific KPIs
                sector_kpis = self._extract_pharma_kpis(financial_data, state)
                state['sector_kpis'] = sector_kpis
            
            # 🔥 FEATURE #3: Extract FDA pipeline intelligence
            web_results = state.get('web_search_results', [])
            if web_results:
                self.logger.info("🏥 Extracting FDA pipeline intelligence...")
                pipeline_info = self.fda_tracker.extract_pipeline_info(web_results)
                state['fda_pipeline'] = pipeline_info
                
                patent_info = self.patent_analyzer.extract_patent_info(web_results)
                state['patent_cliff'] = patent_info
                
                self.logger.success("✅ Sector intelligence extraction complete")
            
            # Generate key findings (only if not already generated to prevent duplication)
            if not state.get('key_findings'):  # ✅ FIX: Only generate once
                key_findings = self._generate_key_findings(state)
                state['key_findings'] = key_findings  # ✅ FIX: Use assignment, not extend (operator.add causes duplication)
            
            state['status'] = "reporting"
            self.logger.success("Pharma sector analysis completed")
            
        except Exception as e:
            self.logger.error(f"Error in Pharma sector analysis: {str(e)}")
            state['error'] = str(e)
            state['status'] = "failed"
        
        return state
    
    def _extract_companies(self, state: ResearchState) -> list:
        """Extract Pharma company names mentioned in research"""
        companies = []
        
        # Check in search results
        for result in state['web_search_results']:
            content = result.get('content', '') + ' ' + result.get('title', '')
            for company in self.major_companies:
                # Handle variations like "Dr. Reddy's" vs "Dr Reddy"
                company_variants = [company, company.replace("'", ""), company.replace(".", "")]
                for variant in company_variants:
                    if variant.lower() in content.lower() and company not in companies:
                        companies.append(company)
                        break
        
        # Check in original query
        for company in self.major_companies:
            company_variants = [company, company.replace("'", ""), company.replace(".", "")]
            for variant in company_variants:
                if variant.lower() in state['original_query'].lower() and company not in companies:
                    companies.append(company)
                    break
        
        self.logger.debug(f"Extracted companies: {companies}")
        return companies
    
    def _extract_companies_dynamic(self, state: ResearchState) -> list:
        """Extract ANY company mentioned (not limited to predefined list)"""
        companies = []
        
        # Use LLM to identify company names in text
        for result in state['web_search_results']:
            content = result.get('content', '')
            
            # Ask Grok: "What pharma companies are mentioned in this text?"
            extracted = self.grok.extract_entities(content, entity_type="pharma_companies")
            companies.extend(extracted)
        
        # Remove duplicates
        return list(set(companies))
    
    def _get_company_ticker(self, company_name: str) -> str:
        """Get stock ticker for Pharma company"""
        # Indian Pharma companies tickers (NSE)
        ticker_map = {
            "Sun Pharma": "SUNPHARMA.NS",
            "Dr. Reddy's Laboratories": "DRREDDY.NS",
            "Cipla": "CIPLA.NS",
            "Lupin": "LUPIN.NS",
            "Biocon": "BIOCON.NS",
            "Aurobindo Pharma": "AUROPHARMA.NS",
            "Divi's Laboratories": "DIVISLAB.NS",
            "Torrent Pharmaceuticals": "TORNTPHARM.NS",
            "Alkem Laboratories": "ALKEM.NS",
            "Glenmark": "GLENMARK.NS"
        }
        
        return ticker_map.get(company_name, "")
    
    def _perform_sector_analysis(
        self,
        financial_data: Dict[str, Any],
        state: ResearchState
    ) -> Dict[str, Any]:
        """Perform comprehensive Pharma sector financial analysis"""
        analysis = {
            'companies_analyzed': list(financial_data.keys()),
            'sector_averages': {},
            'comparative_metrics': {},
            'rd_analysis': {}
        }
        
        # Calculate sector averages and R&D focus using analysis engine
        rd_spending_total = 0
        rd_companies_count = 0
        
        for company, data in financial_data.items():
            try:
                company_analysis = self.analysis_engine.analyze_company(
                    financial_data=data,
                    market_data=None,
                    sector="Pharma"
                )
                
                analysis['comparative_metrics'][company] = company_analysis.get('ratios', {})
                
                # Track R&D spending
                if 'rd_spending' in data:
                    rd_spending_total += data.get('rd_spending', 0)
                    rd_companies_count += 1
                
            except Exception as e:
                self.logger.error(f"Error analyzing {company}: {str(e)}")
        
        # Calculate average R&D spending
        if rd_companies_count > 0:
            analysis['rd_analysis']['avg_rd_spending'] = rd_spending_total / rd_companies_count
        
        return analysis
    
    def _extract_pharma_kpis(
        self,
        financial_data: Dict[str, Any],
        state: ResearchState
    ) -> Dict[str, Any]:
        """Extract Pharma sector-specific KPIs"""
        kpis = {}
        
        for company, data in financial_data.items():
            try:
                company_kpis = self.analysis_engine.sector_analyzer.calculate_pharma_sector_kpis(data)
                kpis[company] = company_kpis
                
            except Exception as e:
                self.logger.error(f"Error calculating KPIs for {company}: {str(e)}")
        
        return kpis
    
    def _generate_key_findings(self, state: ResearchState) -> list:
        """Generate key findings from Pharma sector research"""
        findings = []
        
        # Finding 1: Companies analyzed
        if state['financial_data']:
            companies = list(state['financial_data'].keys())
            findings.append(
                f"Analyzed {len(companies)} Pharmaceutical companies: {', '.join(companies)}"
            )
        
        # Finding 2: Research depth
        findings.append(
            f"Conducted {len(state['research_steps'])} research steps "
            f"across {state['iteration_count']} iterations"
        )
        
        # Finding 3: Data sources
        findings.append(
            f"Gathered insights from {len(state['web_search_results'])} sources"
        )
        
        # Finding 4: R&D focus
        findings.append(
            "Pharma sector analysis emphasizes R&D spending, pipeline strength, "
            "regulatory approvals, generic vs. branded drug mix, and biosimilar development"
        )
        
        # Finding 5: Regulatory landscape
        findings.append(
            "Research includes analysis of FDA approvals, patent expiries, "
            "and regulatory compliance across key markets (US, EU, India)"
        )
        
        return findings
    
    def _get_analysis_context(self, state: ResearchState) -> str:
        """Build context-specific prompt for Pharma analysis"""
        context = f"{self.sector_system_prompt}\n\n"
        context += f"Current Research Query: {state['original_query']}\n\n"
        
        if state.get('financial_data'):
            companies = list(state['financial_data'].keys())
            context += f"Companies under analysis: {', '.join(companies)}\n\n"
        
        context += """Focus your analysis on:
1. R&D pipeline strength and upcoming catalysts
2. Patent expiry risks in next 3-5 years
3. Generic vs. specialty drug revenue mix
4. Regulatory approval trends
5. Geographic revenue diversification
6. Biosimilar portfolio development
7. Manufacturing capabilities (API vertical integration)

Provide data-driven insights with specific metrics and timelines."""
        
        return context


def create_pharma_agent() -> PharmaSectorAgent:
    """Factory function to create Pharma sector agent"""
    return PharmaSectorAgent()

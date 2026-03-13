"""
Report Generator Service
Creates comprehensive, structured financial research reports.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
import json

from src.config.settings import get_settings
from src.utils.logger import get_logger


class ReportTemplate:
    """Base template for reports"""
    
    @staticmethod
    def format_number(value: float, decimals: int = 2, suffix: str = "") -> str:
        """Format number with commas and suffix"""
        if value is None:
            return "N/A"
        
        if abs(value) >= 1e9:
            return f"${value/1e9:.{decimals}f}B{suffix}"
        elif abs(value) >= 1e6:
            return f"${value/1e6:.{decimals}f}M{suffix}"
        elif abs(value) >= 1e3:
            return f"${value/1e3:.{decimals}f}K{suffix}"
        else:
            return f"${value:.{decimals}f}{suffix}"
    
    @staticmethod
    def format_percentage(value: float, decimals: int = 2) -> str:
        """Format percentage"""
        if value is None:
            return "N/A"
        return f"{value:.{decimals}f}%"
    
    @staticmethod
    def create_header(title: str, level: int = 1) -> str:
        """Create markdown header"""
        return f"{'#' * level} {title}\n\n"
    
    @staticmethod
    def create_table(headers: List[str], rows: List[List[Any]]) -> str:
        """Create markdown table"""
        table = "| " + " | ".join(headers) + " |\n"
        table += "| " + " | ".join(["---"] * len(headers)) + " |\n"
        
        for row in rows:
            table += "| " + " | ".join(str(cell) for cell in row) + " |\n"
        
        return table + "\n"
    
    @staticmethod
    def create_section(title: str, content: str, level: int = 2) -> str:
        """Create report section"""
        return f"{'#' * level} {title}\n\n{content}\n\n"


class CompanyReportTemplate(ReportTemplate):
    """Template for company-specific reports"""
    
    def generate(self, data: Dict[str, Any]) -> str:
        """Generate company analysis report"""
        report = []
        
        # Title
        company_name = data.get('company_name', 'Unknown Company')
        symbol = data.get('symbol', '')
        report.append(self.create_header(f"Financial Analysis: {company_name} ({symbol})"))
        
        # Metadata
        report.append(f"**Report Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}\n\n")
        report.append("---\n\n")
        
        # Executive Summary
        if data.get('executive_summary'):
            report.append(self.create_section("Executive Summary", data['executive_summary']))
        
        # Research Quality Metrics (Transparency Section)
        if data.get('quality_metrics'):
            quality = self._generate_quality_metrics(data['quality_metrics'], data)
            report.append(self.create_section("Research Quality Metrics", quality))
        
        # ✅ COMPLETE: Show ALL research steps executed (not just reasoning)
        if data.get('research_steps') and len(data['research_steps']) > 0:
            all_steps_section = self._generate_all_research_steps(data['research_steps'])
            report.append(self.create_section("Complete Research Execution Log", all_steps_section))
        
        # ✨ Research Reasoning Chain (Transparency - shows HOW agent thought between iterations)
        if data.get('research_reasoning') and len(data['research_reasoning']) > 0:
            reasoning_section = self._generate_research_reasoning(data['research_reasoning'])
            report.append(self.create_section("Research Progression & Reasoning", reasoning_section))
        
        # 🤖 NEW: Agentic RAG Intelligence Report
        if data.get('agentic_rag_results') and len(data['agentic_rag_results']) > 0:
            agentic_rag_section = self._generate_agentic_rag_report(data['agentic_rag_results'])
            report.append(self.create_section("🤖 Agentic RAG Intelligence", agentic_rag_section))
        
        # 🔥 FEATURE #2: Research Gaps (if any detected)
        if data.get('research_gaps') and len(data['research_gaps']) > 0:
            gaps_section = self._generate_research_gaps(data['research_gaps'])
            report.append(self.create_section("⚠️ Research Gaps Detected", gaps_section, level=3))
        
        # Company Overview
        if data.get('company_info'):
            overview = self._generate_company_overview(data['company_info'])
            report.append(self.create_section("Company Overview", overview))
        
        # Financial Analysis
        if data.get('financial_analysis'):
            analysis = self._generate_financial_analysis(data['financial_analysis'])
            report.append(self.create_section("Financial Analysis", analysis))
        
        # Sector KPIs
        if data.get('sector_kpis'):
            kpis = self._generate_sector_kpis(data['sector_kpis'], data.get('sector', ''))
            report.append(self.create_section("Sector-Specific KPIs", kpis))
        
        # 🔥 FEATURE #3: Sector-Specific Intelligence Sections
        sector = data.get('sector', '')
        
        # Pharma sector intelligence
        if sector == 'Pharma':
            if data.get('fda_pipeline'):
                from src.services.sector_intelligence import FDAApprovalTracker
                tracker = FDAApprovalTracker()
                pipeline_report = tracker.format_pipeline_report(data['fda_pipeline'])
                report.append(pipeline_report)
            
            if data.get('patent_cliff'):
                from src.services.sector_intelligence import PatentCliffAnalyzer
                analyzer = PatentCliffAnalyzer()
                patent_report = analyzer.format_patent_report(data['patent_cliff'])
                report.append(patent_report)
        
        # IT sector intelligence
        elif sector == 'IT':
            if data.get('deal_wins'):
                from src.services.sector_intelligence import DealWinsTracker
                tracker = DealWinsTracker()
                deals_report = tracker.format_deals_report(data['deal_wins'])
                report.append(deals_report)
            
            if data.get('digital_metrics'):
                from src.services.sector_intelligence import DigitalRevenueTracker
                tracker = DigitalRevenueTracker()
                digital_report = tracker.format_digital_report(data['digital_metrics'])
                report.append(digital_report)
        
        # Competitive Position
        if data.get('competitive_analysis'):
            competitive = self._generate_competitive_analysis(data['competitive_analysis'])
            report.append(self.create_section("Competitive Positioning", competitive))
        
        # Key Findings
        if data.get('key_findings'):
            findings = self._generate_key_findings(data['key_findings'])
            report.append(self.create_section("Key Findings", findings))
        
        # Sources
        if data.get('sources'):
            sources = self._generate_sources(data['sources'])
            report.append(self.create_section("Sources", sources, level=2))
        
        # Disclaimer
        report.append(self._generate_disclaimer())
        
        return "".join(report)
    
    def _generate_company_overview(self, info: Dict[str, Any]) -> str:
        """Generate company overview section"""
        overview = []
        
        overview.append(f"**Sector:** {info.get('sector', 'N/A')}\n\n")
        overview.append(f"**Industry:** {info.get('industry', 'N/A')}\n\n")
        overview.append(f"**Market Cap:** {self.format_number(info.get('market_cap', 0))}\n\n")
        
        if info.get('description'):
            overview.append(f"{info['description']}\n\n")
        
        return "".join(overview)
    
    def _generate_financial_analysis(self, analysis: Dict[str, Any]) -> str:
        """Generate financial analysis section"""
        content = []
        
        # Profitability metrics table
        if analysis.get('profitability'):
            content.append("### Profitability Metrics\n\n")
            metrics = analysis['profitability']
            rows = [
                ["Gross Profit Margin", self.format_percentage(metrics.get('gross_profit_margin'))],
                ["Operating Margin", self.format_percentage(metrics.get('operating_profit_margin'))],
                ["Net Profit Margin", self.format_percentage(metrics.get('net_profit_margin'))],
                ["Return on Equity (ROE)", self.format_percentage(metrics.get('return_on_equity'))],
                ["Return on Assets (ROA)", self.format_percentage(metrics.get('return_on_assets'))],
            ]
            content.append(self.create_table(["Metric", "Value"], rows))
        
        # Valuation metrics
        if analysis.get('valuation'):
            content.append("### Valuation Metrics\n\n")
            metrics = analysis['valuation']
            rows = [
                ["P/E Ratio", f"{metrics.get('pe_ratio', 0):.2f}"],
                ["P/B Ratio", f"{metrics.get('price_to_book', 0):.2f}"],
                ["P/S Ratio", f"{metrics.get('price_to_sales', 0):.2f}"],
                ["EV/EBITDA", f"{metrics.get('ev_to_ebitda', 0):.2f}"],
            ]
            content.append(self.create_table(["Metric", "Value"], rows))
        
        # Financial health
        if analysis.get('financial_health'):
            content.append("### Financial Health\n\n")
            health = analysis['financial_health']
            rows = [
                ["Current Ratio", f"{health.get('current_ratio', 0):.2f}"],
                ["Debt-to-Equity", f"{health.get('debt_to_equity', 0):.2f}"],
                ["Interest Coverage", f"{health.get('interest_coverage', 0):.2f}"],
            ]
            content.append(self.create_table(["Metric", "Value"], rows))
        
        return "".join(content)
    
    def _generate_research_reasoning(self, reasoning_chain: List[Dict]) -> str:
        """
        ✨ Generate research reasoning chain section
        Shows HOW the agent thought through the research process at iteration boundaries
        """
        content = []
        
        content.append("This section shows the agent's thought process between research iterations, "
                      "demonstrating how each discovery led to the next search direction.\n\n")
        
        for item in reasoning_chain:
            step_num = item.get('step', 0)
            reasoning = item.get('reasoning', '')
            
            content.append(f"**Step {step_num}:**  \n")
            content.append(f"🤔 *{reasoning}*\n\n")
        
        content.append("---\n\n")
        
        return "".join(content)
    
    def _generate_all_research_steps(self, research_steps: List) -> str:
        """
        ✅ NEW: Generate complete research execution log showing ALL steps
        Shows every single research step executed with query and results count
        """
        content = []
        
        content.append(f"Complete log of all {len(research_steps)} research steps executed:\n\n")
        
        for step in research_steps:
            step_num = step.get('step_number', 0)
            step_type = step.get('step_type', 'unknown')
            description = step.get('description', '')
            query = step.get('query', '')
            results = step.get('results', {})
            duration = step.get('duration', 0)
            
            # Format based on step type
            if step_type == 'web_search':
                result_count = results.get('count', 0)
                content.append(f"**Step {step_num}** ({step_type}): {description}  \n")
                content.append(f"   → Query: `{query[:100]}{'...' if len(query) > 100 else ''}`  \n")
                content.append(f"   → Results: {result_count} sources | Duration: {duration:.2f}s\n\n")
            elif step_type == 'data_fetch':
                company = results.get('company', 'Unknown')
                content.append(f"**Step {step_num}** ({step_type}): {description}  \n")
                content.append(f"   → Company: {company} | Ticker: `{query}`  \n")
                content.append(f"   → Duration: {duration:.2f}s\n\n")
            else:
                content.append(f"**Step {step_num}** ({step_type}): {description}  \n")
                content.append(f"   → Duration: {duration:.2f}s\n\n")
        
        content.append("---\n\n")
        
        return "".join(content)
    
    def _generate_research_gaps(self, gaps: List[str]) -> str:
        """
        🔥 FEATURE #2: Generate research gaps section
        Shows what critical information is missing
        """
        content = []
        
        content.append("The following gaps were detected during research. "
                      "Consider additional searches for complete coverage:\n\n")
        
        for i, gap in enumerate(gaps, 1):
            content.append(f"{i}. ⚠️ {gap}\n")
        
        content.append("\n**Recommendation:** Consider 3-5 additional targeted searches to fill these gaps.\n\n")
        content.append("---\n\n")
        
        return "".join(content)
    
    def _generate_agentic_rag_report(self, agentic_rag_results: List[Dict[str, Any]]) -> str:
        """
        🤖 NEW: Generate Agentic RAG intelligence report
        Shows advanced RAG with multi-stage retrieval, ReAct reasoning, and contrastive evidence
        """
        content = []
        
        content.append("This section shows the advanced Agentic RAG system's intelligent document retrieval "
                      "using multi-stage pipelines, iterative ReAct loops, and contrastive evidence analysis.\n\n")
        
        for idx, result in enumerate(agentic_rag_results, 1):
            content.append(f"### RAG Iteration {idx}\n\n")
            
            # Confidence and document metrics
            confidence = result.get('confidence', 0)
            total_docs = result.get('total_documents', 0)
            iterations = result.get('iterations', 1)
            
            content.append(f"**Confidence Score:** {confidence:.2%}  \n")
            content.append(f"**Documents Retrieved:** {total_docs}  \n")
            content.append(f"**ReAct Iterations:** {iterations}  \n\n")
            
            # Evidence breakdown
            breakdown = result.get('evidence_breakdown', {})
            content.append("**Evidence Composition:**\n")
            content.append(f"- ✅ Supporting Evidence: {breakdown.get('supporting', 0)} documents\n")
            content.append(f"- ⚠️ Opposing Evidence: {breakdown.get('opposing', 0)} documents\n")
            content.append(f"- ➖ Neutral Evidence: {breakdown.get('neutral', 0)} documents\n")
            content.append(f"- 📊 Average Quality Score: {breakdown.get('avg_quality', 0):.2f}/1.0\n")
            content.append(f"- 🔗 Unique Sources: {breakdown.get('unique_sources', 0)}\n\n")
            
            # ReAct reasoning chain
            if 'reasoning_chain' in result and result['reasoning_chain']:
                content.append("**ReAct Reasoning Chain:**\n\n")
                for i, reasoning in enumerate(result['reasoning_chain'], 1):
                    content.append(f"{i}. {reasoning}\n")
                content.append("\n")
            
            # Quality insights
            if breakdown.get('avg_quality', 0) >= 0.8:
                content.append("✅ **High-quality evidence** with citations and factual content.\n\n")
            elif breakdown.get('avg_quality', 0) >= 0.6:
                content.append("⚠️ **Moderate-quality evidence** - consider additional verification.\n\n")
            else:
                content.append("❌ **Low-quality evidence** - recommend additional research.\n\n")
            
            # Contrastive analysis insight
            if breakdown.get('supporting', 0) > 0 and breakdown.get('opposing', 0) > 0:
                content.append("📊 **Balanced perspective achieved** - found both supporting and opposing evidence.\n\n")
            elif breakdown.get('opposing', 0) > 0:
                content.append("⚠️ **Contradictory evidence found** - careful analysis required.\n\n")
            
            content.append("---\n\n")
        
        return "".join(content)
    
    def _generate_sector_kpis(self, kpis: Dict[str, Any], sector: str) -> str:
        """Generate sector-specific KPIs section"""
        content = []
        
        content.append(f"Key performance indicators specific to the {sector} sector:\n\n")
        
        rows = [[k.replace('_', ' ').title(), f"{v:.2f}"] for k, v in kpis.items()]
        content.append(self.create_table(["KPI", "Value"], rows))
        
        return "".join(content)
    
    def _generate_competitive_analysis(self, analysis: Dict[str, Any]) -> str:
        """Generate competitive analysis section"""
        content = []
        
        if analysis.get('market_position'):
            content.append(f"**Market Position:** {analysis['market_position']}\n\n")
        
        if analysis.get('peer_comparison'):
            content.append("### Peer Comparison\n\n")
            content.append(str(analysis['peer_comparison']))
            content.append("\n\n")
        
        return "".join(content)
    
    def _generate_key_findings(self, findings: List[str]) -> str:
        """Generate key findings section"""
        content = []
        
        for i, finding in enumerate(findings, 1):
            content.append(f"{i}. {finding}\n")
        
        content.append("\n")
        return "".join(content)
    
    def _generate_quality_metrics(self, metrics: Dict[str, Any], data: Dict[str, Any]) -> str:
        """Generate research quality metrics section for transparency"""
        content = []
        
        # Overall Quality Score
        overall_score = metrics.get('overall_score', 0)
        meets_minimum = metrics.get('meets_minimum', False)
        
        content.append(f"**Overall Research Quality:** {overall_score:.1f}% ")
        content.append("✅ **Meets Quality Standards**\n\n" if meets_minimum else "⚠️ **Below Quality Standards**\n\n")
        
        # Research Metrics Table
        rows = [
            ["Research Steps Completed", str(data.get('research_steps', 0))],
            ["Total Sources Consulted", str(data.get('total_sources', 0))],
            ["Analysis Iterations", str(data.get('iteration_count', 0))],
            ["Research Depth Level", data.get('research_depth', 'N/A').title()],
        ]
        content.append(self.create_table(["Metric", "Value"], rows))
        
        # Quality Score Breakdown
        content.append("### Quality Score Breakdown\n\n")
        rows = [
            ["Depth Score", f"{metrics.get('depth_score', 0):.1f}%", "Research thoroughness (40% weight)"],
            ["Breadth Score", f"{metrics.get('breadth_score', 0):.1f}%", "Information diversity (40% weight)"],
            ["Iteration Score", f"{metrics.get('iteration_score', 0):.1f}%", "Analysis refinement (20% weight)"],
        ]
        content.append(self.create_table(["Component", "Score", "Description"], rows))
        
        # Transparency Notice
        content.append("\n> **Research Transparency:** This analysis was conducted through ")
        content.append(f"{data.get('research_steps', 0)} iterative research steps, ")
        content.append(f"consulting {data.get('total_sources', 0)} sources from multiple data providers ")
        content.append("(Tavily, SerpAPI, yfinance, Alpha Vantage) and validated through ")
        content.append(f"{data.get('iteration_count', 0)} analytical iterations.\n\n")
        
        return "".join(content)
    
    def _generate_sources(self, sources: List[Dict[str, str]]) -> str:
        """
        🔥 FEATURE #1: Generate sources section with ID numbering for inline citations
        Sources now include [1], [2], [3] IDs for traceability
        """
        import urllib.parse
        
        content = []
        
        content.append("All sources are numbered for traceability. "
                      "Inline citations [1], [2], [3] throughout the report refer to these sources.\n\n")
        
        for source in sources:
            source_id = source.get('id', 0)
            title = source.get('title', 'Unknown')
            url = source.get('url', '')
            source_type = source.get('type', 'web_search')
            
            # Clean title of special characters that break markdown
            title_clean = title.replace('[', '(').replace(']', ')').replace('*', '')
            
            if url:
                # Escape URL properly for markdown
                url_escaped = url.replace('(', '%28').replace(')', '%29')
                content.append(f"**[{source_id}]** [{title_clean}]({url_escaped}) - *{source_type}*\n")
            else:
                content.append(f"**[{source_id}]** {title_clean} - *{source_type}*\n")
        
        content.append("\n")
        return "".join(content)
    
    def _generate_disclaimer(self) -> str:
        """Generate disclaimer"""
        disclaimer = """---

## Disclaimer

This report is generated by an AI-powered financial research system and is for informational purposes only. 
It should not be considered as financial advice or a recommendation to buy or sell any securities. 
Always consult with a qualified financial advisor before making investment decisions.

The data and analysis presented in this report are based on publicly available information and may not be 
completely accurate or up-to-date. Past performance is not indicative of future results.

"""
        return disclaimer


class SectorReportTemplate(ReportTemplate):
    """Template for sector analysis reports"""
    
    def generate(self, data: Dict[str, Any]) -> str:
        """Generate sector analysis report"""
        report = []
        
        sector = data.get('sector', 'Unknown Sector')
        report.append(self.create_header(f"{sector} Sector Analysis"))
        
        report.append(f"**Report Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}\n\n")
        report.append("---\n\n")
        
        # Executive Summary
        if data.get('executive_summary'):
            report.append(self.create_section("Executive Summary", data['executive_summary']))
        
        # Research Quality Metrics (Transparency Section)
        if data.get('quality_metrics'):
            quality = CompanyReportTemplate()._generate_quality_metrics(data['quality_metrics'], data)
            report.append(self.create_section("Research Quality Metrics", quality))
        
        # ✅ COMPLETE: Show ALL research steps executed
        if data.get('research_steps') and len(data['research_steps']) > 0:
            all_steps_section = CompanyReportTemplate()._generate_all_research_steps(data['research_steps'])
            report.append(self.create_section("Complete Research Execution Log", all_steps_section))
        
        # ✨ Research Reasoning Chain (shows thinking between iterations)
        if data.get('research_reasoning') and len(data['research_reasoning']) > 0:
            reasoning_section = CompanyReportTemplate()._generate_research_reasoning(data['research_reasoning'])
            report.append(self.create_section("Research Progression & Reasoning", reasoning_section))
        
        # Market Overview
        if data.get('market_overview'):
            report.append(self.create_section("Market Overview", data['market_overview']))
        
        # Key Players
        if data.get('key_players'):
            players = self._generate_key_players(data['key_players'])
            report.append(self.create_section("Key Players", players))
        
        # Trends
        if data.get('trends'):
            trends = self._generate_trends(data['trends'])
            report.append(self.create_section("Industry Trends", trends))
        
        # Opportunities & Risks
        if data.get('opportunities') or data.get('risks'):
            opps_risks = self._generate_opportunities_risks(
                data.get('opportunities', []),
                data.get('risks', [])
            )
            report.append(self.create_section("Opportunities & Risks", opps_risks))
        
        # Sources
        if data.get('sources'):
            sources = CompanyReportTemplate._generate_sources(self, data['sources'])
            report.append(self.create_section("Sources", sources))
        
        return "".join(report)
    
    def _generate_key_players(self, players: List[Dict[str, Any]]) -> str:
        """Generate key players section"""
        content = []
        
        for player in players:
            content.append(f"### {player.get('name', 'Unknown')}\n\n")
            content.append(f"- **Market Share:** {player.get('market_share', 'N/A')}\n")
            content.append(f"- **Revenue:** {self.format_number(player.get('revenue', 0))}\n")
            content.append(f"- **Key Strengths:** {player.get('strengths', 'N/A')}\n\n")
        
        return "".join(content)
    
    def _generate_trends(self, trends: List[str]) -> str:
        """Generate trends section"""
        content = []
        
        for i, trend in enumerate(trends, 1):
            content.append(f"{i}. {trend}\n")
        
        content.append("\n")
        return "".join(content)
    
    def _generate_opportunities_risks(
        self,
        opportunities: List[str],
        risks: List[str]
    ) -> str:
        """Generate opportunities and risks section"""
        content = []
        
        if opportunities:
            content.append("### Opportunities\n\n")
            for opp in opportunities:
                content.append(f"- {opp}\n")
            content.append("\n")
        
        if risks:
            content.append("### Risks\n\n")
            for risk in risks:
                content.append(f"- {risk}\n")
            content.append("\n")
        
        return "".join(content)


class ReportGenerator:
    """Main report generator orchestrating all templates"""
    
    def __init__(self):
        self.settings = get_settings()
        self.logger = get_logger()
        self.company_template = CompanyReportTemplate()
        self.sector_template = SectorReportTemplate()
    
    def generate_report(
        self,
        report_type: str,
        data: Dict[str, Any],
        save_path: Optional[str] = None
    ) -> str:
        """
        Generate report based on type.
        
        Args:
            report_type: Type of report ("company", "sector", "comparative")
            data: Report data
            save_path: Optional path to save report
        
        Returns:
            Generated report as markdown string
        """
        self.logger.info(f"Generating {report_type} report")
        
        if report_type == "company":
            report = self.company_template.generate(data)
        elif report_type == "sector":
            report = self.sector_template.generate(data)
        else:
            report = self._generate_generic_report(data)
        
        # Save report if path provided
        if save_path:
            self.save_report(report, save_path)
        
        return report
    
    def _generate_generic_report(self, data: Dict[str, Any]) -> str:
        """Generate generic report for unknown types"""
        report = []
        
        report.append(f"# Research Report\n\n")
        report.append(f"**Generated:** {datetime.now().strftime('%B %d, %Y at %H:%M')}\n\n")
        report.append("---\n\n")
        
        for key, value in data.items():
            if isinstance(value, (str, int, float)):
                report.append(f"## {key.replace('_', ' ').title()}\n\n{value}\n\n")
        
        return "".join(report)
    
    def save_report(self, content: str, filepath: str) -> bool:
        """
        Save report to file.
        
        Args:
            content: Report content
            filepath: File path to save to
        
        Returns:
            Success status
        """
        try:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.success(f"Report saved to: {filepath}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving report: {str(e)}")
            return False


# Singleton instance
_report_generator: Optional[ReportGenerator] = None


def get_report_generator() -> ReportGenerator:
    """Get or create global report generator instance"""
    global _report_generator
    if _report_generator is None:
        _report_generator = ReportGenerator()
    return _report_generator

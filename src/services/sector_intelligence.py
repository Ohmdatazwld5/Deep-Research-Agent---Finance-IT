"""
Sector-Specific Intelligence Features
Provides specialized tracking for IT and Pharma sectors.
🔥 FEATURE #3: Sector-Specific Intelligence
"""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import re

from src.utils.logger import get_logger


class FDAApprovalTracker:
    """
    🔥 FEATURE #3: Track FDA approvals and drug pipeline for Pharma sector
    Monitors pipeline drugs, approval timelines, and regulatory status
    """
    
    def __init__(self):
        self.logger = get_logger()
    
    def extract_pipeline_info(self, research_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Extract drug pipeline information from research results
        
        Returns:
            Dict with pipeline drugs, phases, expected approvals
        """
        pipeline = {
            'phase_3_drugs': [],
            'phase_2_drugs': [],
            'phase_1_drugs': [],
            'recent_approvals': [],
            'pdufa_dates': [],  # FDA decision dates
            'clinical_trials': []
        }
        
        # Keywords to identify pipeline info
        phase_keywords = {
            'phase 3': 'phase_3_drugs',
            'phase iii': 'phase_3_drugs',
            'phase 2': 'phase_2_drugs',
            'phase ii': 'phase_2_drugs',
            'phase 1': 'phase_1_drugs',
            'phase i': 'phase_1_drugs',
        }
        
        approval_keywords = ['fda approved', 'approval', 'cleared by fda', 'authorized']
        pdufa_keywords = ['pdufa', 'pdufa date', 'fda decision', 'regulatory decision']
        
        for result in research_results:
            content = result.get('content', '').lower()
            title = result.get('title', '')
            
            # Extract phase information
            for keyword, pipeline_key in phase_keywords.items():
                if keyword in content:
                    # Try to extract drug name (simplified pattern)
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            pipeline[pipeline_key].append({
                                'context': sentence.strip()[:200],
                                'source_title': title,
                                'source_id': result.get('source_id', 0)
                            })
            
            # Extract approval information
            for keyword in approval_keywords:
                if keyword in content:
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            pipeline['recent_approvals'].append({
                                'context': sentence.strip()[:200],
                                'source_title': title,
                                'source_id': result.get('source_id', 0)
                            })
            
            # Extract PDUFA dates
            for keyword in pdufa_keywords:
                if keyword in content:
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            pipeline['pdufa_dates'].append({
                                'context': sentence.strip()[:200],
                                'source_title': title,
                                'source_id': result.get('source_id', 0)
                            })
        
        # Deduplicate and limit results
        for key in pipeline:
            if isinstance(pipeline[key], list):
                # Remove duplicates based on context
                seen = set()
                unique_items = []
                for item in pipeline[key]:
                    context = item.get('context', '')
                    if context and context not in seen:
                        seen.add(context)
                        unique_items.append(item)
                pipeline[key] = unique_items[:5]  # Limit to top 5
        
        total_findings = sum(len(v) for v in pipeline.values() if isinstance(v, list))
        self.logger.info(f"📊 FDA Pipeline Tracker: Found {total_findings} pipeline items")
        
        return pipeline
    
    def format_pipeline_report(self, pipeline: Dict[str, Any]) -> str:
        """Format pipeline information for report"""
        content = []
        
        content.append("### 🏥 Drug Pipeline Intelligence\n\n")
        content.append("*Extracted from research sources*\n\n")
        
        # Phase 3 (closest to approval)
        if pipeline['phase_3_drugs']:
            content.append("#### Phase 3 Clinical Trials (Near Approval)\n\n")
            for item in pipeline['phase_3_drugs']:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        # Recent approvals
        if pipeline['recent_approvals']:
            content.append("#### Recent FDA Approvals\n\n")
            for item in pipeline['recent_approvals'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        # PDUFA dates
        if pipeline['pdufa_dates']:
            content.append("#### Upcoming Regulatory Decisions\n\n")
            for item in pipeline['pdufa_dates']:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        # Phase 2
        if pipeline['phase_2_drugs']:
            content.append("#### Phase 2 Clinical Trials\n\n")
            for item in pipeline['phase_2_drugs'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if not any(pipeline.values()):
            content.append("*No pipeline information found in research sources.*\n\n")
        
        return "".join(content)


class PatentCliffAnalyzer:
    """
    🔥 FEATURE #3: Analyze patent expiries and revenue impact for Pharma sector
    Tracks patent expirations and potential revenue at risk
    """
    
    def __init__(self):
        self.logger = get_logger()
    
    def extract_patent_info(self, research_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract patent expiry information"""
        patent_info = {
            'expiring_soon': [],  # Next 1-2 years
            'medium_term': [],    # 2-5 years
            'revenue_impact': []
        }
        
        keywords = [
            'patent expir', 'patent cliff', 'loss of exclusivity', 
            'generic competition', 'patent protection'
        ]
        
        for result in research_results:
            content = result.get('content', '').lower()
            title = result.get('title', '')
            
            for keyword in keywords:
                if keyword in content:
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            # Categorize by timeline
                            if any(year in sentence for year in ['2026', '2027', 'next year', 'upcoming']):
                                patent_info['expiring_soon'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
                            elif any(year in sentence for year in ['2028', '2029', '2030']):
                                patent_info['medium_term'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
                            
                            # Look for revenue impact mentions
                            if any(word in sentence for word in ['revenue', 'sales', 'million', 'billion']):
                                patent_info['revenue_impact'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
        
        # Deduplicate
        for key in patent_info:
            seen = set()
            unique = []
            for item in patent_info[key]:
                ctx = item['context']
                if ctx not in seen:
                    seen.add(ctx)
                    unique.append(item)
            patent_info[key] = unique[:5]
        
        total = sum(len(v) for v in patent_info.values())
        self.logger.info(f"📊 Patent Cliff Analyzer: Found {total} patent-related items")
        
        return patent_info
    
    def format_patent_report(self, patent_info: Dict[str, Any]) -> str:
        """Format patent information for report"""
        content = []
        
        content.append("### ⚠️ Patent Cliff Analysis\n\n")
        
        if patent_info['expiring_soon']:
            content.append("#### Imminent Patent Expiries (2026-2027)\n\n")
            for item in patent_info['expiring_soon']:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if patent_info['revenue_impact']:
            content.append("#### Revenue Impact Estimates\n\n")
            for item in patent_info['revenue_impact'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if not any(patent_info.values()):
            content.append("*No patent expiry information found in research sources.*\n\n")
        
        return "".join(content)


class DealWinsTracker:
    """
    🔥 FEATURE #3: Track large deal wins and contracts for IT sector
    Monitors TCV (Total Contract Value) and major client announcements
    """
    
    def __init__(self):
        self.logger = get_logger()
    
    def extract_deal_wins(self, research_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract deal wins information"""
        deals = {
            'major_deals': [],
            'tcv_mentions': [],
            'client_wins': []
        }
        
        deal_keywords = ['deal win', 'contract', 'engagement', 'partnership', 'tcv', 'total contract value']
        client_keywords = ['client', 'customer', 'enterprise', 'fortune 500']
        value_keywords = ['million', 'billion', '$']
        
        for result in research_results:
            content = result.get('content', '').lower()
            title = result.get('title', '')
            
            # Look for deal announcements
            for keyword in deal_keywords:
                if keyword in content:
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            # Check if includes value mention
                            has_value = any(val_kw in sentence for val_kw in value_keywords)
                            
                            if has_value:
                                deals['tcv_mentions'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
                            else:
                                deals['major_deals'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
            
            # Look for client wins
            for keyword in client_keywords:
                if keyword in content and any(deal_kw in content for deal_kw in ['new', 'win', 'announced', 'signed']):
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            deals['client_wins'].append({
                                'context': sentence.strip()[:200],
                                'source_title': title,
                                'source_id': result.get('source_id', 0)
                            })
        
        # Deduplicate
        for key in deals:
            seen = set()
            unique = []
            for item in deals[key]:
                ctx = item['context']
                if ctx not in seen:
                    seen.add(ctx)
                    unique.append(item)
            deals[key] = unique[:5]
        
        total = sum(len(v) for v in deals.values())
        self.logger.info(f"📊 Deal Wins Tracker: Found {total} deal-related items")
        
        return deals
    
    def format_deals_report(self, deals: Dict[str, Any]) -> str:
        """Format deal wins for report"""
        content = []
        
        content.append("### 💼 Major Deal Wins & Client Announcements\n\n")
        
        if deals['tcv_mentions']:
            content.append("#### High-Value Contract Wins\n\n")
            for item in deals['tcv_mentions']:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if deals['client_wins']:
            content.append("#### Notable Client Acquisitions\n\n")
            for item in deals['client_wins'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if deals['major_deals']:
            content.append("#### Other Significant Deals\n\n")
            for item in deals['major_deals'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if not any(deals.values()):
            content.append("*No major deal announcements found in research sources.*\n\n")
        
        return "".join(content)


class DigitalRevenueTracker:
    """
    🔥 FEATURE #3: Track digital/cloud revenue trends for IT sector
    Monitors digital transformation revenue percentage and growth
    """
    
    def __init__(self):
        self.logger = get_logger()
    
    def extract_digital_metrics(self, research_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract digital revenue information"""
        digital_info = {
            'revenue_percentage': [],
            'growth_trends': [],
            'cloud_business': []
        }
        
        digital_keywords = ['digital revenue', 'digital transformation', 'cloud revenue', 'digital business']
        percentage_pattern = r'(\d+(?:\.\d+)?)\s*%'
        
        for result in research_results:
            content = result.get('content', '').lower()
            title = result.get('title', '')
            
            for keyword in digital_keywords:
                if keyword in content:
                    sentences = content.split('.')
                    for sentence in sentences:
                        if keyword in sentence:
                            # Look for percentage mentions
                            if '%' in sentence or 'percent' in sentence:
                                digital_info['revenue_percentage'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
                            
                            # Look for growth mentions
                            if any(word in sentence for word in ['growth', 'growing', 'increase', 'expanded']):
                                digital_info['growth_trends'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
                            
                            # Cloud-specific
                            if 'cloud' in sentence:
                                digital_info['cloud_business'].append({
                                    'context': sentence.strip()[:200],
                                    'source_title': title,
                                    'source_id': result.get('source_id', 0)
                                })
        
        # Deduplicate
        for key in digital_info:
            seen = set()
            unique = []
            for item in digital_info[key]:
                ctx = item['context']
                if ctx not in seen:
                    seen.add(ctx)
                    unique.append(item)
            digital_info[key] = unique[:5]
        
        total = sum(len(v) for v in digital_info.values())
        self.logger.info(f"📊 Digital Revenue Tracker: Found {total} digital revenue items")
        
        return digital_info
    
    def format_digital_report(self, digital_info: Dict[str, Any]) -> str:
        """Format digital revenue information for report"""
        content = []
        
        content.append("### 💻 Digital Revenue & Cloud Business Trends\n\n")
        
        if digital_info['revenue_percentage']:
            content.append("#### Digital Revenue Contribution\n\n")
            for item in digital_info['revenue_percentage']:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if digital_info['growth_trends']:
            content.append("#### Growth Trends\n\n")
            for item in digital_info['growth_trends'][:3]:
                source_id = item.get('source_id', 0)
                content.append(f"- {item['context']}")
                if source_id:
                    content.append(f" **[{source_id}]**")
                content.append("\n")
            content.append("\n")
        
        if not any(digital_info.values()):
            content.append("*No digital revenue information found in research sources.*\n\n")
        
        return "".join(content)

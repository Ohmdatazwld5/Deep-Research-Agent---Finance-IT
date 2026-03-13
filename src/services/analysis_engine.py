"""
Financial Analysis Engine
Programmatic calculations for financial metrics, ratios, and analysis.
Ensures mathematical accuracy without relying on LLM calculations.
Includes cross-verification and multi-source validation.
"""

from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import pandas as pd
import numpy as np
from dataclasses import dataclass
from enum import Enum

from src.config.settings import get_settings, FINANCIAL_METRICS, SECTOR_KPIS
from src.utils.logger import get_logger


class ValidationStatus(Enum):
    """Validation status for financial data"""
    VERIFIED = "verified"
    PARTIAL = "partial"
    UNVERIFIED = "unverified"
    CONFLICT = "conflict"
    ERROR = "error"


@dataclass
class ValidationResult:
    """Result of data validation"""
    status: ValidationStatus
    confidence: float  # 0.0 - 1.0
    sources_checked: int
    discrepancies: List[Dict[str, Any]]
    verified_values: Dict[str, float]
    warnings: List[str]


class FinancialCalculator:
    """Programmatic financial calculations"""
    
    def __init__(self):
        self.logger = get_logger()
    
    @staticmethod
    def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
        """Safe division with default value"""
        try:
            if denominator == 0 or denominator is None:
                return default
            return numerator / denominator
        except (TypeError, ZeroDivisionError):
            return default
    
    def calculate_profitability_ratios(self, financials: Dict[str, float]) -> Dict[str, float]:
        """
        Calculate profitability ratios.
        
        Args:
            financials: Dict with revenue, gross_profit, operating_income, net_income, etc.
        
        Returns:
            Dict of profitability ratios
        """
        revenue = financials.get('revenue', 0)
        gross_profit = financials.get('gross_profit', 0)
        operating_income = financials.get('operating_income', 0)
        net_income = financials.get('net_income', 0)
        total_assets = financials.get('total_assets', 0)
        total_equity = financials.get('total_equity', 0)
        
        return {
            'gross_profit_margin': self.safe_divide(gross_profit, revenue) * 100,
            'operating_profit_margin': self.safe_divide(operating_income, revenue) * 100,
            'net_profit_margin': self.safe_divide(net_income, revenue) * 100,
            'return_on_assets': self.safe_divide(net_income, total_assets) * 100,
            'return_on_equity': self.safe_divide(net_income, total_equity) * 100,
        }
    
    def calculate_liquidity_ratios(self, financials: Dict[str, float]) -> Dict[str, float]:
        """Calculate liquidity ratios"""
        current_assets = financials.get('current_assets', 0)
        current_liabilities = financials.get('current_liabilities', 0)
        cash = financials.get('cash', 0)
        inventory = financials.get('inventory', 0)
        
        quick_assets = current_assets - inventory
        
        return {
            'current_ratio': self.safe_divide(current_assets, current_liabilities),
            'quick_ratio': self.safe_divide(quick_assets, current_liabilities),
            'cash_ratio': self.safe_divide(cash, current_liabilities),
            'working_capital': current_assets - current_liabilities
        }
    
    def calculate_leverage_ratios(self, financials: Dict[str, float]) -> Dict[str, float]:
        """Calculate leverage/solvency ratios"""
        total_debt = financials.get('total_debt', 0)
        total_equity = financials.get('total_equity', 0)
        total_assets = financials.get('total_assets', 0)
        operating_income = financials.get('operating_income', 0)
        interest_expense = financials.get('interest_expense', 0)
        
        return {
            'debt_to_equity': self.safe_divide(total_debt, total_equity),
            'debt_to_assets': self.safe_divide(total_debt, total_assets),
            'equity_ratio': self.safe_divide(total_equity, total_assets),
            'interest_coverage': self.safe_divide(operating_income, interest_expense)
        }
    
    def calculate_efficiency_ratios(self, financials: Dict[str, float]) -> Dict[str, float]:
        """Calculate efficiency/activity ratios"""
        revenue = financials.get('revenue', 0)
        total_assets = financials.get('total_assets', 0)
        inventory = financials.get('inventory', 0)
        accounts_receivable = financials.get('accounts_receivable', 0)
        cogs = financials.get('cost_of_goods_sold', 0)
        
        return {
            'asset_turnover': self.safe_divide(revenue, total_assets),
            'inventory_turnover': self.safe_divide(cogs, inventory),
            'receivables_turnover': self.safe_divide(revenue, accounts_receivable),
            'days_sales_outstanding': self.safe_divide(accounts_receivable * 365, revenue)
        }
    
    def calculate_valuation_ratios(
        self,
        financials: Dict[str, float],
        market_data: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate valuation ratios"""
        market_cap = market_data.get('market_cap', 0)
        enterprise_value = market_data.get('enterprise_value', 0)
        
        net_income = financials.get('net_income', 0)
        book_value = financials.get('total_equity', 0)
        revenue = financials.get('revenue', 0)
        ebitda = financials.get('ebitda', 0)
        earnings_growth = financials.get('earnings_growth', 0)
        
        pe_ratio = self.safe_divide(market_cap, net_income)
        
        return {
            'pe_ratio': pe_ratio,
            'price_to_book': self.safe_divide(market_cap, book_value),
            'price_to_sales': self.safe_divide(market_cap, revenue),
            'ev_to_ebitda': self.safe_divide(enterprise_value, ebitda),
            'peg_ratio': self.safe_divide(pe_ratio, earnings_growth) if earnings_growth else 0
        }
    
    def calculate_growth_rates(
        self,
        current_period: Dict[str, float],
        previous_period: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate YoY growth rates"""
        metrics = ['revenue', 'net_income', 'ebitda', 'total_assets', 'book_value']
        growth_rates = {}
        
        for metric in metrics:
            current = current_period.get(metric, 0)
            previous = previous_period.get(metric, 0)
            
            growth = self.safe_divide((current - previous), previous) * 100
            growth_rates[f'{metric}_growth'] = growth
        
        return growth_rates
    
    def calculate_all_ratios(
        self,
        financials: Dict[str, float],
        market_data: Optional[Dict[str, float]] = None
    ) -> Dict[str, float]:
        """Calculate all financial ratios"""
        ratios = {}
        
        ratios.update(self.calculate_profitability_ratios(financials))
        ratios.update(self.calculate_liquidity_ratios(financials))
        ratios.update(self.calculate_leverage_ratios(financials))
        ratios.update(self.calculate_efficiency_ratios(financials))
        
        if market_data:
            ratios.update(self.calculate_valuation_ratios(financials, market_data))
        
        return ratios


class SectorAnalyzer:
    """Sector-specific analysis"""
    
    def __init__(self):
        self.logger = get_logger()
        self.settings = get_settings()
    
    def calculate_it_sector_kpis(self, company_data: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate IT sector-specific KPIs.
        
        Args:
            company_data: Company financial and operational data
        
        Returns:
            Dict of IT sector KPIs
        """
        kpis = {}
        
        # Revenue per employee
        revenue = company_data.get('revenue', 0)
        employees = company_data.get('employees', 0)
        kpis['revenue_per_employee'] = FinancialCalculator.safe_divide(revenue, employees)
        
        # Operating margin
        operating_income = company_data.get('operating_income', 0)
        kpis['operating_margin'] = FinancialCalculator.safe_divide(operating_income, revenue) * 100
        
        # Digital revenue percentage
        digital_revenue = company_data.get('digital_revenue', 0)
        kpis['digital_revenue_percentage'] = FinancialCalculator.safe_divide(digital_revenue, revenue) * 100
        
        # Utilization rate
        kpis['utilization_rate'] = company_data.get('utilization_rate', 0)
        
        # Attrition rate
        kpis['attrition_rate'] = company_data.get('attrition_rate', 0)
        
        self.logger.debug(f"Calculated {len(kpis)} IT sector KPIs")
        return kpis
    
    def calculate_pharma_sector_kpis(self, company_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate Pharma sector-specific KPIs"""
        kpis = {}
        
        revenue = company_data.get('revenue', 0)
        
        # R&D spending percentage
        rd_spending = company_data.get('rd_spending', 0)
        kpis['rd_spending_percentage'] = FinancialCalculator.safe_divide(rd_spending, revenue) * 100
        
        # Generic contribution
        generic_revenue = company_data.get('generic_revenue', 0)
        kpis['generic_contribution'] = FinancialCalculator.safe_divide(generic_revenue, revenue) * 100
        
        # US revenue percentage
        us_revenue = company_data.get('us_revenue', 0)
        kpis['us_revenue_percentage'] = FinancialCalculator.safe_divide(us_revenue, revenue) * 100
        
        # Pipeline strength (number of drugs)
        kpis['pipeline_drugs'] = company_data.get('pipeline_drugs', 0)
        
        # Regulatory approvals
        kpis['regulatory_approvals'] = company_data.get('regulatory_approvals', 0)
        
        self.logger.debug(f"Calculated {len(kpis)} Pharma sector KPIs")
        return kpis


class ComparativeAnalyzer:
    """Comparative analysis across companies"""
    
    def __init__(self):
        self.logger = get_logger()
    
    def compare_companies(
        self,
        companies_data: List[Dict[str, Any]],
        metrics: List[str]
    ) -> pd.DataFrame:
        """
        Compare multiple companies on selected metrics.
        
        Args:
            companies_data: List of company data dictionaries
            metrics: List of metric names to compare
        
        Returns:
            Pandas DataFrame with comparison
        """
        comparison_data = []
        
        for company in companies_data:
            company_metrics = {'company': company.get('name', company.get('symbol', 'Unknown'))}
            
            for metric in metrics:
                company_metrics[metric] = company.get(metric, 0)
            
            comparison_data.append(company_metrics)
        
        df = pd.DataFrame(comparison_data)
        self.logger.debug(f"Created comparison for {len(companies_data)} companies on {len(metrics)} metrics")
        
        return df
    
    def rank_companies(
        self,
        companies_data: List[Dict[str, Any]],
        metric: str,
        ascending: bool = False
    ) -> List[Tuple[str, float]]:
        """
        Rank companies by a specific metric.
        
        Args:
            companies_data: List of company data
            metric: Metric to rank by
            ascending: Ranking order
        
        Returns:
            List of (company_name, metric_value) tuples sorted
        """
        rankings = []
        
        for company in companies_data:
            name = company.get('name', company.get('symbol', 'Unknown'))
            value = company.get(metric, 0)
            rankings.append((name, value))
        
        rankings.sort(key=lambda x: x[1], reverse=not ascending)
        
        return rankings
    
    def calculate_sector_averages(
        self,
        companies_data: List[Dict[str, Any]],
        metrics: List[str]
    ) -> Dict[str, float]:
        """Calculate average metrics for a sector"""
        if not companies_data:
            return {}
        
        averages = {}
        
        for metric in metrics:
            values = [c.get(metric, 0) for c in companies_data if c.get(metric) is not None]
            averages[f'{metric}_avg'] = np.mean(values) if values else 0
            averages[f'{metric}_median'] = np.median(values) if values else 0
            averages[f'{metric}_std'] = np.std(values) if values else 0
        
        return averages


class TrendAnalyzer:
    """Time-series trend analysis"""
    
    def __init__(self):
        self.logger = get_logger()
    
    def calculate_trend(
        self,
        time_series_data: pd.DataFrame,
        column: str
    ) -> Dict[str, Any]:
        """
        Calculate trend for a time series.
        
        Args:
            time_series_data: DataFrame with datetime index and data columns
            column: Column name to analyze
        
        Returns:
            Dict with trend statistics
        """
        if column not in time_series_data.columns:
            return {}
        
        data = time_series_data[column].dropna()
        
        if len(data) < 2:
            return {}
        
        # Calculate trend metrics
        first_value = data.iloc[0]
        last_value = data.iloc[-1]
        total_change = last_value - first_value
        pct_change = ((last_value - first_value) / first_value * 100) if first_value != 0 else 0
        
        # Moving averages
        ma_30 = data.rolling(window=min(30, len(data))).mean().iloc[-1]
        ma_90 = data.rolling(window=min(90, len(data))).mean().iloc[-1]
        
        return {
            'current_value': last_value,
            'starting_value': first_value,
            'total_change': total_change,
            'percent_change': pct_change,
            'moving_avg_30d': ma_30,
            'moving_avg_90d': ma_90,
            'max_value': data.max(),
            'min_value': data.min(),
            'volatility': data.std()
        }


class CalculationVerifier:
    """
    Cross-verification layer for financial calculations.
    Validates computed metrics using multiple calculation methods.
    """
    
    def __init__(self):
        self.logger = get_logger()
        self.tolerance = 0.05  # 5% tolerance for calculation differences
    
    def verify_dupont_identity(self, ratios: Dict[str, float]) -> ValidationResult:
        """
        Verify DuPont identity: ROE = Net Margin × Asset Turnover × Equity Multiplier
        This is a fundamental financial identity that must hold true.
        """
        discrepancies = []
        warnings = []
        
        try:
            roe = ratios.get('return_on_equity', 0)
            net_margin = ratios.get('net_profit_margin', 0)
            asset_turnover = ratios.get('asset_turnover', 0)
            
            # Calculate equity multiplier from debt-to-equity
            debt_to_equity = ratios.get('debt_to_equity', 0)
            equity_multiplier = 1 + debt_to_equity
            
            # Calculated ROE via DuPont
            calculated_roe = net_margin * asset_turnover * equity_multiplier
            
            # Compare with reported ROE
            if roe != 0:
                difference = abs(roe - calculated_roe) / abs(roe)
                if difference > self.tolerance:
                    discrepancies.append({
                        'metric': 'ROE',
                        'reported_value': roe,
                        'calculated_value': calculated_roe,
                        'difference_pct': difference * 100,
                        'method': 'DuPont Identity'
                    })
                    
            confidence = 1.0 - min(len(discrepancies) * 0.2, 0.5)
            status = ValidationStatus.VERIFIED if not discrepancies else ValidationStatus.PARTIAL
            
            return ValidationResult(
                status=status,
                confidence=confidence,
                sources_checked=1,
                discrepancies=discrepancies,
                verified_values={'roe_dupont': calculated_roe, 'roe_direct': roe},
                warnings=warnings
            )
        except Exception as e:
            self.logger.warning(f"DuPont verification failed: {e}")
            return ValidationResult(
                status=ValidationStatus.ERROR,
                confidence=0.0,
                sources_checked=0,
                discrepancies=[],
                verified_values={},
                warnings=[str(e)]
            )
    
    def verify_liquidity_ratios(self, financial_data: Dict[str, Any], ratios: Dict[str, float]) -> ValidationResult:
        """
        Verify liquidity ratios are mathematically consistent.
        Current Ratio >= Quick Ratio >= Cash Ratio (always true)
        """
        discrepancies = []
        warnings = []
        
        current_ratio = ratios.get('current_ratio', 0)
        quick_ratio = ratios.get('quick_ratio', 0)
        cash_ratio = ratios.get('cash_ratio', 0)
        
        # Verify ratio hierarchy
        if quick_ratio > current_ratio * (1 + self.tolerance):
            discrepancies.append({
                'metric': 'Quick Ratio',
                'issue': 'Quick ratio cannot exceed current ratio',
                'quick_ratio': quick_ratio,
                'current_ratio': current_ratio
            })
        
        if cash_ratio > quick_ratio * (1 + self.tolerance):
            discrepancies.append({
                'metric': 'Cash Ratio',
                'issue': 'Cash ratio cannot exceed quick ratio',
                'cash_ratio': cash_ratio,
                'quick_ratio': quick_ratio
            })
        
        # Recalculate from raw data if available
        current_assets = financial_data.get('current_assets', 0)
        current_liabilities = financial_data.get('current_liabilities', 0)
        inventory = financial_data.get('inventory', 0)
        cash = financial_data.get('cash', 0)
        
        if current_liabilities > 0:
            calc_current = current_assets / current_liabilities
            calc_quick = (current_assets - inventory) / current_liabilities
            calc_cash = cash / current_liabilities
            
            if current_ratio > 0 and abs(calc_current - current_ratio) / current_ratio > self.tolerance:
                discrepancies.append({
                    'metric': 'Current Ratio',
                    'reported_value': current_ratio,
                    'calculated_value': calc_current,
                    'method': 'Direct Calculation'
                })
        
        confidence = max(0.5, 1.0 - len(discrepancies) * 0.15)
        status = ValidationStatus.VERIFIED if not discrepancies else (
            ValidationStatus.CONFLICT if len(discrepancies) > 2 else ValidationStatus.PARTIAL
        )
        
        return ValidationResult(
            status=status,
            confidence=confidence,
            sources_checked=2,
            discrepancies=discrepancies,
            verified_values={
                'current_ratio': current_ratio,
                'quick_ratio': quick_ratio,
                'cash_ratio': cash_ratio
            },
            warnings=warnings
        )
    
    def verify_profitability_consistency(self, ratios: Dict[str, float]) -> ValidationResult:
        """
        Verify profitability ratios are logically consistent.
        Gross Margin >= Operating Margin >= Net Margin (typically)
        """
        discrepancies = []
        warnings = []
        
        gross_margin = ratios.get('gross_profit_margin', 0)
        operating_margin = ratios.get('operating_margin', 0)
        net_margin = ratios.get('net_profit_margin', 0)
        
        # Verify margin hierarchy (with tolerance for special cases)
        if operating_margin > gross_margin * (1 + self.tolerance) and gross_margin > 0:
            discrepancies.append({
                'metric': 'Operating Margin',
                'issue': 'Operating margin exceeds gross margin',
                'operating_margin': operating_margin,
                'gross_margin': gross_margin
            })
            warnings.append("Operating margin > Gross margin indicates potential data issue")
        
        if net_margin > operating_margin * (1 + self.tolerance) and operating_margin > 0:
            # This can happen with non-operating income
            warnings.append("Net margin exceeds operating margin - check for non-operating income")
        
        confidence = max(0.6, 1.0 - len(discrepancies) * 0.2)
        status = ValidationStatus.VERIFIED if not discrepancies else ValidationStatus.PARTIAL
        
        return ValidationResult(
            status=status,
            confidence=confidence,
            sources_checked=1,
            discrepancies=discrepancies,
            verified_values={
                'gross_margin': gross_margin,
                'operating_margin': operating_margin,
                'net_margin': net_margin
            },
            warnings=warnings
        )
    
    def verify_all(self, financial_data: Dict[str, Any], ratios: Dict[str, float]) -> Dict[str, ValidationResult]:
        """Run all verification checks and return consolidated results."""
        return {
            'dupont_identity': self.verify_dupont_identity(ratios),
            'liquidity_ratios': self.verify_liquidity_ratios(financial_data, ratios),
            'profitability_consistency': self.verify_profitability_consistency(ratios)
        }


class MultiSourceValidator:
    """
    Validates financial data by comparing across multiple sources.
    Supports yfinance, Alpha Vantage, and computed calculations.
    """
    
    def __init__(self, sources: Optional[List[str]] = None):
        self.logger = get_logger()
        self.sources = sources or ['yfinance', 'computed']
        self.discrepancy_threshold = 0.10  # 10% threshold for flagging
        self.source_weights = {
            'yfinance': 0.4,
            'alpha_vantage': 0.35,
            'computed': 0.25
        }
    
    def compare_metric(
        self,
        metric_name: str,
        values_by_source: Dict[str, float]
    ) -> Tuple[float, float, List[Dict[str, Any]]]:
        """
        Compare a single metric across multiple sources.
        
        Returns:
            Tuple of (weighted_average, confidence, discrepancies)
        """
        discrepancies = []
        
        # Filter out None and zero values
        valid_values = {k: v for k, v in values_by_source.items() if v is not None and v != 0}
        
        if not valid_values:
            return 0.0, 0.0, []
        
        if len(valid_values) == 1:
            source, value = next(iter(valid_values.items()))
            return value, 0.7, []  # Single source = 70% confidence
        
        # Calculate weighted average
        total_weight = 0
        weighted_sum = 0
        for source, value in valid_values.items():
            weight = self.source_weights.get(source, 0.25)
            weighted_sum += value * weight
            total_weight += weight
        
        weighted_avg = weighted_sum / total_weight if total_weight > 0 else 0
        
        # Check for discrepancies
        for source, value in valid_values.items():
            if weighted_avg != 0:
                deviation = abs(value - weighted_avg) / abs(weighted_avg)
                if deviation > self.discrepancy_threshold:
                    discrepancies.append({
                        'metric': metric_name,
                        'source': source,
                        'value': value,
                        'weighted_avg': weighted_avg,
                        'deviation_pct': deviation * 100
                    })
        
        # Calculate confidence based on agreement
        if not discrepancies:
            confidence = min(0.95, 0.7 + 0.1 * len(valid_values))
        else:
            confidence = max(0.5, 0.8 - 0.1 * len(discrepancies))
        
        return weighted_avg, confidence, discrepancies
    
    def validate_financial_data(
        self,
        primary_data: Dict[str, Any],
        secondary_data: Optional[Dict[str, Any]] = None,
        computed_data: Optional[Dict[str, Any]] = None
    ) -> ValidationResult:
        """
        Validate financial data across multiple sources.
        
        Args:
            primary_data: Primary source data (e.g., yfinance)
            secondary_data: Secondary source data (e.g., Alpha Vantage)
            computed_data: Computed/derived values
        
        Returns:
            ValidationResult with cross-validated data
        """
        all_discrepancies = []
        verified_values = {}
        warnings = []
        sources_checked = sum(1 for d in [primary_data, secondary_data, computed_data] if d)
        
        # Key metrics to validate
        key_metrics = [
            'revenue', 'net_income', 'total_assets', 'total_equity',
            'current_assets', 'current_liabilities', 'total_debt'
        ]
        
        total_confidence = 0
        metrics_validated = 0
        
        for metric in key_metrics:
            values_by_source = {}
            
            if primary_data and metric in primary_data:
                values_by_source['yfinance'] = primary_data[metric]
            if secondary_data and metric in secondary_data:
                values_by_source['alpha_vantage'] = secondary_data[metric]
            if computed_data and metric in computed_data:
                values_by_source['computed'] = computed_data[metric]
            
            if values_by_source:
                weighted_avg, confidence, discrepancies = self.compare_metric(metric, values_by_source)
                verified_values[metric] = weighted_avg
                total_confidence += confidence
                metrics_validated += 1
                all_discrepancies.extend(discrepancies)
        
        # Calculate overall confidence
        avg_confidence = total_confidence / metrics_validated if metrics_validated > 0 else 0.5
        
        # Determine status
        if not all_discrepancies:
            status = ValidationStatus.VERIFIED
        elif len(all_discrepancies) <= 2:
            status = ValidationStatus.PARTIAL
        else:
            status = ValidationStatus.CONFLICT
            warnings.append(f"Multiple discrepancies detected: {len(all_discrepancies)} metrics differ significantly")
        
        return ValidationResult(
            status=status,
            confidence=avg_confidence,
            sources_checked=sources_checked,
            discrepancies=all_discrepancies,
            verified_values=verified_values,
            warnings=warnings
        )
    
    def get_best_value(
        self,
        metric_name: str,
        values_by_source: Dict[str, float]
    ) -> Tuple[float, str]:
        """
        Get the best value for a metric based on source reliability.
        
        Returns:
            Tuple of (best_value, source_name)
        """
        valid_values = {k: v for k, v in values_by_source.items() if v is not None}
        
        if not valid_values:
            return 0.0, 'none'
        
        # Priority order: yfinance > alpha_vantage > computed
        for source in ['yfinance', 'alpha_vantage', 'computed']:
            if source in valid_values:
                return valid_values[source], source
        
        # Fallback to first available
        source, value = next(iter(valid_values.items()))
        return value, source


class FinancialAnalysisEngine:
    """Main financial analysis engine coordinating all analyzers with cross-verification"""
    
    def __init__(self, enable_verification: bool = True):
        self.calculator = FinancialCalculator()
        self.sector_analyzer = SectorAnalyzer()
        self.comparative_analyzer = ComparativeAnalyzer()
        self.trend_analyzer = TrendAnalyzer()
        self.calculation_verifier = CalculationVerifier()
        self.multi_source_validator = MultiSourceValidator()
        self.enable_verification = enable_verification
        self.logger = get_logger()
    
    def analyze_company(
        self,
        financial_data: Dict[str, Any],
        market_data: Optional[Dict[str, Any]] = None,
        sector: Optional[str] = None,
        secondary_data: Optional[Dict[str, Any]] = None,
        verify: bool = True
    ) -> Dict[str, Any]:
        """
        Comprehensive company analysis with cross-verification.
        
        Args:
            financial_data: Company financial data (primary source)
            market_data: Market data (price, market cap, etc.)
            sector: Company sector for sector-specific analysis
            secondary_data: Optional secondary source for cross-validation
            verify: Whether to run verification checks
        
        Returns:
            Complete analysis results with verification status
        """
        analysis = {
            'timestamp': datetime.now().isoformat(),
            'company': financial_data.get('symbol', 'Unknown'),
            'verification_enabled': verify and self.enable_verification
        }
        
        # Calculate all ratios
        analysis['ratios'] = self.calculator.calculate_all_ratios(financial_data, market_data)
        
        # Sector-specific KPIs
        if sector == 'IT':
            analysis['sector_kpis'] = self.sector_analyzer.calculate_it_sector_kpis(financial_data)
        elif sector == 'Pharma':
            analysis['sector_kpis'] = self.sector_analyzer.calculate_pharma_sector_kpis(financial_data)
        
        # Cross-verification layer
        if verify and self.enable_verification:
            analysis['verification'] = self._run_verification(
                financial_data, 
                analysis['ratios'],
                secondary_data
            )
            
            # Add overall confidence score
            analysis['confidence_score'] = self._calculate_overall_confidence(analysis['verification'])
            analysis['data_quality'] = self._assess_data_quality(analysis['verification'])
        
        self.logger.info(f"Completed analysis for {analysis['company']} (verification: {analysis.get('verification_enabled', False)})")
        return analysis
    
    def _run_verification(
        self,
        financial_data: Dict[str, Any],
        ratios: Dict[str, float],
        secondary_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Run all verification checks on the calculated data.
        
        Returns:
            Dict containing all verification results
        """
        verification_results = {}
        
        # 1. Calculation verification (DuPont identity, ratio consistency)
        calc_verifications = self.calculation_verifier.verify_all(financial_data, ratios)
        verification_results['calculation_checks'] = {
            name: {
                'status': result.status.value,
                'confidence': result.confidence,
                'discrepancies': result.discrepancies,
                'warnings': result.warnings
            }
            for name, result in calc_verifications.items()
        }
        
        # 2. Multi-source validation (if secondary data available)
        if secondary_data:
            source_validation = self.multi_source_validator.validate_financial_data(
                primary_data=financial_data,
                secondary_data=secondary_data
            )
            verification_results['multi_source_validation'] = {
                'status': source_validation.status.value,
                'confidence': source_validation.confidence,
                'sources_checked': source_validation.sources_checked,
                'discrepancies': source_validation.discrepancies,
                'verified_values': source_validation.verified_values,
                'warnings': source_validation.warnings
            }
        else:
            verification_results['multi_source_validation'] = {
                'status': 'skipped',
                'reason': 'No secondary data source provided'
            }
        
        # 3. Aggregate all warnings and discrepancies
        all_warnings = []
        all_discrepancies = []
        
        for check_name, check_result in calc_verifications.items():
            all_warnings.extend(check_result.warnings)
            all_discrepancies.extend(check_result.discrepancies)
        
        verification_results['summary'] = {
            'total_checks': len(calc_verifications),
            'total_discrepancies': len(all_discrepancies),
            'total_warnings': len(all_warnings),
            'all_warnings': all_warnings,
            'all_discrepancies': all_discrepancies
        }
        
        return verification_results
    
    def _calculate_overall_confidence(self, verification: Dict[str, Any]) -> float:
        """Calculate overall confidence score from verification results."""
        confidences = []
        
        # From calculation checks
        for check_name, check_result in verification.get('calculation_checks', {}).items():
            if isinstance(check_result, dict) and 'confidence' in check_result:
                confidences.append(check_result['confidence'])
        
        # From multi-source validation
        multi_source = verification.get('multi_source_validation', {})
        if multi_source.get('status') != 'skipped' and 'confidence' in multi_source:
            confidences.append(multi_source['confidence'])
        
        if not confidences:
            return 0.7  # Default confidence
        
        # Weighted average (penalize low confidence more)
        return sum(c ** 2 for c in confidences) / sum(confidences)
    
    def _assess_data_quality(self, verification: Dict[str, Any]) -> str:
        """Assess overall data quality based on verification results."""
        summary = verification.get('summary', {})
        total_discrepancies = summary.get('total_discrepancies', 0)
        total_warnings = summary.get('total_warnings', 0)
        
        if total_discrepancies == 0 and total_warnings == 0:
            return 'HIGH'
        elif total_discrepancies <= 1 and total_warnings <= 2:
            return 'MEDIUM'
        elif total_discrepancies <= 3:
            return 'LOW'
        else:
            return 'UNRELIABLE'
    
    def analyze_with_full_verification(
        self,
        financial_data: Dict[str, Any],
        market_data: Optional[Dict[str, Any]] = None,
        sector: Optional[str] = None,
        secondary_sources: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Full analysis with comprehensive multi-source verification.
        
        This method is designed for production use where data accuracy is critical.
        It validates against multiple sources and provides detailed confidence metrics.
        """
        # Run primary analysis
        analysis = self.analyze_company(
            financial_data=financial_data,
            market_data=market_data,
            sector=sector,
            secondary_data=secondary_sources[0] if secondary_sources else None,
            verify=True
        )
        
        # Additional cross-source checks if multiple secondary sources
        if secondary_sources and len(secondary_sources) > 1:
            cross_source_results = []
            for i, source_data in enumerate(secondary_sources[1:], 2):
                validation = self.multi_source_validator.validate_financial_data(
                    primary_data=financial_data,
                    secondary_data=source_data
                )
                cross_source_results.append({
                    f'source_{i}': {
                        'status': validation.status.value,
                        'confidence': validation.confidence,
                        'discrepancies': len(validation.discrepancies)
                    }
                })
            analysis['additional_source_validations'] = cross_source_results
        
        return analysis


# Singleton instance
_analysis_engine: Optional[FinancialAnalysisEngine] = None


def get_analysis_engine() -> FinancialAnalysisEngine:
    """Get or create global analysis engine instance"""
    global _analysis_engine
    if _analysis_engine is None:
        _analysis_engine = FinancialAnalysisEngine()
    return _analysis_engine

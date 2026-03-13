"""
Test suite for cross-verification and multi-source validation.
Tests the CalculationVerifier and MultiSourceValidator classes.
"""

import pytest
from src.services.analysis_engine import (
    CalculationVerifier,
    MultiSourceValidator,
    FinancialAnalysisEngine,
    ValidationStatus,
    ValidationResult,
    get_analysis_engine
)


class TestCalculationVerifier:
    """Tests for CalculationVerifier class"""
    
    def setup_method(self):
        self.verifier = CalculationVerifier()
    
    def test_verify_dupont_identity_correct(self):
        """Test DuPont identity with consistent data"""
        # ROE = Net Margin × Asset Turnover × Equity Multiplier
        # 0.15 = 0.10 × 1.0 × 1.5
        ratios = {
            'return_on_equity': 0.15,
            'net_profit_margin': 0.10,
            'asset_turnover': 1.0,
            'debt_to_equity': 0.5  # Equity multiplier = 1.5
        }
        
        result = self.verifier.verify_dupont_identity(ratios)
        assert result.status == ValidationStatus.VERIFIED
        assert result.confidence >= 0.8
        assert len(result.discrepancies) == 0
    
    def test_verify_dupont_identity_discrepancy(self):
        """Test DuPont identity with inconsistent data"""
        # Inconsistent: 0.20 != 0.10 × 1.0 × 1.5 = 0.15
        ratios = {
            'return_on_equity': 0.20,  # Should be 0.15
            'net_profit_margin': 0.10,
            'asset_turnover': 1.0,
            'debt_to_equity': 0.5
        }
        
        result = self.verifier.verify_dupont_identity(ratios)
        assert result.status == ValidationStatus.PARTIAL
        assert len(result.discrepancies) > 0
    
    def test_verify_liquidity_ratios_correct_hierarchy(self):
        """Test liquidity ratio hierarchy (Current >= Quick >= Cash)"""
        financial_data = {
            'current_assets': 100000,
            'current_liabilities': 50000,
            'inventory': 20000,
            'cash': 15000
        }
        ratios = {
            'current_ratio': 2.0,   # 100000/50000
            'quick_ratio': 1.6,     # (100000-20000)/50000
            'cash_ratio': 0.3       # 15000/50000
        }
        
        result = self.verifier.verify_liquidity_ratios(financial_data, ratios)
        assert result.status == ValidationStatus.VERIFIED
        assert result.confidence >= 0.8
    
    def test_verify_liquidity_ratios_invalid_hierarchy(self):
        """Test detection of invalid liquidity ratio hierarchy"""
        financial_data = {}
        ratios = {
            'current_ratio': 1.5,
            'quick_ratio': 2.0,  # Invalid: Quick > Current
            'cash_ratio': 0.5
        }
        
        result = self.verifier.verify_liquidity_ratios(financial_data, ratios)
        assert result.status in [ValidationStatus.PARTIAL, ValidationStatus.CONFLICT]
        assert len(result.discrepancies) > 0
    
    def test_verify_profitability_consistency(self):
        """Test profitability margin hierarchy"""
        ratios = {
            'gross_profit_margin': 0.40,
            'operating_margin': 0.20,
            'net_profit_margin': 0.10
        }
        
        result = self.verifier.verify_profitability_consistency(ratios)
        assert result.status == ValidationStatus.VERIFIED
        assert result.confidence >= 0.8


class TestMultiSourceValidator:
    """Tests for MultiSourceValidator class"""
    
    def setup_method(self):
        self.validator = MultiSourceValidator()
    
    def test_compare_metric_single_source(self):
        """Test metric comparison with single source"""
        values = {'yfinance': 1000000}
        
        weighted_avg, confidence, discrepancies = self.validator.compare_metric('revenue', values)
        
        assert weighted_avg == 1000000
        assert confidence == 0.7  # Single source = 70%
        assert len(discrepancies) == 0
    
    def test_compare_metric_multiple_sources_agreement(self):
        """Test metric comparison with agreeing sources"""
        values = {
            'yfinance': 1000000,
            'alpha_vantage': 1005000,  # Within 10% tolerance
            'computed': 998000
        }
        
        weighted_avg, confidence, discrepancies = self.validator.compare_metric('revenue', values)
        
        assert weighted_avg > 0
        assert confidence >= 0.8
        assert len(discrepancies) == 0
    
    def test_compare_metric_multiple_sources_disagreement(self):
        """Test metric comparison with disagreeing sources"""
        values = {
            'yfinance': 1000000,
            'alpha_vantage': 1500000,  # 50% difference - significant discrepancy
            'computed': 1000000
        }
        
        weighted_avg, confidence, discrepancies = self.validator.compare_metric('revenue', values)
        
        assert len(discrepancies) > 0
        assert confidence < 0.8  # Lower confidence due to discrepancy
    
    def test_validate_financial_data_verified(self):
        """Test full financial data validation with matching sources"""
        primary = {
            'revenue': 1000000,
            'net_income': 100000,
            'total_assets': 500000
        }
        secondary = {
            'revenue': 1010000,  # Close match
            'net_income': 102000,
            'total_assets': 505000
        }
        
        result = self.validator.validate_financial_data(primary, secondary)
        
        assert result.status == ValidationStatus.VERIFIED
        assert result.confidence >= 0.7
        assert result.sources_checked == 2
    
    def test_validate_financial_data_conflict(self):
        """Test validation with conflicting sources"""
        primary = {
            'revenue': 1000000,
            'net_income': 100000,
            'total_assets': 500000
        }
        secondary = {
            'revenue': 2000000,  # 100% difference
            'net_income': 200000,
            'total_assets': 1000000
        }
        
        result = self.validator.validate_financial_data(primary, secondary)
        
        assert result.status == ValidationStatus.CONFLICT
        assert len(result.discrepancies) > 0
        assert len(result.warnings) > 0
    
    def test_get_best_value_priority_order(self):
        """Test best value selection respects source priority"""
        values = {
            'yfinance': 100,
            'alpha_vantage': 110,
            'computed': 105
        }
        
        best_value, source = self.validator.get_best_value('test_metric', values)
        
        assert best_value == 100
        assert source == 'yfinance'


class TestFinancialAnalysisEngine:
    """Tests for FinancialAnalysisEngine with verification"""
    
    def setup_method(self):
        self.engine = FinancialAnalysisEngine(enable_verification=True)
    
    def test_analyze_company_with_verification(self):
        """Test company analysis includes verification results"""
        financial_data = {
            'symbol': 'TEST',
            'revenue': 1000000,
            'net_income': 100000,
            'total_assets': 500000,
            'total_equity': 250000,
            'current_assets': 200000,
            'current_liabilities': 100000,
            'total_debt': 150000
        }
        
        result = self.engine.analyze_company(financial_data, verify=True)
        
        assert 'verification' in result
        assert 'confidence_score' in result
        assert 'data_quality' in result
        assert result['verification_enabled'] == True
    
    def test_analyze_company_without_verification(self):
        """Test company analysis without verification"""
        engine = FinancialAnalysisEngine(enable_verification=False)
        financial_data = {'symbol': 'TEST', 'revenue': 1000000}
        
        result = engine.analyze_company(financial_data, verify=True)
        
        assert 'verification' not in result
        assert result['verification_enabled'] == False
    
    def test_data_quality_assessment(self):
        """Test data quality grades"""
        verification_high = {
            'summary': {'total_discrepancies': 0, 'total_warnings': 0}
        }
        verification_low = {
            'summary': {'total_discrepancies': 3, 'total_warnings': 2}
        }
        
        assert self.engine._assess_data_quality(verification_high) == 'HIGH'
        assert self.engine._assess_data_quality(verification_low) == 'LOW'
    
    def test_overall_confidence_calculation(self):
        """Test confidence score calculation"""
        verification = {
            'calculation_checks': {
                'dupont_identity': {'confidence': 0.9},
                'liquidity_ratios': {'confidence': 0.85}
            },
            'multi_source_validation': {'status': 'skipped'}
        }
        
        confidence = self.engine._calculate_overall_confidence(verification)
        
        assert 0.0 <= confidence <= 1.0
        assert confidence > 0.8  # High confidence based on inputs


class TestIntegration:
    """Integration tests for the full verification pipeline"""
    
    def test_full_verification_pipeline(self):
        """Test complete verification pipeline"""
        engine = get_analysis_engine()
        
        financial_data = {
            'symbol': 'INFY',
            'revenue': 14000000000,
            'net_income': 2100000000,
            'gross_profit': 5600000000,
            'operating_income': 2800000000,
            'total_assets': 12000000000,
            'total_equity': 8000000000,
            'current_assets': 6000000000,
            'current_liabilities': 3000000000,
            'inventory': 0,
            'cash': 2000000000,
            'total_debt': 1000000000
        }
        
        market_data = {
            'market_cap': 75000000000,
            'price': 18.50,
            'eps': 0.52
        }
        
        result = engine.analyze_company(
            financial_data=financial_data,
            market_data=market_data,
            sector='IT',
            verify=True
        )
        
        # Verify structure
        assert 'ratios' in result
        assert 'sector_kpis' in result
        assert 'verification' in result
        assert 'confidence_score' in result
        assert 'data_quality' in result
        
        # Verify verification details
        verification = result['verification']
        assert 'calculation_checks' in verification
        assert 'multi_source_validation' in verification
        assert 'summary' in verification
        
        print(f"\n✅ Analysis complete for {result['company']}")
        print(f"   Confidence Score: {result['confidence_score']:.2f}")
        print(f"   Data Quality: {result['data_quality']}")
        print(f"   Discrepancies: {verification['summary']['total_discrepancies']}")
        print(f"   Warnings: {verification['summary']['total_warnings']}")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])

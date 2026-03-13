"""
Database service for storing structured financial data.
Uses SQLAlchemy for database abstraction.
"""

from typing import Dict, Any, List, Optional, Generator
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from contextlib import contextmanager

from src.config.settings import get_settings
from src.utils.logger import get_logger

Base = declarative_base()


class Company(Base):
    """Company master data"""
    __tablename__ = 'companies'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    sector = Column(String(100), index=True)
    industry = Column(String(100))
    exchange = Column(String(50))
    country = Column(String(50))
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class FinancialMetrics(Base):
    """Financial metrics snapshot"""
    __tablename__ = 'financial_metrics'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    period_end_date = Column(DateTime, nullable=False, index=True)
    
    # Profitability
    revenue = Column(Float)
    gross_profit = Column(Float)
    operating_income = Column(Float)
    net_income = Column(Float)
    ebitda = Column(Float)
    
    gross_margin = Column(Float)
    operating_margin = Column(Float)
    net_margin = Column(Float)
    roe = Column(Float)
    roa = Column(Float)
    roic = Column(Float)
    
    # Liquidity
    current_ratio = Column(Float)
    quick_ratio = Column(Float)
    cash_ratio = Column(Float)
    working_capital = Column(Float)
    
    # Leverage
    total_debt = Column(Float)
    total_equity = Column(Float)
    debt_to_equity = Column(Float)
    debt_to_assets = Column(Float)
    interest_coverage = Column(Float)
    
    # Efficiency
    asset_turnover = Column(Float)
    inventory_turnover = Column(Float)
    receivables_turnover = Column(Float)
    
    # Valuation
    market_cap = Column(Float)
    enterprise_value = Column(Float)
    pe_ratio = Column(Float)
    pb_ratio = Column(Float)
    ps_ratio = Column(Float)
    ev_to_ebitda = Column(Float)
    peg_ratio = Column(Float)
    
    # Growth rates (YoY %)
    revenue_growth = Column(Float)
    earnings_growth = Column(Float)
    
    # Additional data (JSON for flexibility)
    additional_metrics = Column(JSON)
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SectorKPI(Base):
    """Sector-specific KPIs"""
    __tablename__ = 'sector_kpis'
    
    id = Column(Integer, primary_key=True)
    symbol = Column(String(20), nullable=False, index=True)
    sector = Column(String(100), nullable=False, index=True)
    period_end_date = Column(DateTime, nullable=False)
    
    kpi_name = Column(String(100), nullable=False)
    kpi_value = Column(Float)
    kpi_unit = Column(String(50))
    
    created_at = Column(DateTime, default=datetime.now)


class ResearchHistory(Base):
    """Research query history and results"""
    __tablename__ = 'research_history'
    
    id = Column(Integer, primary_key=True)
    query = Column(Text, nullable=False)
    sector = Column(String(100))
    query_type = Column(String(50))
    
    research_steps = Column(JSON)  # Store research step details
    findings = Column(JSON)  # Store key findings
    report_path = Column(String(500))
    
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)
    duration_seconds = Column(Float)
    
    created_at = Column(DateTime, default=datetime.now)


class DatabaseService:
    """Database service for structured financial data"""
    
    def __init__(self):
        self.settings = get_settings()
        self.config = self.settings.database
        self.logger = get_logger()
        
        # Create engine
        if self.config.type == "sqlite":
            from pathlib import Path
            db_path = Path(self.config.sqlite_path)
            db_path.parent.mkdir(parents=True, exist_ok=True)
            connection_string = f"sqlite:///{self.config.sqlite_path}"
        else:
            # PostgreSQL
            connection_string = (
                f"postgresql://{self.config.postgres_user}:{self.config.postgres_password}"
                f"@{self.config.postgres_host}:{self.config.postgres_port}/{self.config.postgres_db}"
            )
        
        self.engine = create_engine(connection_string, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # Create tables
        Base.metadata.create_all(self.engine)
        
        self.logger.success(f"Database initialized: {self.config.type}")
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """Get database session with context manager"""
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            self.logger.error(f"Database error: {str(e)}")
            raise
        finally:
            session.close()
    
    def upsert_company(self, company_data: Dict[str, Any]) -> bool:
        """Insert or update company data"""
        try:
            with self.get_session() as session:
                company = session.query(Company).filter_by(
                    symbol=company_data['symbol']
                ).first()
                
                if company:
                    # Update existing
                    for key, value in company_data.items():
                        setattr(company, key, value)
                    company.updated_at = datetime.now()
                else:
                    # Insert new
                    company = Company(**company_data)
                    session.add(company)
                
                session.commit()
                self.logger.debug(f"Upserted company: {company_data['symbol']}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error upserting company: {str(e)}")
            return False
    
    def upsert_financial_metrics(
        self,
        symbol: str,
        period_end_date: datetime,
        metrics: Dict[str, Any]
    ) -> bool:
        """Insert or update financial metrics"""
        try:
            with self.get_session() as session:
                existing = session.query(FinancialMetrics).filter_by(
                    symbol=symbol,
                    period_end_date=period_end_date
                ).first()
                
                if existing:
                    # Update existing
                    for key, value in metrics.items():
                        if hasattr(existing, key):
                            setattr(existing, key, value)
                    existing.updated_at = datetime.now()
                else:
                    # Insert new
                    new_metrics = FinancialMetrics(
                        symbol=symbol,
                        period_end_date=period_end_date,
                        **metrics
                    )
                    session.add(new_metrics)
                
                session.commit()
                self.logger.debug(f"Upserted metrics for {symbol} at {period_end_date}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error upserting metrics: {str(e)}")
            return False
    
    def add_sector_kpi(
        self,
        symbol: str,
        sector: str,
        period_end_date: datetime,
        kpi_name: str,
        kpi_value: float,
        kpi_unit: str = ""
    ) -> bool:
        """Add sector-specific KPI"""
        try:
            with self.get_session() as session:
                kpi = SectorKPI(
                    symbol=symbol,
                    sector=sector,
                    period_end_date=period_end_date,
                    kpi_name=kpi_name,
                    kpi_value=kpi_value,
                    kpi_unit=kpi_unit
                )
                session.add(kpi)
                session.commit()
                return True
                
        except Exception as e:
            self.logger.error(f"Error adding sector KPI: {str(e)}")
            return False
    
    def get_company(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get company data"""
        try:
            with self.get_session() as session:
                company = session.query(Company).filter_by(symbol=symbol).first()
                if company:
                    return {
                        'symbol': company.symbol,
                        'name': company.name,
                        'sector': company.sector,
                        'industry': company.industry,
                        'exchange': company.exchange,
                        'country': company.country
                    }
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting company: {str(e)}")
            return None
    
    def get_latest_metrics(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get latest financial metrics for a company"""
        try:
            with self.get_session() as session:
                metrics = session.query(FinancialMetrics).filter_by(
                    symbol=symbol
                ).order_by(FinancialMetrics.period_end_date.desc()).first()
                
                if metrics:
                    return {col.name: getattr(metrics, col.name) 
                            for col in metrics.__table__.columns}
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting metrics: {str(e)}")
            return None
    
    def get_companies_by_sector(self, sector: str) -> List[Dict[str, Any]]:
        """Get all companies in a sector"""
        try:
            with self.get_session() as session:
                companies = session.query(Company).filter_by(sector=sector).all()
                return [{
                    'symbol': c.symbol,
                    'name': c.name,
                    'industry': c.industry
                } for c in companies]
                
        except Exception as e:
            self.logger.error(f"Error getting companies by sector: {str(e)}")
            return []
    
    def save_research_history(
        self,
        query: str,
        sector: str,
        query_type: str,
        research_steps: List[Dict],
        findings: Dict,
        report_path: str,
        started_at: datetime,
        completed_at: datetime
    ) -> bool:
        """Save research history"""
        try:
            with self.get_session() as session:
                duration = (completed_at - started_at).total_seconds()
                
                history = ResearchHistory(
                    query=query,
                    sector=sector,
                    query_type=query_type,
                    research_steps=research_steps,
                    findings=findings,
                    report_path=report_path,
                    started_at=started_at,
                    completed_at=completed_at,
                    duration_seconds=duration
                )
                session.add(history)
                session.commit()
                self.logger.info(f"Saved research history for query: {query[:50]}...")
                return True
                
        except Exception as e:
            self.logger.error(f"Error saving research history: {str(e)}")
            return False


# Singleton instance
_db_service: Optional[DatabaseService] = None


def get_db_service() -> DatabaseService:
    """Get or create global database service instance"""
    global _db_service
    if _db_service is None:
        _db_service = DatabaseService()
    return _db_service

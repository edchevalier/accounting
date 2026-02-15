"""Analytics service - Business intelligence and statistics."""
from collections import defaultdict
from datetime import date as Date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple

from src.domain.repositories import TransactionRepository
from src.domain.transaction import TransactionType


class AnalyticsService:
    """Service for analytics and statistics."""
    
    def __init__(self, repository: TransactionRepository):
        self.repository = repository
    
    def get_balance_summary(self, start_date: Optional[Date] = None, end_date: Optional[Date] = None) -> Dict:
        """Get balance summary for period."""
        transactions = self.repository.find_all(start_date=start_date, end_date=end_date)
        
        total_income = Decimal("0")
        total_expenses = Decimal("0")
        
        for txn in transactions:
            if txn.transaction_type == TransactionType.CREDIT:
                total_income += txn.amount
            else:
                total_expenses += txn.amount
        
        return {
            "total_income": float(total_income),
            "total_expenses": float(total_expenses),
            "net_balance": float(total_income - total_expenses),
            "transaction_count": len(transactions)
        }
    
    def get_expenses_by_category(self, start_date: Optional[Date] = None, end_date: Optional[Date] = None) -> List[Dict]:
        """Get expenses grouped by category."""
        transactions = self.repository.find_all(start_date=start_date, end_date=end_date)
        
        expenses_by_category = defaultdict(Decimal)
        
        for txn in transactions:
            if txn.transaction_type == TransactionType.DEBIT:
                expenses_by_category[txn.category] += txn.amount
        
        # Sort by amount descending
        sorted_expenses = sorted(
            expenses_by_category.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {"category": cat, "amount": float(amount)}
            for cat, amount in sorted_expenses
        ]
    
    def get_monthly_trends(self) -> List[Dict]:
        """Get monthly income/expense trends."""
        transactions = self.repository.find_all()
        
        monthly_data = defaultdict(lambda: {"income": Decimal("0"), "expenses": Decimal("0")})
        
        for txn in transactions:
            if not txn.date:
                continue
            
            month_key = txn.date.strftime("%Y-%m")
            
            if txn.transaction_type == TransactionType.CREDIT:
                monthly_data[month_key]["income"] += txn.amount
            else:
                monthly_data[month_key]["expenses"] += txn.amount
        
        # Sort by month
        sorted_months = sorted(monthly_data.items())
        
        return [
            {
                "month": month,
                "income": float(data["income"]),
                "expenses": float(data["expenses"]),
                "net": float(data["income"] - data["expenses"])
            }
            for month, data in sorted_months
        ]
    
    def get_top_merchants(self, limit: int = 10, start_date: Optional[Date] = None, end_date: Optional[Date] = None) -> List[Dict]:
        """Get top merchants by transaction amount."""
        transactions = self.repository.find_all(start_date=start_date, end_date=end_date)
        
        merchant_totals = defaultdict(Decimal)
        
        for txn in transactions:
            if txn.transaction_type == TransactionType.DEBIT:
                merchant = txn.simplified_label or txn.label
                merchant_totals[merchant] += txn.amount
        
        # Sort by amount descending
        sorted_merchants = sorted(
            merchant_totals.items(),
            key=lambda x: x[1],
            reverse=True
        )[:limit]
        
        return [
            {"merchant": merchant, "total": float(amount)}
            for merchant, amount in sorted_merchants
        ]

"""Strategy 패턴: 품목별 대여 기간 및 연체료 계산 규칙."""
from abc import ABC, abstractmethod

class RentalPolicy(ABC):
    @abstractmethod
    def get_loan_days(self) -> int: pass
    @abstractmethod
    def calculate_late_fee(self, overdue_days: int) -> int: pass

class StandardPolicy(RentalPolicy):
    def get_loan_days(self) -> int: return 3
    def calculate_late_fee(self, overdue_days: int) -> int: return overdue_days * 500

class ElectronicsPolicy(RentalPolicy):
    def get_loan_days(self) -> int: return 1
    def calculate_late_fee(self, overdue_days: int) -> int: return overdue_days * 2000

class BookPolicy(RentalPolicy):
    """[작은 기능 변경(Change)] 도서 품목 규칙 추가 (7일, 300원/일)."""
    def get_loan_days(self) -> int: return 7
    def calculate_late_fee(self, overdue_days: int) -> int: return overdue_days * 300

def get_base_policies() -> dict[str, RentalPolicy]:
    return {"standard": StandardPolicy(), "electronics": ElectronicsPolicy()}

def get_extended_policies() -> dict[str, RentalPolicy]:
    policies = get_base_policies()
    policies["book"] = BookPolicy()
    return policies

"""핵심 비즈니스 로직(Service): 검증, 재고 갱신, 전략 위임."""
from datetime import date, timedelta
from after.policies import RentalPolicy
from after.repository import JsonRentalRepository

class RentalService:
    def __init__(self, repository: JsonRentalRepository, policies: dict[str, RentalPolicy]):
        self.repository, self.policies = repository, policies
    def _get_policy(self, category: str) -> RentalPolicy:
        if category not in self.policies:
            raise ValueError(f"지원하지 않는 품목 분류입니다: {category}")
        return self.policies[category]
    def rent_item(self, user_name: str, item_id: str, rent_date_str: str) -> dict:
        if not user_name.strip(): raise ValueError("사용자 이름을 입력해야 합니다.")
        rent_date = date.fromisoformat(rent_date_str)
        inventory, rentals = self.repository.load_inventory(), self.repository.load_rentals()
        if item_id not in inventory: raise KeyError(f"존재하지 않는 품목입니다: {item_id}")
        item = inventory[item_id]
        if item["stock"] <= 0: raise ValueError(f"재고가 부족합니다: {item['name']}")
        policy = self._get_policy(item["category"])
        due_date = rent_date + timedelta(days=policy.get_loan_days())
        item["stock"] -= 1
        record = {
            "rental_id": f"R{len(rentals) + 1:03d}", "user_name": user_name.strip(),
            "item_id": item_id, "category": item["category"], "rent_date": rent_date.isoformat(),
            "due_date": due_date.isoformat(), "returned": False, "return_date": None,
            "overdue_days": 0, "late_fee": 0,
        }
        rentals.append(record)
        self.repository.save_inventory(inventory); self.repository.save_rentals(rentals)
        return record
    def return_item(self, rental_id: str, return_date_str: str) -> dict:
        return_date = date.fromisoformat(return_date_str)
        inventory, rentals = self.repository.load_inventory(), self.repository.load_rentals()
        target = next((r for r in rentals if r["rental_id"] == rental_id), None)
        if target is None: raise KeyError(f"대여 이력을 찾을 수 없습니다: {rental_id}")
        if target["returned"]: raise ValueError(f"이미 반납된 대여 건입니다: {rental_id}")
        if return_date < date.fromisoformat(target["rent_date"]): raise ValueError("반납일은 대여일보다 빠를 수 없습니다.")
        overdue_days = max(0, (return_date - date.fromisoformat(target["due_date"])).days)
        late_fee = self._get_policy(target["category"]).calculate_late_fee(overdue_days)
        target.update({"returned": True, "return_date": return_date.isoformat(), "overdue_days": overdue_days, "late_fee": late_fee})
        inventory[target["item_id"]]["stock"] += 1
        self.repository.save_inventory(inventory); self.repository.save_rentals(rentals)
        return target

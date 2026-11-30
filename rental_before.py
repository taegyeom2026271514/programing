"""구조 개선 전(Before): 입력 검증, 품목별 if/elif 분기, JSON 입출력이 결합된 절차형 코드."""
import json
from datetime import date, timedelta
from pathlib import Path

def load_json(path: str, default):
    p = Path(path)
    if not p.exists(): return default
    with p.open("r", encoding="utf-8") as f: return json.load(f)

def save_json(path: str, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False, indent=2)

def rent_item(inv_path: str, rent_path: str, user_name: str, item_id: str, rent_date_str: str):
    if not user_name.strip(): raise ValueError("사용자 이름을 입력해야 합니다.")
    rent_date = date.fromisoformat(rent_date_str)
    inventory, rentals = load_json(inv_path, {}), load_json(rent_path, [])
    if item_id not in inventory: raise KeyError(f"존재하지 않는 품목입니다: {item_id}")
    item = inventory[item_id]
    if item["stock"] <= 0: raise ValueError(f"재고가 부족합니다: {item['name']}")
    category = item["category"]
    if category == "standard": loan_days = 3
    elif category == "electronics": loan_days = 1
    else: raise ValueError(f"지원하지 않는 품목 분류입니다: {category}")
    due_date = rent_date + timedelta(days=loan_days)
    item["stock"] -= 1
    record = {
        "rental_id": f"R{len(rentals) + 1:03d}", "user_name": user_name.strip(),
        "item_id": item_id, "category": category, "rent_date": rent_date.isoformat(),
        "due_date": due_date.isoformat(), "returned": False, "return_date": None,
        "overdue_days": 0, "late_fee": 0,
    }
    rentals.append(record)
    save_json(inv_path, inventory); save_json(rent_path, rentals)
    return record

def return_item(inv_path: str, rent_path: str, rental_id: str, return_date_str: str):
    return_date = date.fromisoformat(return_date_str)
    inventory, rentals = load_json(inv_path, {}), load_json(rent_path, [])
    target = next((r for r in rentals if r["rental_id"] == rental_id), None)
    if target is None: raise KeyError(f"대여 이력을 찾을 수 없습니다: {rental_id}")
    if target["returned"]: raise ValueError(f"이미 반납된 대여 건입니다: {rental_id}")
    if return_date < date.fromisoformat(target["rent_date"]): raise ValueError("반납일은 대여일보다 빠를 수 없습니다.")
    overdue_days = max(0, (return_date - date.fromisoformat(target["due_date"])).days)
    category = target["category"]
    if category == "standard": late_fee = overdue_days * 500
    elif category == "electronics": late_fee = overdue_days * 2000
    else: raise ValueError(f"지원하지 않는 품목 분류입니다: {category}")
    target.update({"returned": True, "return_date": return_date.isoformat(), "overdue_days": overdue_days, "late_fee": late_fee})
    inventory[target["item_id"]]["stock"] += 1
    save_json(inv_path, inventory); save_json(rent_path, rentals)
    return target

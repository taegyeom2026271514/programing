"""CLI 실행 진입점."""
import shutil
from pathlib import Path
from after.policies import get_extended_policies
from after.repository import JsonRentalRepository
from after.service import RentalService

def main():
    inv_path, rent_path = Path("data/inventory.json"), Path("data/rentals.json")
    if not inv_path.exists(): shutil.copy("data/sample_inventory.json", inv_path)
    repo = JsonRentalRepository(str(inv_path), str(rent_path))
    service = RentalService(repo, get_extended_policies())
    while True:
        print("\n=== 공유 물품 대여 시스템 ===\n1. 재고 조회 | 2. 대여 | 3. 반납 | 4. 이력 | 0. 종료")
        c = input("선택: ").strip()
        try:
            if c == "1":
                for k, v in repo.load_inventory().items(): print(f"[{k}] {v['name']} ({v['category']}) - 재고: {v['stock']}")
            elif c == "2": print("대여 완료:", service.rent_item(input("사용자: "), input("품목ID: "), input("대여일(YYYY-MM-DD): ")))
            elif c == "3": print("반납 완료:", service.return_item(input("대여ID: "), input("반납일(YYYY-MM-DD): ")))
            elif c == "4":
                for r in repo.load_rentals(): print(r)
            elif c == "0": break
        except Exception as e: print(f"[오류] {e}")

if __name__ == "__main__": main()

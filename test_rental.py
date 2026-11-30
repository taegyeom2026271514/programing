"""Before/After 동작·JSON 저장값 일치(6건) + Change(BookPolicy) 및 전체 회귀 테스트(1건)."""
import json, shutil, tempfile, unittest
from pathlib import Path
from before import rental_before
from after.policies import get_base_policies, get_extended_policies
from after.repository import JsonRentalRepository
from after.service import RentalService

SAMPLE_INV = Path("data/sample_inventory.json")


class TestRentalRefactoring(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        base = Path(self.tmp_dir.name)
        self.b_inv, self.b_rent = str(base / "b_inv.json"), str(base / "b_rent.json")
        self.a_inv, self.a_rent = str(base / "a_inv.json"), str(base / "a_rent.json")
        shutil.copy(SAMPLE_INV, self.b_inv)
        shutil.copy(SAMPLE_INV, self.a_inv)
        self.repo_after = JsonRentalRepository(self.a_inv, self.a_rent)
        self.service_after = RentalService(self.repo_after, get_base_policies())

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _assert_json_equal(self):
        with open(self.b_inv, encoding="utf-8") as f1, open(self.a_inv, encoding="utf-8") as f2:
            self.assertEqual(json.load(f1), json.load(f2))
        if Path(self.b_rent).exists() or Path(self.a_rent).exists():
            with open(self.b_rent, encoding="utf-8") as f1, open(self.a_rent, encoding="utf-8") as f2:
                self.assertEqual(json.load(f1), json.load(f2))

    def test_1_normal_rent_and_overdue_return(self):
        self.assertEqual(
            rental_before.rent_item(self.b_inv, self.b_rent, "김철수", "E01", "2026-11-20"),
            self.service_after.rent_item("김철수", "E01", "2026-11-20"),
        )
        self._assert_json_equal()
        b_ret = rental_before.return_item(self.b_inv, self.b_rent, "R001", "2026-11-23")
        a_ret = self.service_after.return_item("R001", "2026-11-23")
        self.assertEqual(b_ret, a_ret)
        self.assertEqual(a_ret["late_fee"], 4000)
        self._assert_json_equal()

    def test_2_boundary_zero_stock(self):
        with self.assertRaises(ValueError):
            rental_before.rent_item(self.b_inv, self.b_rent, "이영희", "E02", "2026-11-20")
        with self.assertRaises(ValueError):
            self.service_after.rent_item("이영희", "E02", "2026-11-20")
        self._assert_json_equal()

    def test_3_boundary_exact_due_date(self):
        rental_before.rent_item(self.b_inv, self.b_rent, "이영희", "U01", "2026-11-20")
        self.service_after.rent_item("이영희", "U01", "2026-11-20")
        b_ret = rental_before.return_item(self.b_inv, self.b_rent, "R001", "2026-11-23")
        a_ret = self.service_after.return_item("R001", "2026-11-23")
        self.assertEqual(b_ret, a_ret)
        self.assertEqual(a_ret["late_fee"], 0)
        self._assert_json_equal()

    def test_4_error_blank_user(self):
        with self.assertRaises(ValueError):
            rental_before.rent_item(self.b_inv, self.b_rent, "   ", "U01", "2026-11-20")
        with self.assertRaises(ValueError):
            self.service_after.rent_item("   ", "U01", "2026-11-20")
        self._assert_json_equal()

    def test_5_error_invalid_item(self):
        with self.assertRaises(KeyError):
            rental_before.rent_item(self.b_inv, self.b_rent, "박민수", "X99", "2026-11-20")
        with self.assertRaises(KeyError):
            self.service_after.rent_item("박민수", "X99", "2026-11-20")
        self._assert_json_equal()

    def test_6_error_return_before_rent_date(self):
        rental_before.rent_item(self.b_inv, self.b_rent, "박민수", "U01", "2026-11-20")
        self.service_after.rent_item("박민수", "U01", "2026-11-20")
        with self.assertRaises(ValueError):
            rental_before.return_item(self.b_inv, self.b_rent, "R001", "2026-11-19")
        with self.assertRaises(ValueError):
            self.service_after.return_item("R001", "2026-11-19")
        self._assert_json_equal()

    def test_7_change_book_policy_and_full_regression(self):
        with self.assertRaises(ValueError):
            rental_before.rent_item(self.b_inv, self.b_rent, "최지우", "B01", "2026-11-20")
        with self.assertRaises(ValueError):
            self.service_after.rent_item("최지우", "B01", "2026-11-20")
        svc = RentalService(self.repo_after, get_extended_policies())
        rec_b = svc.rent_item("최지우", "B01", "2026-11-20")
        self.assertEqual(rec_b["due_date"], "2026-11-27")
        self.assertEqual(svc.return_item(rec_b["rental_id"], "2026-11-29")["late_fee"], 600)
        rec_e = svc.rent_item("김철수", "E01", "2026-11-20")
        self.assertEqual(svc.return_item(rec_e["rental_id"], "2026-11-23")["late_fee"], 4000)
        with self.assertRaises(ValueError):
            svc.rent_item("이영희", "E02", "2026-11-20")
        rec_u = svc.rent_item("이영희", "U01", "2026-11-20")
        self.assertEqual(svc.return_item(rec_u["rental_id"], "2026-11-23")["late_fee"], 0)
        with self.assertRaises(KeyError):
            svc.rent_item("박민수", "X99", "2026-11-20")


if __name__ == "__main__":
    unittest.main(verbosity=2)
"""선택 가산점용 Streamlit 웹 인터페이스."""
import shutil
from datetime import date
from pathlib import Path
import streamlit as st
from after.policies import get_extended_policies
from after.repository import JsonRentalRepository
from after.service import RentalService

INV_PATH, RENT_PATH = Path("data/inventory.json"), Path("data/rentals.json")
if not INV_PATH.exists(): shutil.copy("data/sample_inventory.json", INV_PATH)
repo = JsonRentalRepository(str(INV_PATH), str(RENT_PATH))
service = RentalService(repo, get_extended_policies())

st.title("공유 물품 대여 관리 시스템")
t1, t2, t3 = st.tabs(["재고 현황", "물품 대여", "물품 반납 및 이력"])
with t1:
    inv = repo.load_inventory()
    st.table([{"품목 ID": k, "품목명": v["name"], "분류": v["category"], "재고": v["stock"]} for k, v in inv.items()])
with t2:
    inv = repo.load_inventory()
    user, item_id, rent_dt = st.text_input("사용자 이름"), st.selectbox("품목", list(inv.keys())), st.date_input("대여일", value=date.today())
    if st.button("대여하기"):
        try: st.success(service.rent_item(user, item_id, rent_dt.isoformat()))
        except Exception as e: st.error(str(e))
with t3:
    rentals = repo.load_rentals()
    active = [r["rental_id"] for r in rentals if not r["returned"]]
    if active:
        sel, ret_dt = st.selectbox("대여 ID", active), st.date_input("반납일", value=date.today())
        if st.button("반납하기"):
            try: st.success(service.return_item(sel, ret_dt.isoformat()))
            except Exception as e: st.error(str(e))
    st.dataframe(rentals)

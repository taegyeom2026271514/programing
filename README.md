# 공유 물품 대여 시스템 (프로그래밍언어의기초 과제 2)
- 작성자: 김태겸 (2026271514)
- 실행 환경: Python 3.10 이상 (본 과제 검증 환경: Python 3.13.18, CLI·테스트는 표준 라이브러리만 사용)
- 외부 패키지 의존성 (웹 UI 실행 시): `pip install streamlit>=1.35.0`

## 코드 구성
- `before/rental_before.py`: 개선 전 단일 절차형 스크립트
- `after/policies.py`: Strategy 패턴 (`RentalPolicy`, `StandardPolicy`, `ElectronicsPolicy`, `BookPolicy`)
- `after/repository.py`: JSON 저장소 (`JsonRentalRepository` - `load/save_inventory`, `load/save_rentals`)
- `after/service.py`: 핵심 비즈니스 로직 (`RentalService` - `rent_item`, `return_item`)
- `after/main.py`: 터미널(CLI) 실행 파일 (`try/except`로 Service 예외를 잡아 오류 출력)
- `tests/test_rental.py`: Before/After 동작·JSON 저장값 일치(6건) 및 Change 전체 회귀 테스트(1건)
- `data/sample_inventory.json`: 초기 예시 재고 데이터
- `app.py`: 선택 가산점용 Streamlit 웹 인터페이스 (`st.error`로 Service 예외 표시)

## 실행 및 검사 방법 (프로젝트 루트 폴더에서 실행)
1. 자동 테스트: `python -m unittest discover -s tests -v`
2. CLI 실행: `python -m after.main`
3. 웹 UI 실행(선택 가산점): `pip install streamlit>=1.35.0 && streamlit run app.py`

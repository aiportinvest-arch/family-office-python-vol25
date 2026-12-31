# 패밀리오피스, 증거만큼 적립하고 인출하라 — 파이썬 코드판 19권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 시작하기: 첫 화면에서 길을 잡는다 | ch01_engine.py, ch01_tag.py |
| `ch02/` | 2장 입력 방법 세 가지: 말로, 서류로, 직접 | ch02_engine.py, ch02_ledger.py |
| `ch03/` | 3장 가족 은퇴 계획 만들기: 직접 입력의 여섯 칸 | ch03_engine.py, ch03_guard.py |
| `ch04/` | 4장 결과 읽는 법: 숫자가 뜻하는 것과 뜻하지 않는 것 | ch04_calc.py, ch04_engine.py |
| `ch05/` | 5장 계획을 바꿔 보기: 한 번에 하나씩 | ch05_engine.py, ch05_grid.py |
| `ch06/` | 6장 쉬운 화면과 전문가 화면: 같은 탭, 다른 모양 | ch06_engine.py, ch06_replay.py, ch06_screens.py, ch05_grid.py |
| `ch07/` | 7장 세금·연금 규칙과 근거: 이 숫자를 얼마나 믿을 수 있나 | ch07_claim.py, ch07_engine.py |
| `ch08/` | 8장 저장하고 나누기: 보고서, 표, 그리고 전문가와 함께 보기 | ch08_engine.py, ch08_export.py, ch05_grid.py |
| `ch09/` | 9장 상품 솔루션 읽는 법: 내 계획에서 상품 ’유형’까지 | ch09_engine.py, ch09_map.py, ch09_rules.py |
| `ch10/` | 10장 견적 확인과 출처 상태: 숫자를 풀어 보고, 낡지 않게 | ch10_quote.py, ch10_site.py |
| `ch11/` | 11장 가진 것: 자산 구성과 가구 연결 | ch11_assets.py, ch11_engine.py |
| `ch12/` | 12장 물려줄 때: 상속세의 구조와 상속인별 몫 | ch12_engine.py, ch12_estate.py |
| `ch13/` | 13장 집: 가질 때, 팔 때, 살 때 | ch13_식.py, ch13_엔진.py |
| `ch14/` | 14장 미리 줄 때: 증여의 10년 합산과 공제 | ch14_식.py, ch14_엔진.py |
| `ch15/` | 15장 계산해 보기와 ‘반영되지 않은 항목’ | ch15_식.py, ch15_엔진.py |
| `ch16/` | 16장 미국 기준: 영어 화면의 자산·상속 | ch16_식.py, ch16_엔진.py |
| `ch17/` | 17장 무엇을 받고 무엇을 하지 않나: 장부의 칸과 한계 | ch17_fields.py, ch17_mask.py, ch17_record.py |
| `ch18/` | 18장 영어·스페인어 화면 안내 | ch18_engine.py, ch18_screen.py, ch18_translate.py |
| `ch19/` | 19장 자주 묻는 질문 | ch19_check.py, ch19_join.py, ch19_panel.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(표준 라이브러리만 사용). 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
python -B ch01/ch01_engine.py
```

- 가상 자료를 쓰는 스크립트는 다른 자료 없이 돕니다.
- 계산 엔진·사이트 함수를 불러 대조하는 스크립트는 환경변수 `AIPORT_ROOT`(소스 루트: `engine/`, `coord/`, `site/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 엔진과 사이트 소스가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 가정에 따른 연구·교육용 계산이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)

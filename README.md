# 대출 신호등

주택담보대출 한도 계산기 사이트. 수하물 신호등·자동차세 신호등과 같은 방식(파이썬 빌더 → 정적 HTML)입니다.

주소: https://zxc3285123-web.github.io/loan

## 파일 구조

| 파일 | 역할 | 수정 빈도 |
|---|---|---|
| `_config.py` | 사이트 이름·주소·운영자·이메일·애드센스 ID·규정 기준 시점 | 처음 한 번 |
| `_rules.py` | 지역 목록(규제지역 지정일·방공제), LTV·DSR·스트레스 금리·금액 상한, 정책대출 요건·금리 | 규정이 바뀔 때 |
| `_calc.js` | 계산기 화면 동작 | 거의 안 건드림 |
| `_posts.py` | 가이드 글 원고 20편 | 글 추가할 때 |
| `_build.py` | 빌더 | 거의 안 건드림 |
| `docs/` | **빌드 결과물** — 이 폴더가 사이트입니다 | 자동 생성 |

밑줄(`_`)로 시작하는 파일은 원고와 빌더입니다. **지우면 안 됩니다.**

## 빌드

```bash
python3 _build.py
```

`docs/` 폴더가 통째로 다시 만들어집니다. 파이썬 3만 있으면 됩니다.

## 규정이 바뀌었을 때

- **규제지역 추가·해제** — `_rules.py` 의 `GG_REG_2510`, `GG_REG_2607`, `GG_FREE` 목록을 옮기거나 새 묶음을 만들고 `reg_from` 에 시행 월을 적습니다.
- **LTV·상한·스트레스 금리** — `_rules.py` 위쪽 수치와 `bank_ltv()` 를 고칩니다. 계산기(`_calc.js`)의 같은 규칙도 함께 고쳐야 합니다.
- **정책대출 금리·한도** — `_rules.py` 의 `POLICY`.
- **기준 시점** — `_config.py` 의 `RULES_ASOF`, `_rules.py` 의 `NOW`.

## 배포 (GitHub Pages)

저장소 Settings → Pages → Source: Deploy from a branch, 브랜치 `main`, 폴더 `/docs`.

수정 후: `python3 _build.py && git add -A && git commit -m "수정" && git push`

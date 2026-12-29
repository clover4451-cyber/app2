# KRX 공격형 테마주 가상 투자 (400만 원) — GitHub Pages 자동 시세 대시보드

기존 거시지표 사이트(`clover4451-cyber/app`)와 **완전히 분리된 별도 저장소**(예: `portfolio`)에 올려 사용하는 자동 시세 갱신 대시보드입니다.

## 포함된 파일
- `index.html`: PC Edge/Chrome/모바일에서 깔끔하게 열리는 단일 대시보드 (외부 CDN 없음, `data.json` 자동 로드)
- `data.json`: 보유 종목(수량·평단가·선정 이유) 및 최신 시세/손익 데이터
- `update_portfolio.py`: Yahoo Finance v8 API로 최신 KRX/KOSDAQ 시세를 가져와 `data.json`을 재계산하는 Python 스크립트
- `.github/workflows/update.yml`: 평일 한국장 시간(09:10 / 12:30 / 15:40 KST) 자동 실행 + 수동 실행 워크플로

## 새 저장소 만들기 & 배포 순서 (Edge 한글 번역 기준)
1. **새 저장소 생성**
   - GitHub 오른쪽 위 **`+`** → **새 저장소** 클릭
   - 저장소 이름: `portfolio` (기존 `app`과 반드시 다르게!)
   - 공개 범위: **공개(Public)** 선택 후 생성
2. **파일 업로드**
   - 저장소 화면에서 **`파일 추가`** → **파일 업로드** 클릭
   - 압축을 푼 폴더 안의 `index.html`, `data.json`, `update_portfolio.py`, `README.md`를 드래그해 올리고 **`변경 사항 커밋`** 클릭
   - `.github/workflows/update.yml`은 숨김 폴더라 드래그 시 빠질 수 있으므로, **`파일 추가`** → **새 파일 만들기**를 눌러 파일 이름 칸에 `.github/workflows/update.yml`을 직접 입력한 뒤 내용을 붙여넣고 **`변경 사항 커밋`** 클릭
3. **GitHub Pages 켜기**
   - 저장소 상단 **`설정`** → 왼쪽 **`페이지`** 클릭
   - **`구축 및 배치`** 아래 **`출처`**에서 **`브랜치에서 배포하기`** 선택
   - **`지점`**에서 **`주요`**(`main`) / `/(root)` 선택 후 **`저장`** 클릭
   - 1~2분 뒤 `https://clover4451-cyber.github.io/portfolio/` 주소로 접속하면 대시보드가 열립니다.
4. **자동 갱신 바로 테스트**
   - 저장소 상단 **`행동`**(`Actions`) 탭 클릭 → 왼쪽 `Update KRX Portfolio Prices` 선택 → **Run workflow** 클릭
   - 1분 내로 최신 시세가 `data.json`에 반영되고 페이지에 자동 표시됩니다.

## 보유 수량 / 평단가 수정 방법
- GitHub 저장소에서 `data.json`을 클릭 → 연필 아이콘(편집)으로 `qty`, `avgPrice`, `cash` 등을 수정 후 **`변경 사항 커밋`**하면 다음 자동 갱신부터 수정된 수량·평단 기준으로 손익이 계산됩니다.

# 교양이의 자리 (Gyoyang's Seat)

독서기록 앱입니다. 광장에서 공개된 서재와 책을 찾고, 내 서재에 책과 명언, 서평, 독후감을 남깁니다.

## 여는 곳

- claude.ai 아티팩트: 로그인한 계정에 기록이 저장되고, 서재 공개와 웹 검색 업그레이드까지 됩니다.
- GitHub 주소: `https://huisungahn.github.io/Gyoyang-s-Seat/` (아래 방법으로 한 번 켜야 열립니다)

### GitHub 주소 켜는 법

1. 이 저장소의 **Settings**를 엽니다.
2. 왼쪽 메뉴에서 **Pages**를 누릅니다.
3. **Source**를 **Deploy from a branch**로 둡니다.
4. **Branch**를 `main`, 폴더를 `/ (root)`로 고르고 **Save**를 누릅니다.
5. 몇 분 뒤 같은 화면 위쪽에 주소가 나타납니다.

GitHub 주소에서는 기록이 지금 쓰는 브라우저에만 저장되고, 공개 서재와 웹 검색 업그레이드는 쓸 수 없습니다.

## 파일

- `index.html`: 앱 전체 화면과 동작
- `plaza-books.json`: 광장에 기본으로 꽂힌 책 500권 (역사, 문학, 수학, 과학 각 100권, 종교, 철학 각 50권)
- `nlk/`: 책 찾기에 쓰는 국립중앙도서관 자료 2,138,521권. `t*.json.gz`은 제목순, `i*.json.gz`은 ISBN순 색인이며 gzip으로 줄여 둠
- `audio/`: 클래식 9곡 (공개 악보를 컴퓨터 악기로 연주한 MP3)
- `lib/zxing.min.js`: 사진 속 ISBN 바코드와 QR을 읽는 라이브러리 (Apache-2.0)
- `tools/`: 도서 자료와 음원을 만든 스크립트

## 알아 두기

- 도서 자료에는 한국 ISBN(978-89, 979-11)이 붙은 책을 모두 담았습니다. 외국에서 나온 책과, 원본 자료가 만들어진 2022년 무렵 이후의 책은 없습니다.
- 제목, 저자, 출판사는 국립중앙도서관 자료의 표기를 그대로 씁니다. 아주 긴 항목만 끝을 줄였습니다.
- 버전 업그레이드는 도서 자료를 먼저 찾고, 없을 때 웹에서 국립중앙도서관 표기를 찾습니다.
- 비공개 독후감은 공개 서재의 사본에 저장하지 않습니다.

## 출처

- 도서 자료: [국립중앙도서관 도서 정보](https://huggingface.co/datasets/Bingsu/national_library_of_korea_book_info) (공공누리 제1유형, 가공하여 사용)
- 악보
  - [Mutopia Project](https://github.com/MutopiaProject/MutopiaProject): 베토벤 교향곡 5번과 7번, 바흐, 드뷔시 (CC0 1.0), 쇼팽 녹턴 (CC BY-SA 4.0, 입력 Renato Biolcati Rinaldi)
  - [PDMX](https://huggingface.co/datasets/openmusic/pdmx): 차이콥스키, 라흐마니노프, 모차르트, 생상스 (CC0 1.0). 차이콥스키와 라흐마니노프는 자료의 박자 오류를 고쳐 썼습니다.
- `audio/nocturne.mp3`는 CC BY-SA 4.0, 나머지 `audio/` 파일은 CC0 1.0입니다.
- 음색: MuseScore General SoundFont (MIT)

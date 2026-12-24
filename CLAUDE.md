# CLAUDE.md — 로봇 인 스쿨 작업 안내

이 파일은 Claude Code가 이 저장소에서 일할 때 먼저 읽는 안내서입니다.

## 프로젝트 한 줄 요약

초등학생(주 대상 5~6학년)이 Python으로 학교 도우미 로봇을 움직이는 3D 코딩 교육 시뮬레이터.
`index.html` 하나로 돌아가며, three.js(3D)와 Pyodide(브라우저 Python)를 CDN에서 불러온다.

## 꼭 지킬 것

1. **단일 HTML 유지.** 앱은 `index.html` 하나다. 빌드 도구를 들이지 않는다. 교사가 파일 하나만 들고 다닐 수 있어야 한다.
2. **미션 판정을 깨지 않는다.** 코드를 고친 뒤에는 반드시 `npm test`를 돌려 `52 / 52`를 확인한다.
   - 미션의 좌표(`startState`), 벽, 목표, `review` 조건은 판정과 묶여 있다. 맵을 꾸밀 때 이 값은 건드리지 않는다.
   - 3D 소품은 플레이 영역 **밖**에만 세운다. 안쪽에는 바닥 그림(decal)만 그린다.
3. **아이에게 정답을 주지 않는다.** 로봇의 말·실패 안내는 "상태 보고"(어디에 있고 어디를 보는지, 몇 번째 줄에서 멈췄는지)까지만. 예제 코드는 아이가 직접 열어 보게 한다.
4. **한 화면에 들어오게.** 화면이나 카드를 세로로 길게 늘어뜨리지 않는다. 데스크톱·노트북·iPad 가로에서 미션 화면은 스크롤 없이 들어와야 한다(`npm run test:layout`).
5. 화면 문구는 한국어, 초등학생이 읽을 수 있는 말로.

## 구조 (index.html 안)

| 영역 | 찾는 법 | 하는 일 |
|---|---|---|
| 제목 화면 | `#titleScreen`, `openTitle()`, `titleActions` | 첫 화면. 시작하기·이어하기·로봇 소개·샌드박스 |
| 미션 데이터 | `const missions=[...]` (한 줄짜리 큰 JSON) | 52개 미션. `mode`가 `grid`(1~12) 또는 `motor`(13~52). `id`는 순서(1부터)와 같아야 한다(진도·배지가 `id-1`을 씀). 추가 필드: `controllerStart`(편집기에 내 조종기를 미리 채움), `starter`(수리 미션의 고장 난 시작 코드), `pilotDemo`(테스트가 누를 버튼 순서. `["앞", 2]`처럼 쓰면 2초 누른 것), `noPilot`(50~52 표시용. 조종은 이제 중급에서만 나온다) |
| 아이용 목표 | `const kidGoals` | 미션별 한 문장 목표. 화면의 목표 |
| 격자 판정 | `const pythonBridge` | 7×7 칸 이동 시뮬레이션 + 판정 (Python 문자열) |
| 모터 판정 | `const labBridge` | mm 단위 바퀴·센서·카메라·AI 시뮬레이션 + 판정 (Python 문자열) |
| 공통 판정 | `const schoolGrading`, `_campus_grade` | `review` 조건을 검사 |
| 캠퍼스 맵 | `buildCampusLayout`, `campusShell`, `campusFittings`, `campusWall` | 모터 미션의 방 8종 + 실험실 |
| 학교 모델(Blender) | `schoolKitData`(자동 생성, 약 800KB 한 줄), `schoolKit`, `KitBatch`, `kitModel` | 문 너머 방의 바닥·벽·가구, 미션 장애물(`campusWallModels`), 학생(`studentLooks`)의 모델. 한 건물의 모델을 한 덩어리로 합쳐 그린다. 아래 "학교 모델 고치기" 참고 |
| 바깥 건물 | `makeExterior`, `drawConnectedRooms`, `furnish`, `dressWall`, `frameSchoolView` | 미션의 `campus.exterior`로 외벽·출입구·주변 방을 그림(13~52). 로봇은 시작방 + 문(`door`) + 문 너머 `hall`·`lobby`·`seats`·`court` 방까지 다닐 수 있다(`_campus_layout`, labBridge 안). 벤치·농구대는 장애물로 함께 계산한다. 교실·도서관·급식실 같은 가구 많은 방은 배경이라 들어갈 수 없다. JS 그림과 Python 판정이 같은 계산을 따로 하므로, 방 배치나 `furnish`를 바꾸면 `_campus_layout`도 맞춘다. 미션 `walls`는 어디에 두든 그 맵 모양의 사물함·책꽂이·화단으로 그려지고 장애물이 된다 |
| 격자 방 | `buildSchoolScene`, `sceneStyles` | 1~12번 미션의 방과 팔레트 |
| 로봇 모델 | `labRobot`, `labHead`, `labArms`, `labWheels` | 바퀴 2개·팔·집게·LED 얼굴 |
| 로봇 연기 | `updateRobotMotion`, `setRobotMood`, `playGesture` | 가감속 기울임·호흡·깜빡임·표정·몸짓 |
| 조종 모드 | `pilotSession`, `pilot`, `#pilotBar` | 로봇 실험실과 중급 미션(13~28, `pilotPlace`). 고급은 코드로만 푼다. 작은 지도는 로봇을 따라다닌다(`pilotMapFollow`). `controller.bind`로 연결한 함수가 버튼이 된다. **버튼 함수가 입력값을 하나 받으면(`def 앞으로(시간):`) 꾹 눌렀다 뗀 시간(초, 0.1~4)이 그 값으로 들어가고(⏱ 버튼, 누르는 동안 게이지), 입력값이 없으면 누를 때 한 번 실행한다.** 길게 눌러 반복하는 방식은 없앴다. 손가락 압력은 iPad에서 값이 나오지 않아 쓰지 않는다. 카메라가 주 화면. 실험실은 `labFrame` 기준으로 상태를 되돌리고, 미션은 출발선부터의 도전 기록을 `_school_grade`로 판정(부딪히면 초기화해야 성공). 앞에서 만든 버튼(`myControllerKey`)은 자동으로 들어 있다. 실험 실행은 코드가 버튼 정의(`def` + `controller.bind`)뿐일 때만 버튼 만들기로 바뀌고(`pilotButtonsOnly`), 그 밖의 코드는 그대로 실행한다. 이때 labBridge의 `_ControllerStub`이 bind를 기록만 한다 |
| 로봇 수업(13~15) | `lessonPlan`, `lesson`, `lessonRender`, `lessonShowStage`, `codeNotes`, `controllerSketch` | 조종기 조립 수업. **퀴즈·빈칸은 없다**(사용자 요청). 걸음 종류: 눌러서 시간 재기(`press`) → 코드를 한 줄씩 보여 주며 조각마다 뜻 설명(`show`) → 버튼 달기(`join`). `upto`는 보여 줄 코드 줄 수, `run`은 그 자리에서 로봇을 움직여 보는 버튼, `notes`는 `[코드 조각, 설명]`(조각은 새로 나온 줄 안에 있어야 색칠된다) |
| 입체 조종기(16~28) | `remote`, `remoteOpen`, `remoteKeys`, `pilotHold`, `remoteDraw`, `_mission_live` | 코딩판 없이 3D 조종기가 창을 채우고 가운데 화면에 로봇 시야가 나온다. 왼쪽 스틱 앞/뒤, 오른쪽 스틱 왼쪽/오른쪽, 나머지는 버튼 8칸(`remoteSlots`). 누르는 동안 학생 함수를 `시간=0.1`로 되풀이 부른다. 부딪힐 조각은 `_mission_live`가 통째로 되돌려서 충돌로 기록되지 않는다. 미션에 필요한 새 버튼은 `lessonPlan`의 `say`·`code`·`notes`로 자동으로 달리고 설명 카드가 뜬다. '코드로 하기'로 편집기를 열 수 있다 |
| 조종기 편집(16~28) | `kit`, `kitBox`, `kitSaved`, `kitSave`, `kitTunes`, `greetings`, `_mission_rebind` | 한 번 만든 버튼은 버튼 상자에 남고, 스틱 네 개 말고 여덟 개까지 조종기에 켤 수 있다. 이번 미션에 꼭 필요한 버튼은 늘 켜진다. 숫자는 막대, `print`의 말은 글자 칸으로 고치고 코드도 함께 바뀐다. 저장해도 로봇 위치와 옮긴 물건은 그대로다. 개발자 모드에서 고친 버튼은 따로 저장한다. `robot.bow`는 조종기에서만 쓰는 보여 주기용 명령 |
| 학교 사람들과 대화 | `schoolFolk`, `schoolRounds`, `schoolTalk`, `folkStep`, `talkOpen`, `folkSay` | 16~28번에 적용(29번부터는 센서 미션의 `walkers`만). `schoolFolk`는 인물(이름·모델·색), `schoolRounds`는 미션별 자리와 동선(mm)과 만났을 때 한마디(`then`은 시작 대화 뒤 먼저 가서 기다릴 길), `schoolTalk`는 시작(`open`)·성공(`done`) 대화. 사람은 그림일 뿐이라 채점과 상관없고 로봇이 오면 비켜 준다(센서 미션의 `walkers`와 다름). 말투: 어른은 "로봇 씨"라고 부르고 존댓말, 로봇은 어른에게 존댓말·아이에게 반말. 선택지는 반응만 바뀌고 틀린 답이 없다 |
| 센서 작업대(29~52) | `bench`, `benchPlan`, `benchSensors`, `benchRun`, `benchResult`, `benchChart`, `benchFollow` | 센서 달기 → 코드 맞추기 → 시뮬레이션(센서 값 그래프) → 값 고치기. 비계는 점점 줄어든다: `slots`에 `range`(막대)만 → `picks`(고르기) 추가 → `outline`(편집기에 순서 주석만). 처음 값(`from`)은 **일부러 실패하는 값**이고, 실패하면 센서 값과 생각할 질문(`think`)만 알려 주고 맞는 값은 말하지 않는다. 맞는 값은 `tests/bench.js`에만 있다. 33·37·40·41은 작업대 없이 편집기로 푼다 |
| 패드 입력 | `plainPython`, `cleanEditor`, `typeKey`, `#codeKeys`, `.touchPad` | 패드 자판이 넣는 닮은꼴 글자(`“ ” ‘ ’`, 전각 기호)를 파이썬 글자로 바꾼다. 글자 수가 그대로라 커서가 밀리지 않고, 문자열 속 글과 주석은 건드리지 않는다. 터치 기기에서만 편집기 위에 기호 버튼 줄이 나온다. 안드로이드는 keydown 값이 안 나와서 `beforeinput`으로 괄호 짝과 자동 들여쓰기를 처리한다 |
| 단계 | `schoolLevels`, `missionLevel`, `levelStarts`, `browseChapters` | 초급·중급·고급과 미션 지도(노선도). 각 단계의 첫 미션(1, 13, 29)은 처음부터 열려 있다 |
| 로봇 말 | `robotSay`, `chatterLine`, `updateChatter` | 말풍선, 혼잣말(미션당 최대 3번, 끌 수 있음) |
| 실행 결과 | `reportRunLines`, `markLine`, `friendlyError` | 멈춘 줄 표시와 쉬운 오류 설명 |
| 진도 저장 | `progressKey`, `checkpointKey`, `resumeIndex()`, `legacyRemap` | localStorage(v3). v2(40개 시절) 기록은 `legacyRemap`으로 새 번호에 옮긴다. 완성한 조종기는 `myControllerKey`에 저장 |

## 학습 흐름 (장 = `schoolChapters`)

| 단계 | 장 | 미션 | 성격 |
|---|---|---|---|
| 초급 | 1~3 | 1~12 | 격자 위에서 코드만. 순서, 반복, 조건 |
| 중급 | 4~6 | 13~28 | 13~15는 조종기 조립(코드를 한 줄씩 설명, 퀴즈 없음), 16부터는 완성된 입체 조종기로 로봇 시야를 보며 직접 조종. `review.binds`는 13~15에서 만든 버튼을 검사한다 |
| 고급 | 7~11 | 29~52 | 센서(29~45, 33·41은 `starter`의 버그 고치기), AI(46~49), 종합 임무(50~52). `variants`로 상황이 바뀌므로 코드로만 푼다. 52개를 모두 깨면 졸업장(`showGraduation`) |

화면 색은 제목 그림을 따른다: 하늘색 바탕, 흰 패널, 회청색 테두리, 노란 LED. 어두운 화면은 편집기·콘솔·로봇 얼굴뿐이다. 단계 색은 `--level`(초록·파랑·주황). 그라데이션 장식, 빛 번짐, 이모지 아이콘은 쓰지 않는다. 새 화면 규칙은 CSS의 "학교 화면" 구역에 있다.

시작방 안에서 끝나는 미션은 버튼을 처음 만드는 13, 14, 15뿐이다. 나머지 모터 미션은 문 너머까지 가고, 새 미션도 맵의 방을 되도록 다 쓰게 한다. 문 밖 경로는 길어도 괜찮다(조종 모드로 갈 수 있으므로). 바닥 글씨(`campusFloorLabel`)는 글자 비율대로 판 크기를 정하므로 `width`는 최대 폭일 뿐이다.

박스를 내려놓은 직후처럼 로봇이 이미 물건과 겹쳐 있으면, 그 물건에서 멀어지는 움직임은 허용한다(`_clear`의 `origin`). 바닥 센서 초록(충전기)은 95mm 안, 도킹은 100mm 안이다.

좌우 방향: `scene.scale.x=-1`로 3D 장면을 뒤집어야 시뮬레이터의 왼쪽·오른쪽이 화면과 맞는다. 장면 밖의 것(카메라 위치·시선, 화면 위 말풍선 좌표)은 x 부호를 직접 뒤집고, 글자가 있는 텍스처는 `mirrorText()`를 거친다.

Python 브리지 문자열은 `\n`이 이스케이프된 상태로 들어 있다. 고칠 때는 실제 줄바꿈이 아니라 `\n`을 써야 하고, 고친 뒤 반드시 `npm test`.

## 학교 모델 고치기 (Blender)

- `models/build_school_kit.py`가 모델 86개를 만든다. 로봇 몸·바퀴·팔·센서와 3관절 로봇팔은 `kit_robot.py`, 충전소·접수대 같은 장소와 학교 물건은 `kit_places.py`, 조종기는 `kit_remote.py`, 학교 어른은 `kit_people.py`에 있고 함께 실행된다. Blender에서 실행하면 `models/*.glb`와 `models/school_kit.blend`를 저장한다. 그다음 `node models/pack.js`가 `index.html`의 `schoolKitData` 줄을 새로 쓴다. 게임은 `models/` 폴더 없이 `index.html`만으로 돌아간다.
- 1 Blender 단위 = 1칸(250mm). 재질 이름은 `이름#색`이고 `accent`·`main`·`uniform`·`skin`·`hair` 같은 이름은 게임에서 색을 바꿔 넣는다.
- 손으로 고친 GLB도 같은 이름과 재질 이름 규칙(GLB 하나에 메시 하나)을 지키면 `pack.js`로 넣을 수 있다. 단, 스크립트를 다시 실행하면 덮어쓴다.
- 장애물 모델(`wall_*`)은 1칸 안에, 벤치·농구대는 `_campus_layout`의 장애물 크기에 맞춘다. 카메라에서 먼 쪽 벽만 높게 세운다.
- 시작방의 바닥 격자·벽과 1~12번 방은 코드로 그린 그대로다.

## 테스트

```bash
npm install          # three, pyodide, puppeteer (처음 한 번)
npm test             # 52개 미션 판정 (브라우저 필요 없음, 빠름). pilotDemo가 있는 미션은 버튼을 만들고 눌러서 판정
npm run test:flow    # 제목 화면 메뉴 → 미션 → 실패/성공 → 이어하기 흐름
npm run test:layout  # 5개 화면 크기에서 버튼·콘솔이 잘리는지
npm run test:lesson  # 중급 16개: 13~15 조립 수업을 끝까지 넘기고, 16부터는 입체 조종기 스틱(0.1초 조각)으로 성공하는지, 글자와 3D 버튼 자리가 맞는지
npm run test:bench   # 고급 센서 작업대: 센서 달기, 처음 값으로 실패, 맞는 값으로 성공, 화면 크기
npm run test:touch   # 패드 입력: 둥근 따옴표 바꾸기, 기호 버튼 줄, 패드 화면 크기(흉내 낸 터치라 실제 기기 확인은 따로)
npm run test:chatter # 혼잣말·토글
npm run shots        # 주요 화면 스크린샷 → tests/shots/
```

`tests/build.js`는 CDN 주소를 `node_modules`의 로컬 사본으로 바꾼 테스트용 복사본(`tests/.run/`)을 만든다. 원본 `index.html`은 건드리지 않는다.
GitHub Actions(`.github/workflows/test.yml`)가 올릴 때마다 판정 검사를 돌린다.

## 알려진 사항

- 헤드리스 크롬에서 카메라 모듈 미션(42~49, 52)을 찍으면 화면 오른쪽 아래에 투명한 사각형이 생긴다. 원본에도 있던 것으로, 소프트웨어 렌더링의 합성 문제로 보인다. 실제 브라우저에서는 아직 확인하지 않았다.
- `tests/build.js`의 Pyodide 리소스 하나가 404를 내지만 엔진은 정상 동작한다.

## 다음 할 일 (우선순위 순)

1. **오프라인 시연판** — `offline/` 폴더에 `index.html` + three.js + Pyodide 핵심 파일(약 15MB) + `시작하기.bat`(윈도우 기본 PowerShell의 `HttpListener`로 로컬 서버를 켜고 브라우저를 여는 실행기). Pyodide는 file://로 열면 fetch가 막혀서 로컬 서버가 꼭 필요하다. 인터넷 없는 연수장·교실에서 USB로 시연하는 용도.
2. **개발자 모드 잠금** — 지금은 제목 화면의 "교사용" 버튼을 누르면 누구나 모든 미션이 열린다. 교사 비밀번호(간단한 숫자)로 잠그기.
3. **판정 안내 다듬기** — 결과는 맞았지만 요구한 방법(예: 반복문)을 안 쓴 경우를 구분해서 "결과는 맞았어! 이번엔 반복문 연습이야"처럼 알려 주기. `_campus_grade`가 어느 조건에서 떨어졌는지 돌려주게 바꿔야 한다.
4. **스파이크 모드** — 16~36번 미션을 LEGO SPIKE Prime 3 문법(`import motor_pair`, `from hub import port`, `async def main()`, `await`, `runloop.run(main())`)으로 풀 수 있게. 시뮬레이터가 그 API를 흉내 낸다. 예: `motor_pair.move_tank_for_time(pair, 왼쪽속도, 오른쪽속도, ms)` ↔ `robot.drive(왼쪽, 오른쪽, ms)`, `distance_sensor.distance(port.X)`는 물체가 없으면 `-1`.
5. **AI 챕터 10 "카메라로 알아보기"** — 학생이 로봇 카메라로 예시를 직접 모으고(`camera.features()` + 라벨) → 학습 → 잘못 알아보는 경우 확인 → 학생이면 인사, 장애물이면 피하기. 실제 웹캠·얼굴은 쓰지 않는다(개인정보).
6. **진도 관리** — 반·번호로 입장, 교사용 진도표(누가 어느 미션에서 몇 번 실패했는지).
7. **모터 미션이 칸 이동처럼 보이는 문제** — 모터 맵 바닥의 체크무늬를 옅게, 45° 회전·곡선이 필요한 미션 추가, 1~12번 다음에 "이제 칸이 아니라 mm로 움직여요" 전환 장면.
8. 제목 그림(약 400KB base64)을 `assets/title.jpg`로 빼서 `index.html` 가볍게 하기(단, 오프라인판·단일 파일 배포와 충돌하지 않게 결정 후).

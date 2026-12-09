<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SHERLOCK HOLMES – THE VARIABLE MYSTERY</title>
  <link rel="stylesheet" href="css/style.css" />
  <link rel="stylesheet" href="css/animations.css" />
  <link rel="stylesheet" href="css/responsive.css" />
</head>
<body class="theme-victorian">
  <!-- 빗방울 & 안개 오버레이 -->
  <div id="ambient-rain" class="ambient-rain" aria-hidden="true"></div>
  <div id="ambient-fog" class="ambient-fog" aria-hidden="true"></div>

  <!-- 메인 타이틀 화면 -->
  <section id="title-screen" class="screen active">
    <div class="title-bg">
      <img src="assets/backgrounds/london-fog.svg" alt="1890년대 안개 낀 런던" class="parallax-layer" />
      <div class="gaslight-glow"></div>
    </div>
    <div class="title-overlay">
      <div class="holmes-crest">
        <img src="assets/characters/holmes-portrait.svg" alt="셜록 홈즈 초상화" />
      </div>
      <p class="era-tag">VICTORIAN LONDON · 1894</p>
      <h1 class="game-logo">SHERLOCK HOLMES</h1>
      <h2 class="game-subtitle">THE VARIABLE MYSTERY</h2>
      <p class="title-quote">"불가능한 것을 모두 제거하고 남는 것이 무엇이든, 그것이 아무리 그럴듯하지 않더라도 진실이다."</p>

      <nav class="title-menu" aria-label="메인 메뉴">
        <button id="btn-new-case" class="btn btn-gold">새로운 사건</button>
        <button id="btn-continue-case" class="btn btn-wood">이어하기</button>
        <button id="btn-case-history" class="btn btn-wood">사건 기록</button>
        <button id="btn-stats" class="btn btn-wood">탐정 통계</button>
        <button id="btn-settings" class="btn btn-wood">게임 설정</button>
        <button id="btn-help" class="btn btn-wood">게임 설명</button>
      </nav>
    </div>
  </section>

  <!-- 게임 플레이 화면 -->
  <section id="game-screen" class="screen">
    <header class="top-bar">
      <div class="top-left">
        <span id="case-badge" class="case-badge">CASE #0000</span>
        <h2 id="case-title" class="case-title">사건 제목</h2>
      </div>
      <div class="top-actions">
        <button id="btn-save-manual" class="btn btn-small btn-wood">저장</button>
        <button id="btn-toggle-bgm" class="btn btn-small btn-wood">BGM: ON</button>
        <button id="btn-toggle-sfx" class="btn btn-small btn-wood">SFX: ON</button>
        <button id="btn-in-game-help" class="btn btn-small btn-wood">도움말</button>
        <button id="btn-back-title" class="btn btn-small btn-crimson">타이틀</button>
      </div>
    </header>

    <div class="game-layout">
      <!-- 왼쪽 사이드바: INVESTIGATION -->
      <aside class="sidebar-left" aria-label="조사 메뉴">
        <div class="panel-header">INVESTIGATION</div>
        <ul class="nav-list" id="investigation-nav">
          <li><button class="nav-btn active" data-view="scene">사건 현장</button></li>
          <li><button class="nav-btn" data-view="locations">장소 이동</button></li>
          <li><button class="nav-btn" data-view="suspects">용의자 조사</button></li>
          <li><button class="nav-btn" data-view="evidence">증거 보관함</button></li>
          <li><button class="nav-btn" data-view="board">추리 보드</button></li>
          <li><button class="nav-btn" data-view="notebook">탐정의 수첩</button></li>
          <li><button class="nav-btn" data-view="timeline">사건 시간표</button></li>
          <li><button class="nav-btn" data-view="puzzles">퍼즐 보관함</button></li>
        </ul>
        <div class="hint-box">
          <div class="hint-header">
            <span>추리 힌트 (3단계)</span>
            <span id="hint-count-label">사용: 0회</span>
          </div>
          <button id="btn-request-hint" class="btn btn-small btn-gold full-width">다음 힌트 열람</button>
          <p id="hint-display" class="hint-text">필요할 때만 단계별 힌트를 확인하세요. (점수 일부 차감)</p>
        </div>
      </aside>

      <!-- 중앙: MAIN SCENE -->
      <main id="main-scene" class="main-scene" aria-live="polite">
        <div id="view-scene" class="game-view active">
          <div class="scene-stage">
            <img id="scene-bg-img" src="assets/scenes/baker-street-study.svg" alt="현재 조사 장소" class="scene-bg" />
            <div class="candle-flicker" aria-hidden="true"></div>
            <div class="scene-caption-bar">
              <span id="current-location-name">221B 베이커가 서재</span>
              <span id="current-seed-label" class="muted">SEED: -</span>
            </div>
          </div>
          <div class="story-box parchment">
            <div id="typewriter-text" class="story-text"></div>
            <div id="scene-hotspots" class="hotspot-list"></div>
          </div>
        </div>

        <div id="view-locations" class="game-view"></div>
        <div id="view-suspects" class="game-view"></div>
        <div id="view-evidence" class="game-view"></div>
        <div id="view-board" class="game-view"></div>
        <div id="view-notebook" class="game-view"></div>
        <div id="view-timeline" class="game-view"></div>
        <div id="view-puzzles" class="game-view"></div>
        <div id="view-accuse" class="game-view"></div>
      </main>

      <!-- 오른쪽: CASE INFORMATION -->
      <aside class="sidebar-right" aria-label="사건 정보">
        <div class="panel-header">CASE INFORMATION</div>
        <div class="progress-summary">
          <div class="stat-row">
            <span>발견 증거</span>
            <strong id="stat-evidence">0 / 0</strong>
          </div>
          <div class="stat-row">
            <span>해결 퍼즐</span>
            <strong id="stat-puzzles">0 / 0</strong>
          </div>
          <div class="stat-row">
            <span>조사 진행률</span>
            <strong id="stat-progress">0%</strong>
          </div>
          <div class="progress-bar-track">
            <div id="progress-bar-fill" class="progress-bar-fill" style="width: 0%"></div>
          </div>
        </div>

        <div class="suspect-mini-list">
          <h3 class="sub-heading">용의자 현황</h3>
          <div id="sidebar-suspects"></div>
        </div>

        <button id="btn-open-accusation" class="btn btn-crimson full-width accuse-btn">
          최종 추리 제출
        </button>
      </aside>
    </div>
  </section>

  <!-- 공용 모달 -->
  <div id="modal-backdrop" class="modal-backdrop hidden" role="dialog" aria-modal="true">
    <div class="modal-card parchment">
      <div class="modal-top">
        <h3 id="modal-title">알림</h3>
        <button id="modal-close" class="btn btn-small btn-wood">닫기</button>
      </div>
      <div id="modal-body" class="modal-body"></div>
    </div>
  </div>

  <!-- 스크립트 로드 (순서 중요) -->
  <script src="js/storage.js"></script>
  <script src="js/sound.js"></script>
  <script src="js/caseGenerator.js"></script>
  <script src="js/characters.js"></script>
  <script src="js/evidence.js"></script>
  <script src="js/dialogue.js"></script>
  <script src="js/puzzles.js"></script>
  <script src="js/deduction.js"></script>
  <script src="js/timeline.js"></script>
  <script src="js/game.js"></script>
  <script src="js/main.js"></script>
</body>
</html>

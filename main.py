from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SHERLOCK HOLMES - THE VARIABLE MYSTERY",
    page_icon="🕵️",
    layout="wide",
)

GAME_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>SHERLOCK HOLMES - THE VARIABLE MYSTERY</title>
  <style>
    :root {
      --bg-void: #0b0908;
      --bg-dark: #15100d;
      --wood-dark: #261912;
      --wood-mid: #3d281c;
      --wood-light: #593b29;
      --gold: #d4af37;
      --gold-soft: #b89436;
      --paper: #efe4cb;
      --paper-dark: #d9c7a3;
      --ink: #1e1610;
      --ink-muted: #5c4938;
      --text-main: #f3ead8;
      --text-muted: #b8a88e;
      --crimson: #7a1c1c;
      --crimson-bright: #a82828;
      --border-gold: rgba(212, 175, 55, 0.45);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background: radial-gradient(circle at top, #1f1510 0%, var(--bg-void) 75%);
      color: var(--text-main);
      font-family: "Georgia", "Noto Serif KR", serif;
      min-height: 100vh;
      overflow-x: hidden;
      line-height: 1.6;
    }

    .hidden {
      display: none !important;
    }

    .full-width {
      width: 100%;
    }

    .muted {
      color: var(--text-muted);
      font-size: 0.85rem;
    }

    @keyframes fogDrift {
      0% { transform: translateX(-6%) translateY(0); opacity: 0.35; }
      50% { transform: translateX(6%) translateY(-8px); opacity: 0.55; }
      100% { transform: translateX(-6%) translateY(0); opacity: 0.35; }
    }

    @keyframes rainFall {
      0% { background-position: 0 0; }
      100% { background-position: -120px 480px; }
    }

    @keyframes gaslightPulse {
      0%, 100% { opacity: 0.25; transform: scale(1); }
      50% { opacity: 0.45; transform: scale(1.04); }
    }

    @keyframes cluePop {
      0% { transform: scale(0.94); opacity: 0; }
      100% { transform: scale(1); opacity: 1; }
    }

    .ambient-fog {
      position: fixed;
      inset: -10%;
      background: radial-gradient(ellipse at 30% 40%, rgba(210, 215, 220, 0.14), transparent 60%),
                  radial-gradient(ellipse at 75% 65%, rgba(180, 175, 160, 0.12), transparent 65%);
      animation: fogDrift 18s ease-in-out infinite;
      pointer-events: none;
      z-index: 1;
    }

    .ambient-rain {
      position: fixed;
      inset: 0;
      background-image: repeating-linear-gradient(
        108deg,
        rgba(200, 220, 240, 0.08) 0px,
        rgba(200, 220, 240, 0.08) 1px,
        transparent 1px,
        transparent 28px
      );
      animation: rainFall 1.1s linear infinite;
      pointer-events: none;
      z-index: 1;
    }

    .gaslight-glow {
      position: fixed;
      top: 10%;
      right: 12%;
      width: 220px;
      height: 220px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(255, 204, 102, 0.4), transparent 70%);
      animation: gaslightPulse 4.5s ease-in-out infinite;
      pointer-events: none;
      z-index: 1;
    }

    .screen {
      display: none;
      min-height: 100vh;
      position: relative;
      z-index: 2;
    }

    .screen.active {
      display: block;
    }

    #title-screen.active {
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 1.5rem 0;
    }

    .title-overlay {
      position: relative;
      z-index: 3;
      max-width: 720px;
      width: 92%;
      padding: 2.2rem;
      background: rgba(16, 11, 8, 0.9);
      border: 1px solid var(--border-gold);
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.85);
      text-align: center;
      border-radius: 6px;
    }

    .era-tag {
      letter-spacing: 0.25em;
      color: var(--gold);
      font-size: 0.85rem;
      margin-bottom: 0.4rem;
    }

    .game-logo {
      font-size: clamp(1.9rem, 4.5vw, 3rem);
      letter-spacing: 0.12em;
      color: var(--gold);
      text-shadow: 0 2px 18px rgba(212, 175, 55, 0.35);
    }

    .game-subtitle {
      font-size: clamp(1rem, 2.2vw, 1.3rem);
      letter-spacing: 0.2em;
      color: var(--text-main);
      margin: 0.35rem 0 1rem;
    }

    .title-quote {
      font-style: italic;
      color: var(--text-muted);
      font-size: 0.95rem;
      margin-bottom: 1.5rem;
    }

    .title-menu {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.75rem;
    }

    .btn {
      cursor: pointer;
      border: 1px solid var(--border-gold);
      padding: 0.7rem 1rem;
      font-family: inherit;
      font-size: 0.92rem;
      font-weight: 600;
      border-radius: 4px;
      transition: transform 0.16s ease, box-shadow 0.2s ease;
    }

    .btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.45);
    }

    .btn-small {
      padding: 0.4rem 0.75rem;
      font-size: 0.82rem;
    }

    .btn-gold {
      background: linear-gradient(135deg, #c89f31, #8f6b18);
      color: #140e07;
    }

    .btn-wood {
      background: linear-gradient(180deg, var(--wood-mid), var(--wood-dark));
      color: var(--text-main);
    }

    .btn-crimson {
      background: linear-gradient(180deg, var(--crimson-bright), var(--crimson));
      color: #fff5f5;
    }

    .top-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding: 0.7rem 1.2rem;
      background: var(--wood-dark);
      border-bottom: 1px solid var(--border-gold);
    }

    .top-left {
      display: flex;
      align-items: center;
      gap: 0.8rem;
    }

    .case-badge {
      background: var(--crimson);
      color: #fff;
      padding: 0.2rem 0.6rem;
      border-radius: 3px;
      font-size: 0.8rem;
      font-weight: bold;
    }

    .case-title {
      font-size: 1.1rem;
      color: var(--gold);
    }

    .top-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
    }

    .game-layout {
      display: grid;
      grid-template-columns: 230px 1fr 260px;
      min-height: calc(100vh - 54px);
    }

    .sidebar-left,
    .sidebar-right {
      background: rgba(24, 16, 12, 0.92);
      padding: 1rem;
      border-right: 1px solid var(--border-gold);
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .sidebar-right {
      border-right: none;
      border-left: 1px solid var(--border-gold);
    }

    .panel-header {
      font-size: 0.82rem;
      letter-spacing: 0.16em;
      color: var(--gold);
      border-bottom: 1px solid var(--border-gold);
      padding-bottom: 0.4rem;
    }

    .nav-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.3rem;
    }

    .nav-btn {
      width: 100%;
      text-align: left;
      background: transparent;
      color: var(--text-main);
      border: 1px solid transparent;
      padding: 0.52rem 0.7rem;
      border-radius: 4px;
      cursor: pointer;
      font-family: inherit;
      font-size: 0.9rem;
    }

    .nav-btn:hover,
    .nav-btn.active {
      background: var(--wood-mid);
      border-color: var(--border-gold);
      color: var(--gold);
    }

    .hint-box {
      margin-top: auto;
      background: var(--bg-dark);
      border: 1px solid var(--border-gold);
      padding: 0.75rem;
      border-radius: 4px;
    }

    .hint-header {
      display: flex;
      justify-content: space-between;
      font-size: 0.8rem;
      color: var(--gold);
      margin-bottom: 0.45rem;
    }

    .hint-text {
      margin-top: 0.5rem;
      font-size: 0.84rem;
      color: var(--text-muted);
    }

    .main-scene {
      padding: 1.2rem;
      overflow-y: auto;
    }

    .game-view {
      display: none;
    }

    .game-view.active {
      display: block;
      animation: cluePop 0.3s ease;
    }

    .scene-stage {
      position: relative;
      height: 250px;
      border: 1px solid var(--border-gold);
      border-radius: 6px;
      overflow: hidden;
      margin-bottom: 1rem;
      background: #1b120c;
    }

    .scene-caption-bar {
      position: absolute;
      bottom: 0;
      left: 0;
      right: 0;
      background: linear-gradient(transparent, rgba(10, 7, 5, 0.92));
      padding: 0.7rem 1rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .parchment {
      background: var(--paper);
      color: var(--ink);
      border: 1px solid var(--paper-dark);
      border-radius: 6px;
      padding: 1.2rem;
      box-shadow: inset 0 0 25px rgba(120, 86, 42, 0.25), 0 8px 24px rgba(0, 0, 0, 0.5);
    }

    .story-text {
      font-size: 1rem;
      min-height: 85px;
      white-space: pre-line;
    }

    .highlight-clue {
      color: var(--crimson);
      font-weight: 700;
    }

    .hotspot-list {
      display: flex;
      flex-wrap: wrap;
      gap: 0.55rem;
      margin-top: 1rem;
    }

    .view-title {
      color: var(--gold);
      margin-bottom: 0.8rem;
      font-size: 1.2rem;
    }

    .card-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(235px, 1fr));
      gap: 0.85rem;
      margin-top: 0.75rem;
    }

    .info-card {
      background: var(--wood-dark);
      border: 1px solid var(--border-gold);
      border-radius: 6px;
      padding: 0.9rem;
    }

    .info-card.paper-card {
      background: var(--paper);
      color: var(--ink);
    }

    .card-header-flex {
      display: flex;
      align-items: center;
      gap: 0.7rem;
      margin-bottom: 0.55rem;
    }

    .progress-summary {
      display: flex;
      flex-direction: column;
      gap: 0.4rem;
    }

    .stat-row {
      display: flex;
      justify-content: space-between;
      font-size: 0.88rem;
    }

    .progress-bar-track {
      height: 8px;
      background: var(--bg-void);
      border-radius: 4px;
      overflow: hidden;
      margin-top: 0.2rem;
    }

    .progress-bar-fill {
      height: 100%;
      background: linear-gradient(90deg, var(--gold-soft), var(--gold));
      transition: width 0.3s ease;
    }

    .sub-heading {
      font-size: 0.88rem;
      color: var(--gold);
      margin-bottom: 0.45rem;
    }

    .suspect-mini-item {
      display: flex;
      align-items: center;
      gap: 0.55rem;
      padding: 0.4rem 0;
      border-bottom: 1px solid rgba(212, 175, 55, 0.16);
      font-size: 0.85rem;
    }

    .accuse-btn {
      margin-top: auto;
    }

    .board-canvas {
      position: relative;
      min-height: 380px;
      background: #1d130d;
      border: 1px solid var(--border-gold);
      border-radius: 6px;
      margin-top: 0.75rem;
      overflow: hidden;
    }

    .board-svg {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      pointer-events: none;
      z-index: 1;
    }

    .board-node {
      position: absolute;
      width: 165px;
      background: var(--paper);
      color: var(--ink);
      border: 2px solid var(--wood-light);
      border-radius: 5px;
      padding: 0.55rem;
      cursor: grab;
      user-select: none;
      z-index: 2;
      font-size: 0.82rem;
    }

    .board-node.selected {
      border-color: var(--crimson-bright);
    }

    .modal-backdrop {
      position:

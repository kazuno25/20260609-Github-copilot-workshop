# Pomodoro Webアプリケーション アーキテクチャ案

## 1. 目的
このドキュメントは、Flask と HTML/CSS/JavaScript で実装するポモドーロタイマーWebアプリの設計方針を定義する。

目的は次の2点。
- UIモックに沿った実装を短期間で実現すること
- ユニットテストしやすい構造を最初から採用すること

## 2. 設計原則
- サーバーは薄く、タイマー進行はフロントエンド主導
- ドメインロジックを副作用から分離
- 時間、永続化、通知などの外部依存は注入可能にする
- 状態遷移を明文化し、仕様をテストで固定化

## 3. 全体構成
### 3.1 レイヤー
1. Presentation層
   - HTML/CSSでUIモックを再現
   - JavaScriptでViewModelを描画
2. Application層
   - ユースケース実行
   - Scheduler/Clock/Storage/Notifierの呼び出し調停
3. Domain層
   - 状態遷移と時間計算の純粋関数
   - reducer(state, action) -> newState を中心に実装
4. Infrastructure層
   - Flaskルーティング
   - 必要に応じた設定・履歴API
   - ブラウザAPI連携(localStorage, Notification, Audio)

### 3.2 依存方向
- Presentation -> Application -> Domain
- InfrastructureはApplication/Domainに依存してよい
- Domainは外部依存を持たない

## 4. ディレクトリ方針
本リポジトリのルールに従い、ポモドーロ関連の実装は 1.pomodoro 配下に配置する。

想定構成例:

```text
1.pomodoro/
  app.py
  templates/
    index.html
  static/
    css/
      styles.css
    js/
      main.js
      app/
        controller.js
      domain/
        state.js
        reducer.js
        selectors.js
      ports/
        clock.js
        scheduler.js
        storage.js
        notifier.js
      adapters/
        browserClock.js
        browserScheduler.js
        localStorageAdapter.js
        browserNotifier.js
  tests/
    js/
      domain/
      app/
    python/
      test_routes.py
```

## 5. 状態モデル
### 5.1 主要State
- mode: work | break | long_break
- status: idle | running | paused | finished
- remainingSec: 残り秒数
- startedAtMs: 開始時刻
- endAtMs: 終了予定時刻
- sessionsCompleted: 完了セッション数
- settings:
  - workSec
  - breakSec
  - longBreakSec
  - longBreakInterval

### 5.2 アクション例
- START
- PAUSE
- RESUME
- TICK
- RESET
- SKIP
- COMPLETE_SESSION
- APPLY_SETTINGS

### 5.3 遷移ルール
- idle -> running は START のみ
- running -> paused は PAUSE のみ
- paused -> running は RESUME のみ
- running -> finished は remainingSec <= 0 のとき
- finished -> running は次セッション開始時

禁止遷移を含め、状態遷移表をテストケース化する。

## 6. 時間管理方式
- setIntervalの呼び出し回数ではなく、絶対時刻ベースで残り時間を算出する
  - remainingSec = max(0, floor((endAtMs - nowMs) / 1000))
- Date.nowを直接呼ばず、Clockポート経由で現在時刻を取得する

これにより、ブラウザ負荷やタブ非アクティブ時のドリフトを抑制できる。

## 7. ポート/アダプタ設計(テスト容易性の中核)
### 7.1 Ports
- ClockPort: nowMs()
- SchedulerPort: setInterval/clearInterval相当
- StoragePort: loadSettings/saveSettings/loadStats/saveStats
- NotifierPort: notifySessionComplete/playSound

### 7.2 Adapters
- browserClock
- browserScheduler
- localStorageAdapter
- browserNotifier

### 7.3 テスト時差し替え
- FakeClock
- ManualScheduler(手動tick)
- InMemoryStorage
- SpyNotifier

## 8. Flaskの責務
### 8.1 初期フェーズ
- GET / : 画面配信

### 8.2 拡張フェーズ(必要時)
- GET /api/settings
- POST /api/settings
- GET /api/history
- POST /api/history

方針として、タイマー進行状態をサーバーで持たない。単一ユーザー利用を前提にクライアント完結を優先する。

## 9. UI構成
主要コンポーネント:
- タイマー表示(残り時間)
- モード表示(work/break/long_break)
- 操作ボタン(start/pause/resume/reset/skip)
- 進捗表示(セッション数)
- 設定パネル

設計ポイント:
- DOM操作前に state -> viewModel 変換を行う
- ボタン活性/非活性、ラベル文言はViewModelで決定
- CSS変数で色・余白・角丸をトークン化し、UIモックとの差分調整を容易化

## 10. テスト戦略
### 10.1 ユニットテスト(最優先)
対象:
- Domain: reducer, selectors, time計算, long break判定
- App: ユースケースのオーケストレーション

観点:
- 正常系
- 境界値(0秒、1秒、間隔切替直前)
- 異常系(不正設定値、禁止遷移)

### 10.2 UIロジックテスト
- state -> viewModel を中心に検証
- DOMスナップショット依存を最小化

### 10.3 Flaskテスト
- ルート応答
- API入出力バリデーション
- ステータスコード

## 11. 品質ルール
- Domain層で副作用禁止
- 乱数/現在時刻/I/O直接呼び出し禁止(ポート経由)
- 設定値は必ずバリデーション
- テスト名は Given-When-Then を基本にする

## 12. 実装フェーズ
1. Flask最小構成で画面1枚を返す
2. Domain reducer と state遷移を実装
3. Application層でClock/Scheduler連携
4. UIモック反映
5. localStorage保存追加
6. 通知機能追加
7. 必要になればFlask APIで永続化を拡張

## 13. 今後の拡張候補
- ユーザー認証とユーザー別履歴
- 日次/週次の集中時間分析
- 複数デバイス同期
- PWA対応(オフライン利用)

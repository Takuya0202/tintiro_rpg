# tintiro_rpg
tkinterを使ったチンチロ✖️rpgを組み合わせたアプリ。<br>
このゲームはチンチロの役に応じてプレイヤーの攻撃を与えれるダメージが変動する運が試されるrpgとなっています<br>
ただし、一度振った出目から再び振ってしまうと前回の役は消えてしまうので、より良い出目を狙って賭けに出るか欲張らずにある程度の役で攻撃するかの選択の要素があります。<br>
## 環境
- macOS / Windows どちらでも動作します
- [uv](https://docs.astral.sh/uv/)（Python 本体と依存パッケージをまとめて管理）
- Python 3.13（uv が自動で用意。tkinter / Tk 9.0 込みなので tcl-tk を別途入れる必要はありません）

## 必要パッケージ
依存は `pyproject.toml` / `uv.lock` で管理されており、`uv` が自動でインストールします。
- customtkinter
- pygame
- pillow

## セットアップ方法
uv を使うので、Python のバージョン管理・仮想環境・パッケージインストールは全部 `uv` が面倒を見てくれます。手順はたった3つです。<br>
お使いの OS に合わせて、下記のいずれかを上から順に実行してください。

### macOS
ターミナル（`アプリケーション > ユーティリティ > ターミナル`）を開いて実行します。

#### 1. uv を入れる
まず uv がすでに入っているか確認します。
```bash
uv --version
```
`uv 0.x.x` のようにバージョンが表示されれば導入済みです。そのまま「2. リポジトリを取得」へ進んでください。<br>
`command not found: uv` と表示された場合だけ、以下でインストールします。
```bash
brew install uv
```
Homebrew が無い場合は、公式インストーラでも入れられます。
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 2. リポジトリを取得
```bash
git clone https://github.com/Takuya0202/tintiro_rpg.git
cd tintiro_rpg
```

#### 3. 起動
```bash
uv run main.py
```
初回実行時に、uv が自動で Python 3.13 の取得・仮想環境（`.venv`）の作成・依存パッケージのインストールまで済ませてからゲームを起動します。2回目以降は一瞬で立ち上がります。

### Windows
**PowerShell**（スタートメニューで「PowerShell」または「Windows PowerShell」と検索）を開いて実行します。

#### 1. uv を入れる
まず uv がすでに入っているか確認します。
```powershell
uv --version
```
`uv 0.x.x` のようにバージョンが表示されれば導入済みです。そのまま「2. リポジトリを取得」へ進んでください。<br>
`用語 'uv' は ... 認識されません` のように表示された場合だけ、以下でインストールします（[uv 公式](https://docs.astral.sh/uv/) の PowerShell 用ワンライナー）。
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
インストールが終わったら、**PowerShell を一度閉じて開き直してください**（`PATH` を反映させるため）。

#### 2. リポジトリを取得
```powershell
git clone https://github.com/Takuya0202/tintiro_rpg.git
cd tintiro_rpg
```

#### 3. 起動
```powershell
uv run main.py
```
初回実行時に、uv が自動で Python 3.13 の取得・仮想環境（`.venv`）の作成・依存パッケージのインストールまで済ませてからゲームを起動します。2回目以降は一瞬で立ち上がります。

> ドット風フォント（k8×12）はリポジトリに同梱されており、起動時に自動で読み込まれます。macOS / Windows のどちらでも手動インストールは不要です。

## 終了方法
ゲームは全画面で表示されるため、途中で強制的に終了したいときは以下の手順を踏んでください。macOS / Windows どちらも共通で **`Ctrl + C`** です（macOS の Terminal でも `Cmd + C` はコピーで、中断シグナルは `Ctrl + C`）。

1. `uv run main.py` を実行したターミナル（macOS）／PowerShell（Windows）を **前面に戻す**（`Cmd + Tab` または `Alt + Tab`）
2. その上で **`Ctrl + C`** を押す

## うまく動かないときは
- **`ModuleNotFoundError` が出る** → 依存が入りきっていない可能性があります。`uv sync` を実行してから `uv run main.py` を試してください。
- **文字やボタンが崩れて表示される / 起動時に「Tk 8.6 以上が必要です」と出る** → 通常 uv の Python には Tk 9.0 が同梱されているため起きません。もし出た場合は `uv python install 3.13 --reinstall` を試してから再度 `uv run main.py` してください。
- **フォントがドット風にならない** → 同梱フォントの読み込みに失敗し代替フォントになっています。ゲーム自体は問題なく動作します。
- **（Windows）`uv` コマンドが認識されない** → インストール直後は PATH が反映されていないことがあります。**PowerShell を開き直す**（それでもだめなら Windows を一度サインアウト／再起動）してから、もう一度 `uv --version` を試してください。
## プレイ動画
<p align="center">
  <a href="https://www.youtube.com/watch?v=dVsMqBcDQUg">
    <img src="https://img.youtube.com/vi/dVsMqBcDQUg/0.jpg" width="800" alt="プレイ動画">
  </a>
</p>

## イメージ
### 難易度選択
<img src="readme-images/home.png"></img>

### easy
<img src="readme-images/easy.png"></img>

### normal
<img src="readme-images/normal.png"></img>


### hard
<img src="readme-images/hard.png"></img>

### クリア後
<p float="left">
    <img src="readme-images/win.png" width="45%"></img>
    <img src="readme-images/lose.png" width="45%"></img>
</p>

## developer
- <a href="https://github.com/Takuya0202">Takuya0202 (プログラミング)</a>
- <a href="https://github.com/yuge0915">yuge0915(ドット絵デザイン)</a>

## 開発感想
このアプリケーションは、2024年9月頃から開発を始めました。当時の私は、Pythonのクラス構文やデータベースの知識がなく、唯一扱えるGUIツールとして `tkinter` を用いて制作を行いました。そのため、コードの可読性や技術的な完成度はまだ未熟な部分があります。<br>
それでも、「来場者に楽しんでもらえるゲームを作りたい」という思いから、RPGというジャンルにサイコロを用いた「チンチロリン」の要素を組み合わせることで、運要素が強くありながらも、駆け引きの面白さがあるゲーム性を実現できるのではと考えました。<br>
その結果、イベント期間中の2日間で多くの来場者に遊んでいただき、「一番楽しかった」と感想を寄せてくれた方もいたことは、大きな達成感を得られました。

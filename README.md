# tintiro_rpg
tkinterを使ったチンチロ✖️rpgを組み合わせたアプリ。<br>
このゲームはチンチロの役に応じてプレイヤーの攻撃を与えれるダメージが変動する運が試されるrpgとなっています<br>
ただし、一度振った出目から再び振ってしまうと前回の役は消えてしまうので、より良い出目を狙って賭けに出るか欲張らずにある程度の役で攻撃するかの選択の要素があります。<br>
## 環境
- python:3.11.9
- tcl-tk:9.0
- macos (macbook pro 14インチ)
## 必要パッケージ
- customtkinter
- pygame
- pillow
## セットアップ方法
```bash
git clone https://github.com/Takuya0202/tintiro_rpg.git
pip install -r requirements.txt
python main.py
```
自身の環境にpythonとtcl-tkがインストールされている必要があります<br>
また、<a href="https://littlelimit.net/k8x12.htm">こちら</a>のフォント(k8×12)をご使用のpcにインストールされている必要があります<br>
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

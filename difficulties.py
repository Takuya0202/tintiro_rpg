"""難易度ごとの差分をデータとして定義するモジュール。

元コードでは easy / normal / hard の処理が個別関数として重複していたが、
差分は「敵・HP・ダイス数・スコアレンジ・ログ挙動・メッセージ」だけなので、
それらを Difficulty にまとめて 1 つのゲームロジックから参照する。

メッセージ内の半角/全角スペースの違いは元の表示を忠実に保持している。
"""
import random
from dataclasses import dataclass
from typing import Callable, Optional


@dataclass(frozen=True)
class Difficulty:
    key: str                                # ランキングCSVのキー / enemy_attack のディスパッチ
    form_number: int                        # win_form / lose_form へ渡す番号
    level_text: str                         # 難易度ラベルの文言
    level_text_color: Optional[str]         # ラベル色（None なら CTk 既定色）
    char_image: str                         # 敵キャラ画像パス
    bgm: str                                # BGM パス
    player_hp: int                          # 戦闘開始時のプレイヤーHP
    enemy_hp: Optional[Callable[[], int]]   # 敵HP初期値（None なら初期乱数を維持）
    dice_per_turn: int                      # 1ターンに振れるダイス数
    zorome_range: tuple                     # ゾロ目時のスコア乱数レンジ
    heal_full_hp: int                       # 回復魔法で満タンにしたときのHP
    burn_log: str                           # 火傷ログ（{burn} を含むテンプレ）
    upgrade_win_msg: str                    # ターン経過時の勝利メッセージ（{turn} を含む）
    clear_log_top: bool                     # ターン処理の冒頭でログを消すか
    clear_log_before_mp: bool               # MP回復メッセージの前でログを消すか


EASY = Difficulty(
    key="easy",
    form_number=1,
    level_text="難易度：かんたん",
    level_text_color=None,
    char_image="asset/img/easy/char.png",
    bgm="asset/se/easy/bgm.mp3",
    player_hp=300,
    enemy_hp=None,
    dice_per_turn=5,
    zorome_range=(120, 160),
    heal_full_hp=300,
    burn_log="火傷を負っている {burn}のダメージを負った\n",
    upgrade_win_msg="おめでとう！勇者の勝利 {turn}ターン",
    clear_log_top=False,
    clear_log_before_mp=True,
)

NORMAL = Difficulty(
    key="normal",
    form_number=2,
    level_text="難易度：ふつう",
    level_text_color="white",
    char_image="asset/img/normal/char.png",
    bgm="asset/se/normal/bgm.wav",
    player_hp=200,
    enemy_hp=lambda: random.randint(280, 350),
    dice_per_turn=3,
    zorome_range=(150, 200),
    heal_full_hp=200,
    burn_log="火傷を負っている　{burn}のダメージを負った\n",
    upgrade_win_msg="おめでとう！勇者の勝利　{turn}ターン",
    clear_log_top=False,
    clear_log_before_mp=True,
)

HARD = Difficulty(
    key="hard",
    form_number=3,
    level_text="難易度：むずかしい",
    level_text_color="white",
    char_image="asset/img/hard/char.png",
    bgm="asset/se/hard/bgm.mp3",
    player_hp=200,
    enemy_hp=lambda: 500,
    dice_per_turn=3,
    zorome_range=(150, 200),
    heal_full_hp=200,
    burn_log="火傷を負っている　{burn}のダメージを負った\n",
    upgrade_win_msg="おめでとう！勇者の勝利　{turn}ターン",
    clear_log_top=True,
    clear_log_before_mp=False,
)

import random
import os
import sys
import ctypes
import ctypes.util
from pathlib import Path
import tkinter as tk
import customtkinter as ctk
from PIL import Image,ImageTk
import time
from tkinter import messagebox,font
import ranking
from difficulties import EASY, NORMAL, HARD
from audio import (
    attack_music_normal,
    attack_music_high,
    attacked_music_normal,
    heal_music,
    powerup_music,
    burn,
    win,
    lose,
    miss,
    enemy_masic,
    stop_bgm,
    play_bgm,
)


# スクリプトの場所を基準にする（どのディレクトリから起動してもアセット/CSVを読めるように）
BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)


def _register_font_macos(path):
    try:
        ct_path = ctypes.util.find_library("CoreText")
        cf_path = ctypes.util.find_library("CoreFoundation")
        if not ct_path or not cf_path:
            return False
        ct = ctypes.cdll.LoadLibrary(ct_path)
        cf = ctypes.cdll.LoadLibrary(cf_path)
        cf.CFStringCreateWithCString.restype = ctypes.c_void_p
        cf.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
        cfstr = cf.CFStringCreateWithCString(None, str(path).encode("utf-8"), 0x08000100)  # UTF-8
        cf.CFURLCreateWithFileSystemPath.restype = ctypes.c_void_p
        cf.CFURLCreateWithFileSystemPath.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_bool]
        url = cf.CFURLCreateWithFileSystemPath(None, cfstr, 0, False)  # POSIX パス
        ct.CTFontManagerRegisterFontsForURL.restype = ctypes.c_bool
        ct.CTFontManagerRegisterFontsForURL.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
        ok = ct.CTFontManagerRegisterFontsForURL(url, 1, None)  # kCTFontManagerScopeProcess
        cf.CFRelease.argtypes = [ctypes.c_void_p]
        if url:
            cf.CFRelease(url)
        if cfstr:
            cf.CFRelease(cfstr)
        return bool(ok)
    except Exception:
        return False


def _register_font_windows(path):
    # FR_PRIVATE: このプロセス内でのみ列挙・使用可能。システムには影響しない。
    FR_PRIVATE = 0x10
    try:
        added = ctypes.windll.gdi32.AddFontResourceExW(str(path), FR_PRIVATE, 0)
        return added > 0
    except Exception:
        return False


def register_font(path):
    """同梱の .ttf をこのプロセスに登録し、OSへ手動インストールしなくても
    Tk からファミリ名で使えるようにする。成功で True。"""
    resolved = str(Path(path).resolve())
    if sys.platform == "darwin":
        return _register_font_macos(resolved)
    if sys.platform == "win32":
        return _register_font_windows(resolved)
    return False


# 実行環境チェック: CustomTkinter は Tk 8.6 以上が必要（Tk 8.5 では表示が崩れる）
if tk.TkVersion < 8.6:
    _msg = (
        f"このゲームには Tk 8.6 以上が必要です（現在: Tk {tk.TkVersion}）。\n"
        "`uv run main.py` で起動してください（uv 同梱の Python には Tk 9.0 が入っています）。\n"
        "詳しくは README のセットアップ手順を参照してください。"
    )
    print(_msg, file=sys.stderr)
    try:
        messagebox.showerror("環境エラー", _msg)
    except Exception:
        pass
    sys.exit(1)


# ドット風フォント k8x12 を同梱ファイルから読み込む（OSへのインストール不要）
register_font("asset/font/k8x12.ttf")


store_list=[]

power_up=[]

burned_list=[]

current = None  # 選択中の難易度（Difficulty）。難易度選択で設定。


ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("blue")

root=ctk.CTk()


# 画面解像度に応じたスケール（基準: MacBook Pro 14" = 1512x982）。
# 基準機では 1.0 になり見た目は変わらず、他解像度では相似にスケールする。
_BASE_W, _BASE_H = 1512, 982
SCALE = min(root.winfo_screenwidth() / _BASE_W, root.winfo_screenheight() / _BASE_H)


def S(px):
    return int(round(px * SCALE))


# サイコロ画像（サイズに S() を使うため SCALE / S 定義後に読み込む）
dice_dict={
            1:ctk.CTkImage(light_image=Image.open("asset/img/dice1.png"),dark_image=Image.open("asset/img/dice1.png"),size=(S(75), S(75))),
            2:ctk.CTkImage(light_image=Image.open("asset/img/dice2.png"),dark_image=Image.open("asset/img/dice2.png"),size=(S(75), S(75))),
            3:ctk.CTkImage(light_image=Image.open("asset/img/dice3.png"),dark_image=Image.open("asset/img/dice3.png"),size=(S(75), S(75))),
            4:ctk.CTkImage(light_image=Image.open("asset/img/dice4.png"),dark_image=Image.open("asset/img/dice4.png"),size=(S(75), S(75))),
            5:ctk.CTkImage(light_image=Image.open("asset/img/dice5.png"),dark_image=Image.open("asset/img/dice5.png"),size=(S(75), S(75))),
            6:ctk.CTkImage(light_image=Image.open("asset/img/dice6.png"),dark_image=Image.open("asset/img/dice6.png"),size=(S(75), S(75)))
        }

#font設定
# 同梱フォントの読み込みに失敗しても落ちないよう、無ければ等幅フォントにフォールバック
FONT_FAMILY = "k8x12" if "k8x12" in font.families() else "Courier"
if FONT_FAMILY != "k8x12":
    print("警告: フォント k8x12 を読み込めませんでした。代替フォントで表示します。", file=sys.stderr)
font_30 = (FONT_FAMILY, S(30))
font_70 = (FONT_FAMILY, S(70))
font_45_b = (FONT_FAMILY, S(45), 'bold')
font_50_b = (FONT_FAMILY, S(50), "bold")

root.configure(fg_color="black")

root.title("チンチロrpg")

root.attributes("-fullscreen",True)

frame_player=ctk.CTkFrame(
    root,
    fg_color="black",
    border_width=S(3),
    border_color="white"
)
frame_player.place(relx=0.05,rely=0.55,relwidth=0.20,relheight=0.40)

frame_log=tk.Frame(
    root,
    bg="black"
)

frame_enemy=tk.Frame(
    root,
    bg="black"
)
frame_enemy.place(relx=0.3,rely=0.05,relwidth=0.45,relheight=0.6)
frame_enemy.propagate(False)

frame_player_status=ctk.CTkFrame(
    root,
    fg_color="black",
    border_width=S(3),
    border_color="white"
)
frame_player_status.place(relx=0.05,rely=0.05,relwidth=0.20,relheight=0.30)

frame_player_command=ctk.CTkFrame(
    root,
    fg_color="black",
    border_width=S(3),
    border_color="white"
)

frame_form=tk.Frame(
    root,
    bg="black"
)
frame_form.place(relx=0,rely=0,relheight=1,relwidth=1)
frame_form.propagate(False)

frame_cureent=ctk.CTkFrame(
    root,
    fg_color="black",
    border_width=S(3),
    border_color="white"
)
frame_cureent.place(relx=0.75,rely=0.05,relwidth=0.23,relheight=0.20)

frame_enemy_status=ctk.CTkFrame(
    root,
    fg_color="black",
    border_width=S(3),
    border_color="white"
)
frame_enemy_status.place(relx=0.75,rely=0.35,relwidth=0.23,relheight=0.20)


def start_battle(diff):
    """難易度選択時のエントリ。名前を検証し、戦闘画面へ遷移してセットアップする。"""
    global current
    name = name_entry.get()
    if name == "":
        name_prompt.configure(text="名前が入力されてないよ")
        return
    if len(name) > 5:
        name_prompt.configure(text="名前が長すぎます")
        return
    current = diff
    for widget in frame_form.winfo_children():
        widget.place_forget()
    frame_form.lower()
    frame_enemy.tkraise()
    frame_log.tkraise()
    frame_player.tkraise()
    frame_player_status.tkraise()
    frame_cureent.tkraise()
    frame_enemy_status.tkraise()
    easy_button.place_forget()
    normal_button.place_forget()
    hard_button.place_forget()
    name_entry.place_forget()
    label_name = ctk.CTkLabel(frame_player_status, text=f"勇者：{name}", font=font_50_b)
    label_name.place(relx=0.03, rely=0.04, anchor="nw")
    play_bgm(diff.bgm)
    setup_battle(diff)


def setup_battle(diff):
    """難易度データに従って自分/敵のステータス・敵画像・難易度ラベルを用意する。"""
    count_status.set(diff.dice_per_turn)
    hp_status.set(diff.player_hp)
    if diff.enemy_hp is not None:
        hp_status_enemy.set(diff.enemy_hp())
    image = Image.open(diff.char_image).resize((S(680), S(567)), Image.LANCZOS)
    ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=(S(680), S(567)))
    enemy_label = ctk.CTkLabel(frame_enemy, text="", bg_color="black", image=ctk_image)
    enemy_label.place(relx=0, rely=0, relwidth=1, relheight=1)
    level_kwargs = {"text": diff.level_text, "font": font_50_b}
    if diff.level_text_color is not None:
        level_kwargs["text_color"] = diff.level_text_color
    level_label = ctk.CTkLabel(frame_cureent, **level_kwargs)
    level_label.place(relx=0.08, rely=0.15, anchor="nw")


def shake_dice():
    """ダイスを振り、チンチロの役に応じたスコアを store_list に積む。"""
    count = count_dice()
    if count < 0:
        return
    a, b, c = animation_dice()
    dice_sum = [a, b, c]
    if a == b == c == 1:
        label_dice.configure(text="結果：ピンゾロ")
        store_list.append(random.randint(200, 400))
    elif a == b == c != 1:
        label_dice.configure(text="結果：ゾロ目")
        lo, hi = current.zorome_range
        store_list.append(random.randint(lo, hi) - a ** 2)
    elif (a != b and b != c and a != c) and sum(dice_sum) == 15:
        label_dice.configure(text="結果：しごろ")
        store_list.append(random.randint(70, 100))
    elif a == b != c:
        label_dice.configure(text=f"結果：{c}")
        store_list.append(c ** 2 + 10)
    elif b == c != a:
        label_dice.configure(text=f"結果：{a}")
        store_list.append(a ** 2 + 10)
    elif c == a != b:
        label_dice.configure(text=f"結果：{b}")
        store_list.append(b ** 2 + 10)
    elif a != b != c and sum(dice_sum) == 6:
        label_dice.configure(text="結果：ひふみ")
        store_list.append(0)
    else:
        label_dice.configure(text="結果：目無し")
        store_list.append(5)


def attack():
    """セットしたダイスのスコアで敵を攻撃する。攻撃力upが乗っていれば2倍。"""
    name = name_entry.get()
    turn = count_turn_status.get()
    try:
        if len(power_up) >= 1:
            power_up.pop(-1)
            damage = store_list[-1] * 2
        else:
            damage = store_list[-1]
    except IndexError:
        messagebox.showerror("", "ダイスがセットされてないよ！")
        return
    if damage == 0:
        miss()
        label_enemy_log.delete("1.0", "end")
        label_enemy_log.insert("0.0", text="攻撃が当たらなかった！")
    elif damage <= 50:
        attack_music_normal()
    else:
        attack_music_high()
    label_enemy_log.delete("1.0", "end")
    label_enemy_log.insert("0.0", text=f"{name}は敵に{damage}ダメージ与えた！")
    hp_status_enemy.set(hp_status_enemy.get() - damage)
    player = hp_status.get()
    enemy = hp_status_enemy.get()
    if player <= 0:
        messagebox.showinfo("", "残念！敵の勝利")
        lose()
        lose_form(current.form_number)
        return
    elif enemy <= 0:
        messagebox.showinfo("", f"おめでとう！勇者{name}の勝利　{turn}ターン")
        win()
        win_form(current.form_number)
        return
    root.after(2000, enemy_attack)


def special_heal():
    """MP15を消費してHPを回復する（満タン時のHPは難易度依存）。"""
    mp = mp_status.get()
    hp = hp_status.get()
    if mp >= 15:
        heal_music()
        mp -= 15
        heal = random.randint(50, 120)
        if hp + heal <= 200:
            hp += heal
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", text=f"HPが{heal}回復した\n")
        else:
            hp = current.heal_full_hp
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", text="HPが満タンになった\n")
        hp_status.set(hp)
        mp_status.set(mp)
        root.after(2000, enemy_attack)


def upgrade_turn():
    """敵の行動後の後処理（勝敗判定・ターン経過・ダイス/MP回復・ログ更新）。"""
    diff = current
    player = hp_status.get()
    enemy = hp_status_enemy.get()
    turn = count_turn_status.get()
    mp = mp_status.get()
    if diff.clear_log_top:
        label_enemy_log.delete("1.0", "end")
    if burned_list:
        burn_dmg = random.randint(5, 15)
        player -= burn_dmg
        hp_status.set(player)
        label_enemy_log.insert("0.0", diff.burn_log.format(burn=burn_dmg))
        burned_list.pop(-1)
        status()
    if player <= 0:
        messagebox.showinfo("", "残念！敵の勝利")
        lose()
        lose_form(diff.form_number)
    elif enemy <= 0:
        messagebox.showinfo("", diff.upgrade_win_msg.format(turn=turn))
        win()
        win_form(diff.form_number)
    turn = count_turn_status.get()
    turn += 1
    count_turn_status.set(turn)
    count_status.set(diff.dice_per_turn)
    store_list.clear()
    add_mp = random.randint(5, 8)
    mp += add_mp
    mp_status.set(mp)
    if diff.clear_log_before_mp:
        label_enemy_log.delete("1.0", "end")
    label_enemy_log.insert("0.0", f"MPが{add_mp}回復した\n")
    label_animation_1.configure(image=dice_dict[1])
    label_animation_2.configure(image=dice_dict[1])
    label_animation_3.configure(image=dice_dict[1])
    label_dice.configure(text="出目")


def enemy_attack_easy():
    paturn = random.randint(1, 6)
    list = []
    hp = hp_status.get()
    if paturn <= 3:
        damage_1 = random.randint(10, 20)
        enemy_log = f"スライムの攻撃。{damage_1}のダメージを喰らった\n"
        attacked_music_normal()
        label_enemy_log.delete("1.0", "end")
        label_enemy_log.insert("0.0", enemy_log)
        hp -= damage_1
    else:
        label_enemy_log.delete("1.0", "end")
        label_enemy_log.insert("0.0", "スライムの連続攻撃！\n")
        time.sleep(0.7)
        for _ in range(3):
            damage_2 = random.randint(5, 15)
            label_enemy_log.insert("0.0", f"{damage_2}のダメージを喰らった\n")
            attacked_music_normal()
            root.update()
            time.sleep(1.0)
            list.append(damage_2)
        hp -= sum(list)
    hp_status.set(hp)
    root.after(2000, upgrade_turn)


def enemy_attack_normal():
    list = []
    hp = hp_status.get()
    a = random.randint(1, 2)
    for _ in range(a):
        paturn = random.randint(1, 6)
        if paturn <= 3:
            damage_1 = random.randint(20, 35)
            enemy_log = f"ゴーレム攻撃。{damage_1}のダメージを喰らった\n"
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", enemy_log)
            attacked_music_normal()
            hp -= damage_1
        elif paturn == 4 or paturn == 5:
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", "ゴーレムの連続攻撃！\n")
            time.sleep(0.7)
            for _ in range(3):
                damage_2 = random.randint(10, 15)
                label_enemy_log.insert("0.0", f"{damage_2}のダメージを喰らった\n")
                attacked_music_normal()
                root.update()
                time.sleep(1.0)
                list.append(damage_2)
            hp -= sum(list)
        else:
            damage_3 = random.randint(40, 60)
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", f"ゴーレムの呪文攻撃！{damage_3}のダメージを喰らった\n")
            enemy_masic()
            burned(2)
            hp -= damage_3
        if a == 2:
            root.update()
            time.sleep(2.0)
    hp_status.set(hp)
    root.after(2000, upgrade_turn)


def enemy_attack_hard():
    list = []
    hp = hp_status.get()
    a = random.randint(1, 2)
    for _ in range(a):
        paturn = random.randint(1, 10)
        if paturn <= 4:
            damage_1 = random.randint(10, 30)
            enemy_log = f"竜の王の攻撃。{damage_1}のダメージを喰らった\n"
            attacked_music_normal()
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", enemy_log)
            hp -= damage_1
        elif paturn == 5 or paturn == 6:
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", "竜の王の連続攻撃！\n")
            for _ in range(3):
                damage_2 = random.randint(10, 15)
                label_enemy_log.insert("0.0", f"{damage_2}のダメージを喰らった\n")
                attacked_music_normal()
                root.update()
                time.sleep(1.0)
                list.append(damage_2)
            hp -= sum(list)
        elif paturn <= 9:
            damage_3 = random.randint(20, 30)
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", f"竜の王が紅蓮の炎を放った{damage_3}のダメージを喰らった\n火傷を負った\n")
            burn()
            burned(random.randint(2, 3))
            hp -= damage_3
        else:
            damage_4 = random.randint(70, 100)
            hp -= damage_4
            label_enemy_log.delete("1.0", "end")
            label_enemy_log.insert("0.0", f"竜の王による呪文攻撃\n{damage_4}のダメージを喰らった")
            enemy_masic()
        if a == 2:
            root.update()
            time.sleep(2.0)
    hp_status.set(hp)
    root.after(2000, upgrade_turn)


ENEMY_ATTACKS = {
    "easy": enemy_attack_easy,
    "normal": enemy_attack_normal,
    "hard": enemy_attack_hard,
}


def enemy_attack():
    """現在の難易度に応じた敵の攻撃ルーチンを呼ぶ。"""
    ENEMY_ATTACKS[current.key]()


def roll_dice():
    return random.randint(1, 6)

def animation_dice():
    for _ in range(10):
        current_dice_1=roll_dice()
        current_dice_2=roll_dice()
        current_dice_3=roll_dice()
        label_animation_1.configure(image=dice_dict[current_dice_1])
        label_animation_2.configure(image=dice_dict[current_dice_2])
        label_animation_3.configure(image=dice_dict[current_dice_3])
        root.update()
        time.sleep(0.1)
    return [current_dice_1,current_dice_2,current_dice_3]


def count_dice():#all
    number=count_status.get()
    number-=1
    if number<0:
        pass
    else:
        count_status.set(number)
    return number

def special_powerup():
    global power_up
    name=name_entry.get()
    mp=mp_status.get()
    if mp>=20:
        mp-=20
        powerup_music()
        label_enemy_log.delete("1.0","end")
        label_enemy_log.insert("0.0",f"{name}は攻撃力が上昇した\n")
        mp_status.set(mp)
        root.after(2000,enemy_attack)
        return power_up.append(2)

def burned(args):
    if not burned_list :
        for _ in range(args):
            burned_list.append(1)

def status():
    if burned_list:
        burned_status.configure(text="じょうたい：やけど")
    else:
        burned_status.configure(text="じょうたい：ふつう")


def command_raise():
    frame_player_command.tkraise()

def command_raise_back():
    frame_player.tkraise()

def win_form(x:int):
    for widget1 in frame_cureent.winfo_children():
        widget1.destroy()
    for widget2 in frame_enemy.winfo_children():
        widget2.destroy()
    for widget3 in frame_log.winfo_children():
        widget3.destroy()
    for widget4 in frame_player_command.winfo_children():
        widget4.destroy()
    for widget5 in frame_player_status.winfo_children():
        widget5.destroy()
    for widget6 in frame_player.winfo_children():
        widget6.destroy()
    for widget7 in frame_enemy_status.winfo_children():
        widget7.destroy()
    win_frame=tk.Frame(root,bg="black")
    win_frame.place(relheight=1,relwidth=1,relx=0,rely=0)
    name=name_entry.get()
    turn=count_turn_status.get()
    stop_bgm()
    key = {1: "easy", 2: "normal", 3: "hard"}[x]
    sort_dict, user_rank = ranking.add_and_save(key, name, turn)
    rank_line = ctk.CTkLabel(win_frame, text=f"クリア！勇者{name}は歴代{user_rank}位（{turn}ターン）", font=font_45_b, text_color="white", fg_color="black")
    rank_line.place(relx=0.5, rely=0.13, anchor="center")
    ranking_text = ctk.CTkTextbox(win_frame, text_color="white", fg_color="black", font=font_30, border_width=S(2), border_color="white", corner_radius=S(10))
    ranking_text.place(relx=0.5, rely=0.57, relwidth=0.6, relheight=0.62, anchor="center")
    for i, row in enumerate(sort_dict):
        users_rank = len(sort_dict) - i
        ranking_text.insert("0.0", f"ランキング：{users_rank}位　勇者：{row['名前']}　クリアしたターン：{row['turn']}\n")

def lose_form(x):
    for widget1 in frame_cureent.winfo_children():
        widget1.destroy()
    for widget2 in frame_enemy.winfo_children():
        widget2.destroy()
    for widget3 in frame_log.winfo_children():
        widget3.destroy()
    for widget4 in frame_player_command.winfo_children():
        widget4.destroy()
    for widget5 in frame_player_status.winfo_children():
        widget5.destroy()
    for widget6 in frame_player.winfo_children():
        widget6.destroy()
    for widget7 in frame_enemy_status.winfo_children():
        widget7.destroy()
    win_frame=tk.Frame(root,bg="black")
    win_frame.place(relheight=1,relwidth=1,relx=0,rely=0)
    name=name_entry.get()
    turn=count_turn_status.get()
    stop_bgm()
    key = {1: "easy", 2: "normal", 3: "hard"}[x]
    sort_dict = ranking.load_sorted(key)
    rank_line = ctk.CTkLabel(win_frame, text=f"クリア失敗…勇者{name}は{turn}ターン耐え切った", font=font_45_b, text_color="white", fg_color="black")
    rank_line.place(relx=0.5, rely=0.13, anchor="center")
    ranking_text = ctk.CTkTextbox(win_frame, text_color="white", fg_color="black", font=font_30, border_width=S(2), border_color="white", corner_radius=S(10))
    ranking_text.place(relx=0.5, rely=0.57, relwidth=0.6, relheight=0.62, anchor="center")
    for i, row in enumerate(sort_dict):
        users_rank = len(sort_dict) - i
        ranking_text.insert("0.0", f"ランキング：{users_rank}位　勇者：{row['名前']}　クリアしたターン：{row['turn']}\n")

#タイトル画面（比率ベースのレイアウト）
_logo_src = Image.open("asset/img/dice_logo.png").resize((S(130), S(130)), Image.LANCZOS)
title_logo = ctk.CTkImage(light_image=_logo_src, dark_image=_logo_src, size=(S(130), S(130)))

# タイトル（左ロゴ ＋「チンチロRPG」＋ 右ロゴ）を上部中央に
title_logo_left = ctk.CTkLabel(frame_form, text="", image=title_logo, fg_color="black")
title_logo_left.place(relx=0.31, rely=0.17, anchor="center")
title_label = ctk.CTkLabel(frame_form, text="チンチロRPG", font=(FONT_FAMILY, S(96), "bold"), text_color="white", fg_color="black")
title_label.place(relx=0.5, rely=0.17, anchor="center")
title_logo_right = ctk.CTkLabel(frame_form, text="", image=title_logo, fg_color="black")
title_logo_right.place(relx=0.69, rely=0.17, anchor="center")

# 左：名前入力
name_prompt = ctk.CTkLabel(frame_form, text="名前を入力してね", font=font_45_b, text_color="white", fg_color="black")
name_prompt.place(relx=0.27, rely=0.47, anchor="center")
name_entry = ctk.CTkEntry(frame_form, placeholder_text="ざえもん(4文字まで)", border_width=2, corner_radius=10, border_color="grey", font=font_30, height=S(70))
name_entry.place(relx=0.27, rely=0.60, anchor="center", relwidth=0.32)

# 中央の仕切り線
partition = ctk.CTkFrame(frame_form, fg_color="white", width=S(4))
partition.place(relx=0.5, rely=0.40, relheight=0.34, anchor="n")

# 右：難易度選択
level_prompt = ctk.CTkLabel(frame_form, text="難易度を選択してね", font=font_45_b, text_color="white", fg_color="black")
level_prompt.place(relx=0.73, rely=0.47, anchor="center")
easy_button = ctk.CTkButton(frame_form, font=font_30, text="easy", fg_color="black", text_color="white", command=lambda: start_battle(EASY), width=S(110), height=S(90))
normal_button = ctk.CTkButton(frame_form, font=font_30, text="normal", fg_color="black", text_color="white", command=lambda: start_battle(NORMAL), width=S(110), height=S(90))
hard_button = ctk.CTkButton(frame_form, font=font_30, text="hard", fg_color="black", text_color="white", command=lambda: start_battle(HARD), width=S(110), height=S(90))
easy_button.place(relx=0.64, rely=0.61, anchor="center")
normal_button.place(relx=0.73, rely=0.61, anchor="center")
hard_button.place(relx=0.82, rely=0.61, anchor="center")

#攻撃ログ
label_dice=ctk.CTkLabel(
    frame_log,
    text="出目",
    fg_color="black",
    font=font_30
)

label_enemy_log=ctk.CTkTextbox(
    frame_log,
    text_color="white",
    fg_color="black",
    font=font_45_b,
    border_width=2,
    border_color="white",
    corner_radius=10
)

#アニメーションログ
label_animation_1=ctk.CTkLabel(
    frame_log,
    width=S(75),
    height=S(75),
    image=dice_dict[1],
    text=""
)

label_animation_2=ctk.CTkLabel(
    frame_log,
    width=S(75),
    height=S(75),
    image=dice_dict[1],
    text=""
)

label_animation_3=ctk.CTkLabel(
    frame_log,
    width=S(75),
    height=S(75),
    image=dice_dict[1],
    text=""
)

#プレイヤーコマンド
button_dice=ctk.CTkButton(
    frame_player,
    command=lambda:shake_dice(),
    text="ダイスをふる",
    fg_color="black",
    text_color="white",
    font=font_30
)

button_attack=ctk.CTkButton(
    frame_player,
    text="攻撃する",
    fg_color="black",
    text_color="white",
    font=font_30,
    command=lambda:attack()
)

button_special=ctk.CTkButton(
    frame_player,
    text="魔法を使う",
    fg_color="black",
    text_color="white",
    font=font_30,
    command=command_raise
)

button_special_heal=ctk.CTkButton(
    frame_player_command,
    text="回復する:消費mp 15",
    fg_color="black",
    text_color="white",
    font=font_30,
    command=lambda:special_heal()
)

button_special_up=ctk.CTkButton(
    frame_player_command,
    text="攻撃力up:消費mp 20",
    fg_color="black",
    text_color="white",
    font=font_30,
    command=special_powerup
)

button_special_back=ctk.CTkButton(
    frame_player_command,
    text="戻る",
    fg_color="black",
    text_color="white",
    font=font_30,
    command=command_raise_back
)


label_hp=ctk.CTkLabel(
    frame_player_status,
    text="HP:",
    text_color="white",
    font=font_45_b,
    width=S(200)
)

hp_status=tk.IntVar(value=200)
label_hp_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=hp_status,
    text_color="white",
    font=font_45_b,
    width=S(60)
)

label_mp=ctk.CTkLabel(
    frame_player_status,
    text="MP:",
    text_color="white",
    font=font_45_b,
    width=S(200)
)

mp_status=tk.IntVar(value=30)
label_mp_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=mp_status,
    text_color="white",
    font=font_45_b,
    width=S(60)
)

label_hp_enemy=ctk.CTkLabel(
    frame_enemy_status,
    text="残りHP:",
    text_color="white",
    font=font_45_b,
    width=S(200)
)


hp_status_enemy=tk.IntVar(value=random.randint(200,250))
label_hp_status_enemy=ctk.CTkLabel(
    frame_enemy_status,
    textvariable=hp_status_enemy,
    font=font_45_b,
    text_color="white",
    width=S(60)
)

label_count_dice=ctk.CTkLabel(
    frame_player_status,
    text="残りダイス:",
    text_color="white",
    font=font_45_b,
    width=S(200)
)


count_status=tk.IntVar(value=3)
label_count_dice_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=count_status,
    text_color="white",
    font=font_45_b,
    width=S(60)
)

label_count_turn=ctk.CTkLabel(
    frame_cureent,
    text="ターン:",
    font=font_45_b,
    width=S(120)
)


count_turn_status=tk.IntVar(value=1)
label_count_turn_status=ctk.CTkLabel(
    frame_cureent,
    textvariable=count_turn_status,
    font=font_45_b,
    width=S(30)
)

burned_status=ctk.CTkLabel(
    frame_enemy_status,
    width=S(300),
    text="じょうたい：ふつう",
    font=font_45_b,
)
#プレイヤーコマンド
button_dice.place(relx=0.1,rely=0.1,relwidth=0.8,relheight=0.25)
button_attack.place(relx=0.1,rely=0.38,relwidth=0.8,relheight=0.25)
button_special.place(relx=0.1,rely=0.70,relwidth=0.8,relheight=0.25)

frame_player_command.place(relx=0.05,rely=0.55,relwidth=0.20,relheight=0.40)
#プレイヤーコマンド（sp）
button_special_heal.place(relx=0.1,rely=0.1,relwidth=0.8,relheight=0.25)
button_special_up.place(relx=0.1,rely=0.38,relwidth=0.8,relheight=0.25)
button_special_back.place(relx=0.1,rely=0.70,relwidth=0.8,relheight=0.25)

#ログ配置
frame_log.place(relx=0.3,rely=0.7,relwidth=0.65,relheight=0.28)

label_dice.place(relx=0.025,rely=0.45,relwidth=0.3,relheight=0.3)
label_animation_1.place(relx=0.025,rely=0.1,relwidth=0.1,relheight=0.3)
label_animation_2.place(relx=0.125,rely=0.1,relwidth=0.1,relheight=0.3)
label_animation_3.place(relx=0.225,rely=0.1,relwidth=0.1,relheight=0.3)
label_enemy_log.place(relx=0.45,rely=0.05,relwidth=0.5,relheight=0.9)

frame_log.propagate(False)

#ステータス配置（比率）
label_hp.place(relx=0.03,rely=0.28,anchor="nw")
label_hp_status.place(relx=0.70,rely=0.28,anchor="nw")
label_mp.place(relx=0.03,rely=0.50,anchor="nw")
label_mp_status.place(relx=0.70,rely=0.50,anchor="nw")
label_count_dice.place(relx=0.03,rely=0.72,anchor="nw")
label_count_dice_status.place(relx=0.70,rely=0.72,anchor="nw")

label_hp_enemy.place(relx=0.08,rely=0.18,anchor="nw")
label_hp_status_enemy.place(relx=0.64,rely=0.18,anchor="nw")
burned_status.place(relx=0.08,rely=0.62,anchor="nw")

label_count_turn.place(relx=0.08,rely=0.50,anchor="nw")
label_count_turn_status.place(relx=0.37,rely=0.50,anchor="nw")


def main():
    frame_form.tkraise()
    root.mainloop()


if __name__ == "__main__":
    main()
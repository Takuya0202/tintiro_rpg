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
import pygame
import csv


# スクリプトの場所を基準にする（どのディレクトリから起動してもアセット/CSVを読めるように）
BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)


def register_font(path):
    """同梱の .ttf をこのプロセスに登録し、OSへ手動インストールしなくても
    Tk からファミリ名で使えるようにする（macOS / CoreText）。成功で True。"""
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


# 実行環境チェック: CustomTkinter は Tk 8.6 以上が必要（Tk 8.5 では表示が崩れる）
if tk.TkVersion < 8.6:
    _msg = (
        f"このゲームには Tk 8.6 以上が必要です（現在: Tk {tk.TkVersion}）。\n"
        "`brew install python-tk@3.12` で導入した Python 3.12 で実行してください。\n"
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


pygame.mixer.init()


store_list=[]

power_up=[]

burned_list=[]

dice_dict={
            1:ctk.CTkImage(light_image=Image.open("asset/img/dice1.png"),dark_image=Image.open("asset/img/dice1.png"),size=(75,75)),
            2:ctk.CTkImage(light_image=Image.open("asset/img/dice2.png"),dark_image=Image.open("asset/img/dice2.png"),size=(75,75)),
            3:ctk.CTkImage(light_image=Image.open("asset/img/dice3.png"),dark_image=Image.open("asset/img/dice3.png"),size=(75,75)),
            4:ctk.CTkImage(light_image=Image.open("asset/img/dice4.png"),dark_image=Image.open("asset/img/dice4.png"),size=(75,75)),
            5:ctk.CTkImage(light_image=Image.open("asset/img/dice5.png"),dark_image=Image.open("asset/img/dice5.png"),size=(75,75)),
            6:ctk.CTkImage(light_image=Image.open("asset/img/dice6.png"),dark_image=Image.open("asset/img/dice6.png"),size=(75,75))
        }


ctk.set_appearance_mode("dark")

ctk.set_default_color_theme("blue")

root=ctk.CTk()

#font設定
# 同梱フォントの読み込みに失敗しても落ちないよう、無ければ等幅フォントにフォールバック
FONT_FAMILY = "k8x12" if "k8x12" in font.families() else "Courier"
if FONT_FAMILY != "k8x12":
    print("警告: フォント k8x12 を読み込めませんでした。代替フォントで表示します。", file=sys.stderr)
font_30 = (FONT_FAMILY ,30)
font_70 = (FONT_FAMILY , 70)
font_45_b = (FONT_FAMILY,45,'bold')
font_50_b= (FONT_FAMILY ,50 ,"bold")

root.configure(fg_color="black")

root.title("チンチロrpg")

root.attributes("-fullscreen",True)

frame_player=ctk.CTkFrame(
    root,
    fg_color="black",
    width=300,
    height=400
)

frame_player.place(relx=0.05,rely=0.55)
frame_player.propagate(False)

frame_plyaer_border_left=tk.Canvas(frame_player,width=10,height=380,bg="white",highlightthickness=0)
frame_plyaer_border_right=tk.Canvas(frame_player,width=10,height=380,bg="white",highlightthickness=0)
frame_plyaer_border_top=tk.Canvas(frame_player,width=280,height=10,bg="white",highlightthickness=0)
frame_plyaer_border_bottom=tk.Canvas(frame_player,width=280,height=10,bg="white",highlightthickness=0)

frame_plyaer_border_left.place(x=0,y=10,anchor="nw")
frame_plyaer_border_right.place(x=290,y=10,anchor="nw")
frame_plyaer_border_top.place(x=10,y=0,anchor="nw")
frame_plyaer_border_bottom.place(x=10,y=390,anchor="nw")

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
    width=300,
    height=300
)
frame_player_status.place(relx=0.05,rely=0.05,)

frame_player_status_border_top=tk.Canvas(frame_player_status,bg="white",width=280,height=10,highlightthickness=0)
frame_player_status_border_left=tk.Canvas(frame_player_status,bg="white",width=10,height=280,highlightthickness=0)
frame_player_status_border_right=tk.Canvas(frame_player_status,bg="white",width=10,height=280,highlightthickness=0)
frame_player_status_border_bottom=tk.Canvas(frame_player_status,bg="white",width=280,height=10,highlightthickness=0)

frame_player_status_border_top.place(x=10,y=0,anchor="nw")
frame_player_status_border_right.place(x=290,y=10,anchor="nw")
frame_player_status_border_left.place(x=0,y=10,anchor="nw")
frame_player_status_border_bottom.place(x=10,y=290,anchor="nw")

frame_player_command=ctk.CTkFrame(
    root,
    fg_color="black",
    width=300,
    height=400
)

frame_plyaer_specialborder_left=tk.Canvas(frame_player_command,width=10,height=380,bg="white",highlightthickness=0)
frame_plyaer_special_border_right=tk.Canvas(frame_player_command,width=10,height=380,bg="white",highlightthickness=0)
frame_plyaer_special_border_top=tk.Canvas(frame_player_command,width=280,height=10,bg="white",highlightthickness=0)
frame_plyaer_special_border_bottom=tk.Canvas(frame_player_command,width=280,height=10,bg="white",highlightthickness=0)

frame_plyaer_specialborder_left.place(x=0,y=10,anchor="nw")
frame_plyaer_special_border_right.place(x=290,y=10,anchor="nw")
frame_plyaer_special_border_top.place(x=10,y=0,anchor="nw")
frame_plyaer_special_border_bottom.place(x=10,y=390,anchor="nw")

frame_form=tk.Frame(
    root,
    bg="black"
)
frame_form.place(relx=0,rely=0,relheight=1,relwidth=1)
frame_form.propagate(False)

frame_cureent=ctk.CTkFrame(
    root,
    fg_color="black",
    width=350,
    height=200
)

frame_cureent.place(relx=0.75,rely=0.05,)
frame_cureent.propagate(False)

frame_cureent_border_top=tk.Canvas(frame_cureent,width=330,height=10,highlightthickness=0,bg="white")
frame_cureent_border_bottom=tk.Canvas(frame_cureent,width=330,height=10,highlightthickness=0,bg="white")
frame_cureent_border_right=tk.Canvas(frame_cureent,width=10,height=180,highlightthickness=0,bg="white")
frame_cureent_border_left=tk.Canvas(frame_cureent,width=10,height=180,highlightthickness=0,bg="white")

frame_cureent_border_top.place(x=10,y=0,anchor="nw")
frame_cureent_border_bottom.place(x=10,y=190,anchor="nw")
frame_cureent_border_left.place(x=0,y=10,anchor="nw")
frame_cureent_border_right.place(x=340,y=10,anchor="nw")

frame_enemy_status=tk.Frame(
    root,
    bg="black",
    width=350,
    height=200
)
frame_enemy_status.place(relx=0.75,rely=0.35,)
frame_enemy_status.propagate(False)




def Base(x):#難易度分岐　基礎
    def stop_music():
        pygame.mixer.music.stop()

    
    def form_raise():
        name=name_entry.get()
        if name=="":
            canvas_name_entry.itemconfig(name_text,text="名前が入力されてないよ",font=font_30)
            return
        if len(name)>5:
            canvas_name_entry.itemconfig(name_text,text="名前が長すぎます")
            return
        else:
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
            label_name=ctk.CTkLabel(
                frame_player_status,
                text=f"勇者：{name}",
                font=font_50_b,
                width=260
            )
            label_name.place(x=10,y=25,anchor="nw")
            #bgm
            if x==1:
                def base_bgm():
                    pygame.mixer.music.load("asset/se/easy/bgm.mp3")
                    pygame.mixer.music.set_volume(0.3)
                    pygame.mixer.music.play(-1)
                base_bgm()
            if x==2:
                def base_bgm():
                    pygame.mixer.music.load("asset/se/normal/bgm.wav")
                    pygame.mixer.music.set_volume(0.3)
                    pygame.mixer.music.play(-1)
                base_bgm()
            if x==3:
                def base_bgm():
                    pygame.mixer.music.load("asset/se/hard/bgm.mp3")
                    pygame.mixer.music.set_volume(0.3)
                    pygame.mixer.music.play(-1)
        base_bgm()
    form_raise()

    if x==1:
        def easy_mode():
            count_status.set(5)
            hp_status.set(300)
            image_path="asset/img/easy/char.png"
            image=Image.open(image_path)
            image_resize=image.resize((680,567),Image.LANCZOS)
            ctk_image=ctk.CTkImage(light_image=image_resize,dark_image=image_resize,size=(680,567))
            label=ctk.CTkLabel(
                frame_enemy,
                text="",
                bg_color="black",
                image=ctk_image
            )
            label.place(relx=0,rely=0,relwidth=1,relheight=1)
        easy_mode()


        def shake_dice():#easy
            count=count_dice()
            if count>=0:
                global store_list
                value=animation_dice()
                a =value[0]
                b =value[1]
                c =value[2]

                dice_sum=[a,b,c]

                if a==b==c==1:
                    label_dice.configure(text=f"結果：ピンゾロ")
                    return store_list.append(random.randint(200,400))
                elif a==b==c!=1:
                    label_dice.configure(text=f"結果：ゾロ目")
                    return store_list.append(random.randint(120,160)-a**2)
                elif (a != b and b != c and a != c) and sum(dice_sum)==15:
                    label_dice.configure(text=f"結果：しごろ")
                    return store_list.append(random.randint(70,100))
                elif a==b!=c:
                    label_dice.configure(text=f"結果：{c}")
                    return store_list.append(c**2+10)
                elif b==c!=a:
                    label_dice.configure(text=f"結果：{a}")
                    return store_list.append(a**2+10)
                elif c==a!=b:
                    label_dice.configure(text=f"結果：{b}")
                    return store_list.append(b**2+10)
                elif a!=b!=c and sum(dice_sum)==6:
                    label_dice.configure(text=f"結果：ひふみ")
                    return store_list.append(0)
                else:
                    label_dice.configure(text=f"結果：目無し")
                    return store_list.append(5)
        


        def upgrade_turn():#easy
            #勝利判定(敵の行動後)
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            turn=count_turn_status.get()
            mp=mp_status.get()
            if burned_list:
                burn=random.randint(5,15)
                player-=burn
                hp_status.set(player)
                label_enemy_log.insert("0.0",f"火傷を負っている {burn}のダメージを負った\n")
                burned_list.pop(-1)
                status()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(1)
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者の勝利 {turn}ターン")
                win()
                win_form(1)
            #ターン経過
            turn=count_turn_status.get()
            turn+=1
            count_turn_status.set(turn)
            number=count_status.get()
            number=5
            count_status.set(number)
            store_list.clear()
            add_mp=random.randint(5,8)
            mp+=add_mp
            mp_status.set(mp)
            label_enemy_log.delete("1.0","end")
            label_enemy_log.insert("0.0",f"MPが{add_mp}回復した\n")
            label_animation_1.configure(image=dice_dict[1])
            label_animation_2.configure(image=dice_dict[1])
            label_animation_3.configure(image=dice_dict[1])
            label_dice.configure(text="出目")

        def enemy_attack():#easy
            paturn=random.randint(1,6)
            list=[]
            hp=hp_status.get()
            if paturn<=3:
                damage_1=random.randint(10,20)
                enemy_log=f"スライムの攻撃。{damage_1}のダメージを喰らった\n"
                attacked_music_normal()
                label_enemy_log.delete("1.0","end")
                label_enemy_log.insert("0.0",enemy_log)
                hp-=damage_1
            else:
                label_enemy_log.delete("1.0","end")
                label_enemy_log.insert("0.0","スライムの連続攻撃！\n")
                time.sleep(0.7)
                for _ in range(3):
                    damage_2=random.randint(5,15)
                    label_enemy_log.insert("0.0",f"{damage_2}のダメージを喰らった\n")
                    attacked_music_normal()
                    root.update()
                    time.sleep(1.0)
                    list.append(damage_2)
                hp-=sum(list)
            hp_status.set(hp)
            root.after(2000,upgrade_turn)

        
        def level():
            level=ctk.CTkLabel(
                frame_cureent,
                    text="難易度：かんたん",
                    font=font_50_b,
                    width=150
            )
            level.place(x=30,y=30,anchor="nw")
        level()

        def special_heal():
            mp=mp_status.get()
            hp=hp_status.get()
            if mp>=15:
                heal_music()
                mp-=15
                heal=random.randint(50,120)
                if hp+heal<=200:
                    hp+=heal
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが{heal}回復した\n")
                else:
                    hp=300
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが満タンになった\n")
                hp_status.set(hp)
                mp_status.set(mp)
                root.after(2000,enemy_attack)

        def attack():#easy
            global store_list
            name=name_entry.get()
            turn=count_turn_status.get()
            try:
                if len(power_up)>=1:
                    power_up.pop(-1)
                    damage=store_list[-1]*2
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
                else:
                    damage=store_list[-1]
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
            except IndexError:
                messagebox.showerror("","ダイスがセットされてないよ！")
                return
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(1)
                return
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者{name}の勝利　{turn}ターン")
                win()
                win_form(1)
                return
            root.after(2000,enemy_attack)
    elif x==2:
        def normal_mode():
            image_path="asset/img/normal/char.png"
            image=Image.open(image_path)
            image_resize=image.resize((680,567),Image.LANCZOS)
            ctk_image=ctk.CTkImage(light_image=image_resize,dark_image=image_resize,size=(680,567))
            label=ctk.CTkLabel(
                frame_enemy,
                text="",
                bg_color="black",
                image=ctk_image
            )
            label.place(relx=0,rely=0,relwidth=1,relheight=1)
            hp_status_enemy.set(random.randint(280,350))
        normal_mode()

        def shake_dice():#normal
            count=count_dice()
            if count>=0:
                global store_list
                value=animation_dice()
                a =value[0]
                b =value[1]
                c =value[2]

                dice_sum=[a,b,c]
                
                if a==b==c==1:
                    label_dice.configure(text=f"結果：ピンゾロ")
                    return store_list.append(random.randint(200,400))
                elif a==b==c!=1:
                    label_dice.configure(text=f"結果：ゾロ目")
                    return store_list.append(random.randint(150,200)-a**2)
                elif (a != b and b != c and a != c) and sum(dice_sum)==15:
                    label_dice.configure(text=f"結果：しごろ")
                    return store_list.append(random.randint(70,100))
                elif a==b!=c:
                    label_dice.configure(text=f"結果：{c}")
                    return store_list.append(c**2+10)
                elif b==c!=a:
                    label_dice.configure(text=f"結果：{a}")
                    return store_list.append(a**2+10)
                elif c==a!=b:
                    label_dice.configure(text=f"結果：{b}")
                    return store_list.append(b**2+10)
                elif a!=b!=c and sum(dice_sum)==6:
                    label_dice.configure(text=f"結果：ひふみ")
                    return store_list.append(0)
                else:
                    label_dice.configure(text=f"結果：目無し")
                    return store_list.append(5)
            return shake_dice
        
        def upgrade_turn():#normal
            #勝利判定
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            turn=count_turn_status.get()
            mp=mp_status.get()
            if burned_list:
                burn=random.randint(5,15)
                player-=burn
                hp_status.set(player)
                label_enemy_log.insert("0.0",f"火傷を負っている　{burn}のダメージを負った\n")
                burned_list.pop(-1)
                status()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(2)
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者の勝利　{turn}ターン")
                win()
                win_form(2)
            #ターン経過
            turn=count_turn_status.get()
            turn+=1
            count_turn_status.set(turn)
            number=count_status.get()
            number=3
            count_status.set(number)
            store_list.clear()
            add_mp=random.randint(5,8)
            mp+=add_mp
            mp_status.set(mp)
            label_enemy_log.delete("1.0","end")
            label_enemy_log.insert("0.0",f"MPが{add_mp}回復した\n")
            label_animation_1.configure(image=dice_dict[1])
            label_animation_2.configure(image=dice_dict[1])
            label_animation_3.configure(image=dice_dict[1])
            label_dice.configure(text="出目")


        def enemy_attack():#normal
            list=[]
            hp=hp_status.get()
            a=random.randint(1,2)
            for _ in range(a):
                paturn=random.randint(1,6)
                if paturn<=3:
                    damage_1=random.randint(20,35)
                    enemy_log=f"ゴーレム攻撃。{damage_1}のダメージを喰らった\n"
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",enemy_log)
                    attacked_music_normal()
                    hp-=damage_1
                elif paturn==4 or paturn==5:
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0","ゴーレムの連続攻撃！\n")
                    time.sleep(0.7)
                    for _ in range(3):
                        damage_2=random.randint(10,15)#修正
                        label_enemy_log.insert("0.0",f"{damage_2}のダメージを喰らった\n")
                        attacked_music_normal()
                        root.update()
                        time.sleep(1.0)
                        list.append(damage_2)
                    hp-=sum(list)
                else:
                    damage_3=random.randint(40,60)
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",f"ゴーレムの呪文攻撃！{damage_3}のダメージを喰らった\n")
                    enemy_masic()
                    burned(2)
                    hp-=damage_3
                if a==2:
                    root.update()
                    time.sleep(2.0) 
            hp_status.set(hp)
            root.after(2000,upgrade_turn)


        def level():
            level=ctk.CTkLabel(
                frame_cureent,
                    text="難易度：ふつう",
                    text_color="white",
                    font=font_50_b,
                    width=150
            )
            level.place(x=30,y=30,anchor="nw")
        level()

        def special_heal():
            mp=mp_status.get()
            hp=hp_status.get()
            if mp>=15:
                heal_music()
                mp-=15
                heal=random.randint(50,120)
                if hp+heal<=200:
                    hp+=heal
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが{heal}回復した\n")
                else:
                    hp=200
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが満タンになった\n")
                hp_status.set(hp)
                mp_status.set(mp)
                root.after(2000,enemy_attack)
                
        def attack():#normal
            global store_list
            name=name_entry.get()
            turn=count_turn_status.get()
            try:
                if len(power_up)>=1:
                    power_up.pop(-1)
                    damage=store_list[-1]*2
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
                else:
                    damage=store_list[-1]
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
            except IndexError:
                messagebox.showerror("","ダイスがセットされてないよ！")
                return
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(2)
                return
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者{name}の勝利　{turn}ターン")
                win()
                win_form(2)
                return
            root.after(2000,enemy_attack)
    else:
        def hard_mode():
            image_path="asset/img/hard/char.png"
            image=Image.open(image_path)
            image_resize=image.resize((680,567),Image.LANCZOS)
            ctk_image=ctk.CTkImage(light_image=image_resize,dark_image=image_resize,size=(680,567))
            label=ctk.CTkLabel(
                frame_enemy,
                text="",
                bg_color="black",
                image=ctk_image
            )
            label.place(relx=0,rely=0,relwidth=1,relheight=1)
            hp_status_enemy.set(500)
        hard_mode()

        def shake_dice():#normal,hard
            count=count_dice()
            if count>=0:
                global store_list
                value=animation_dice()
                a =value[0]
                b =value[1]
                c =value[2]

                dice_sum=[a,b,c]

                if a==b==c==1:
                    label_dice.configure(text=f"結果：ピンゾロ")
                    return store_list.append(random.randint(200,400))
                elif a==b==c!=1:
                    label_dice.configure(text=f"結果：ゾロ目")
                    return store_list.append(random.randint(150,200)-a**2)
                elif (a != b and b != c and a != c) and sum(dice_sum)==15:
                    label_dice.configure(text=f"結果：しごろ")
                    return store_list.append(random.randint(70,100))
                elif a==b!=c:
                    label_dice.configure(text=f"結果：{c}")
                    return store_list.append(c**2+10)
                elif b==c!=a:
                    label_dice.configure(text=f"結果：{a}")
                    return store_list.append(a**2+10)
                elif c==a!=b:
                    label_dice.configure(text=f"結果：{b}")
                    return store_list.append(b**2+10)
                elif a!=b!=c and sum(dice_sum)==6:
                    label_dice.configure(text=f"結果：ひふみ")
                    return store_list.append(0)
                else:
                    label_dice.configure(text=f"結果：目無し")
                    return store_list.append(5)
            return shake_dice
        
        def upgrade_turn():#hard
            #勝利判定
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            turn=count_turn_status.get()
            mp=mp_status.get()
            label_enemy_log.delete("1.0","end")
            if burned_list:
                burn=random.randint(5,15)
                player-=burn
                hp_status.set(player)
                label_enemy_log.insert("0.0",f"火傷を負っている　{burn}のダメージを負った\n")
                burned_list.pop(-1)
                status()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(3)
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者の勝利　{turn}ターン")
                win()
                win_form(3)
            #ターン経過
            turn=count_turn_status.get()
            turn+=1
            count_turn_status.set(turn)
            number=count_status.get()
            number=3
            count_status.set(number)
            store_list.clear()
            add_mp=random.randint(5,8)
            mp+=add_mp
            mp_status.set(mp)
            label_enemy_log.insert("0.0",f"MPが{add_mp}回復した\n")
            label_animation_1.configure(image=dice_dict[1])
            label_animation_2.configure(image=dice_dict[1])
            label_animation_3.configure(image=dice_dict[1])
            label_dice.configure(text="出目")


        def enemy_attack():#hard
            list=[]
            hp=hp_status.get()
            a=random.randint(1,2)
            for i in range(a):
                paturn=random.randint(1,10)
                if paturn<=4:
                    damage_1=random.randint(10,30)
                    enemy_log=f"竜の王の攻撃。{damage_1}のダメージを喰らった\n"
                    attacked_music_normal()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",enemy_log)
                    hp-=damage_1
                elif paturn==5 or paturn==6:
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0","竜の王の連続攻撃！\n")
                    for _ in range(3):
                        damage_2=random.randint(10,15)
                        label_enemy_log.insert("0.0",f"{damage_2}のダメージを喰らった\n")
                        attacked_music_normal()
                        root.update()
                        time.sleep(1.0)
                        list.append(damage_2)
                    hp-=sum(list)
                elif paturn<=9:
                    damage_3=random.randint(20,30)
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",f"竜の王が紅蓮の炎を放った{damage_3}のダメージを喰らった\n火傷を負った\n")
                    burn()
                    burned(random.randint(2,3))
                    hp-=damage_3
                else:
                    damage_4=random.randint(70,100)#修正
                    hp-=damage_4
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",f"竜の王による呪文攻撃\n{damage_4}のダメージを喰らった")
                    enemy_masic()
                if a==2:
                    root.update()
                    time.sleep(2.0) 
            hp_status.set(hp)
            root.after(2000,upgrade_turn)


        def level():
            level=ctk.CTkLabel(
                frame_cureent,
                    text="難易度：むずかしい",
                    text_color="white",
                    font=font_50_b,
                    width=150
            )
            level.place(x=30,y=30,anchor="nw")
        level()

        def special_heal():
            mp=mp_status.get()
            hp=hp_status.get()
            if mp>=15:
                heal_music()
                mp-=15
                heal=random.randint(50,120)
                if hp+heal<=200:
                    hp+=heal
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが{heal}回復した\n")
                else:
                    hp=200
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"HPが満タンになった\n")
                hp_status.set(hp)
                mp_status.set(mp)
                root.after(2000,enemy_attack)
        
        def attack():#hard
            global store_list
            name=name_entry.get()
            turn=count_turn_status.get()
            try:
                if len(power_up)>=1:
                    power_up.pop(-1)
                    damage=store_list[-1]*2
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
                else:
                    damage=store_list[-1]
                    if damage==0:
                        miss()
                        label_enemy_log.delete("1.0","end")
                        label_enemy_log.insert("0.0",text="攻撃が当たらなかった！")
                    elif damage<=50:
                        attack_music_normal()
                    else:
                        attack_music_high()
                    label_enemy_log.delete("1.0","end")
                    label_enemy_log.insert("0.0",text=f"{name}は敵に{damage}ダメージ与えた！")
                    current_hp=hp_status_enemy.get()
                    update_hp=current_hp-damage
                    hp_status_enemy.set(value=update_hp)
            except IndexError:
                messagebox.showerror("","ダイスがセットされてないよ！")
                return
            player=hp_status.get()
            enemy=hp_status_enemy.get()
            if player<=0:
                messagebox.showinfo("","残念！敵の勝利")
                lose()
                lose_form(3)
                return
            elif enemy<=0:
                messagebox.showinfo("",f"おめでとう！勇者{name}の勝利　{turn}ターン")
                win()
                win_form(3)
                return
            root.after(2000,enemy_attack)
    globals()["shake_dice"]=shake_dice
    globals()["upgrade_turn"]=upgrade_turn
    globals()["enemy_attack"]=enemy_attack
    globals()["special_heal"]=special_heal
    globals()["stop_music"]=stop_music
    globals()["attack"]=attack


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




def attack_music_normal():
    music=pygame.mixer.Sound("asset/se/attack_normal.mp3")
    music.play()

def attack_music_high():
    music=pygame.mixer.Sound("asset/se/attack_high.mp3")
    music.play()

def attacked_music_normal():
    music=pygame.mixer.Sound("asset/se/attacked_normal_1.wav")
    music.play()
    time.sleep(0.25)
    music=pygame.mixer.Sound("asset/se/attacked_normal_2.mp3")
    music.play()

def attacked_music_high():
    music=pygame.mixer.Sound("asset/se/attacked_high.mp3")
    music.play()

def heal_music():
    music=pygame.mixer.Sound("asset/se/heal.wav")
    music.play()


def powerup_music():
    music=pygame.mixer.Sound("asset/se/powerUp.wav")
    music.play()

def burn():
    music=pygame.mixer.Sound("asset/se/burn.mp3")
    music.play()

def win():
    music=pygame.mixer.Sound("asset/se/win.wav")
    music.play()

def lose():
    music=pygame.mixer.Sound("asset/se/lose.wav")
    music.play()

def miss():
    music=pygame.mixer.Sound("asset/se/miss.wav")
    music.play()

def masic():
    music=pygame.mixer.Sound("asset/se/heal.wav")
    music.play()

def enemy_masic():
    music=pygame.mixer.Sound("asset/se/heal.wav")
    music.play()
    time.sleep(0.25)
    music=pygame.mixer.Sound("asset/se/attacked_normal_2.mp3")
    music.play()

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
    stop_music()
    rank_int=0
    credit=tk.Canvas(win_frame,width=2000,height=500,bg="black",highlightthickness=0)
    credit.place(relx=0.05,rely=0.52)
    credit.create_text(100,30,anchor="nw",text="クレジット",font=font_45_b,fill="white")
    credit.create_text(0,130,anchor="nw",text="プログラム：下園",font=font_45_b,fill="white")
    credit.create_text(0,230,anchor="nw",text="イラスト：弓削",font=font_45_b,fill="white")
    credit.create_text(0,330,anchor="nw",text="bgm,se:ニコニ・コモンズ",font=font_45_b,fill="white")
    credit.create_text(650,30,anchor="nw",text="制作した感想",font=font_45_b,fill="white")
    credit.create_text(500,130,anchor="nw",text="初めてのゲーム制作でしたが、なんとかゲームの形に持っていけました。\nレトロなrpgに似せたuiを頑張りました!次回はもっと可読性が高く、クオリティの高いゲームを作ってみたい、、プログラムーー下園",font=font_30,fill="white",width=800,)
    credit.create_text(500,230,anchor="nw",text="ハードモードのイラストは2万ピクセルにも及ぶ大変なイラストでしたが等身大パネルの発注が間に合わなかった事が非常に残念でした\nイラストーー弓削",font=font_30,fill="white",width=500)

    if x==1:#easymodeの勝利画面
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/easy.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            add_data={"名前":name,"turn":turn}
            dict.append(add_data)
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                if add_data["turn"]==x["turn"]:
                    user_rank=len(sort_dict)-rank_int
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位　勇者：{x['名前']}　クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリアおめでとう！\n勇者{name}は歴代勇者ランキング{user_rank}位です　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"勇者 {name}   クリアターン{turn}",font=font_30)
        message_label_2.place(relx=0.15,rely=0.45,relheight=0.05,relwidth=0.7)
        with open("db/easy.csv","w") as save:
            fieldname=["名前","turn"]
            writer=csv.DictWriter(save,fieldnames=fieldname)
            writer.writeheader()
            writer.writerows(sort_dict)
    if x==2:#normal
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30,width=500)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/normal.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            add_data={"名前":name,"turn":turn}
            dict.append(add_data)
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                if add_data["turn"]==x["turn"]:
                    user_rank=len(sort_dict)-rank_int
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位　勇者：{x['名前']}　クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリアおめでとう！\n勇者{name}は歴代勇者ランキング{user_rank}位です　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"勇者 {name}   クリアターン{turn}",font=font_30)
        message_label_2.place(relx=0.15,rely=0.45,relheight=0.05,relwidth=0.7)
        with open("db/normal.csv","w") as save:
            fieldname=["名前","turn"]
            writer=csv.DictWriter(save,fieldnames=fieldname)
            writer.writeheader()
            writer.writerows(sort_dict)
    if x==3:#hard
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30,width=500)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/hard.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            add_data={"名前":name,"turn":turn}
            dict.append(add_data)
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                if add_data["turn"]==x["turn"]:
                    user_rank=len(sort_dict)-rank_int
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位　勇者：{x['名前']}　クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリアおめでとう！\n勇者{name}は歴代勇者ランキング{user_rank}位です　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"勇者 {name}   クリアターン{turn}",font=font_30)
        message_label_2.place(relx=0.15,rely=0.45,relheight=0.05,relwidth=0.7)
        with open("db/hard.csv","w") as save:
            fieldname=["名前","turn"]
            writer=csv.DictWriter(save,fieldnames=fieldname)
            writer.writeheader()
            writer.writerows(sort_dict)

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
    stop_music()
    rank_int=0
    credit=tk.Canvas(win_frame,width=2000,height=500,bg="black",highlightthickness=0)
    credit.place(relx=0.05,rely=0.52)
    credit.create_text(100,30,anchor="nw",text="クレジット",font=font_45_b,fill="white")
    credit.create_text(0,130,anchor="nw",text="プログラム：下園",font=font_45_b,fill="white")
    credit.create_text(0,230,anchor="nw",text="イラスト：弓削",font=font_45_b,fill="white")
    credit.create_text(0,330,anchor="nw",text="bgm,se:ニコニ・コモンズ",font=font_45_b,fill="white")
    credit.create_text(650,30,anchor="nw",text="制作した感想",font=font_45_b,fill="white")
    credit.create_text(500,130,anchor="nw",text="初めてのゲーム制作でしたが、なんとかゲームの形に持っていけました。\nレトロなrpgに似せたuiを頑張りました!次回はもっと可読性が高く、クオリティの高いゲームを作ってみたい、、プログラムーー下園",font=font_30,fill="white",width=800,)
    credit.create_text(500,230,anchor="nw",text="ハードモードのイラストは2万ピクセルにも及ぶ大変なイラストでしたが等身大パネルの発注が間に合わなかった事が非常に残念でした\nイラストーー弓削",font=font_30,fill="white",width=500)
    if x==1:#easymode_lose
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30,width=500)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/easy.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位 勇者：{x['名前']} クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリア失敗。。。勇者{name}は{turn}ターン耐え切った\n　　　ランキング　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"攻略ヒント・・・このゲームではダイスを振った後に役が揃わなくても攻撃力upや回復はできるため、ヒフミや役なしの時は魔法を使いましょう\nまた、ピンゾロやゾロ目は非常に攻撃を高く設定しているため、役が揃っても振りに行くのも一つの手です！",font=font_30)
        message_label_2.place(relx=0.05,rely=0.45,relheight=0.07,relwidth=0.9)
    if x==2:#normal
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30,width=500)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/normal.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位　勇者：{x['名前']}　クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリア失敗。。。勇者{name}は{turn}ターン耐え切った\n　　　ランキング　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"攻略ヒント・・・このゲームではダイスを振った後に役が揃わなくても攻撃力upや回復はできるため、ヒフミや役なしの時は魔法を使いましょう\nまた、ピンゾロやゾロ目は非常に攻撃を高く設定しているため、役が揃っても振りに行くのも一つの手です！",font=font_30)
        message_label_2.place(relx=0.05,rely=0.45,relheight=0.07,relwidth=0.9)
    if x==3:#hard
        ranking_text=ctk.CTkTextbox(win_frame,text_color="white",fg_color="black",font=font_30,width=500)
        ranking_text.place(relx=0.1,rely=0.1,relheight=0.3,relwidth=0.8)
        with open("db/hard.csv","r") as rank:
            dict=list(csv.DictReader(rank))
            sort_dict=sorted(dict,key=lambda x:int(x["turn"]),reverse=True)
            for x in sort_dict:
                users_rank=len(sort_dict)-rank_int
                ranking_text.insert("0.0",f"ランキング：{users_rank}位　勇者：{x['名前']}　クリアしたターン：{x['turn']}\n")
                rank_int+=1
        message_label_1=ctk.CTkLabel(win_frame,text=f"クリア失敗。。。勇者{name}は{turn}ターン耐え切った\n　　　ランキング　　　",font=font_30)
        message_label_1.place(relx=0.15,rely=0.03,relwidth=0.7,relheight=0.07)
        message_label_2=ctk.CTkLabel(win_frame,text=f"攻略ヒント・・・このゲームではダイスを振った後に役が揃わなくても攻撃力upや回復はできるため、ヒフミや役なしの時は魔法を使いましょう\nまた、ピンゾロやゾロ目は非常に攻撃を高く設定しているため、役が揃っても振りに行くのも一つの手です！",font=font_30)
        message_label_2.place(relx=0.05,rely=0.45,relheight=0.07,relwidth=0.9)

#タイトル
canvas_title=tk.Canvas(frame_form,bg="black",width=800,height=250,highlightthickness=0)
canvas_title.place(relx=0.23,rely=0.1)

title_img=Image.open("asset/img/dice_logo.png")
title_img=title_img.resize((150,150),Image.LANCZOS)
title_photo=ImageTk.PhotoImage(title_img)

canvas_title.create_image(0,75,image=title_photo,anchor="nw")
canvas_title.create_text(180,85,text="チンチロRPG",fill="white",font=font.Font(family=FONT_FAMILY , size= 120 , weight="bold"),width=500,anchor="nw")
canvas_title.create_image(650,75,image=title_photo,anchor="nw")
#entry
canvas_name_entry=tk.Canvas(frame_form,bg="black",width=500,height=100,highlightthickness=0)
image_for_name_entry=title_img.resize((100,100),Image.LANCZOS)
photo_for_name_entry=ImageTk.PhotoImage(image_for_name_entry)
canvas_name_entry.place(relx=0.1,rely=0.5)
#text&img
canvas_name_entry.create_image(0,0,image=photo_for_name_entry,anchor="nw")
name_text=canvas_name_entry.create_text(130,25,width=300,font=font_45_b,text="名前を入力してね",fill="white",anchor="nw")
canvas_name_entry.create_image(400,0,image=photo_for_name_entry,anchor="nw")

name_entry=ctk.CTkEntry(frame_form,placeholder_text="ざえもん(4文字まで)",border_width=2,corner_radius=10,border_color="grey",width=300,height=75)
name_entry.place(relx=0.155,rely=0.71)

#仕切り
canvas_partition=tk.Canvas(frame_form,width=10,height=300,highlightthickness=0)
canvas_partition.create_rectangle(0,0,10,500,fill="white")
canvas_partition.place(relx=0.5,rely=0.5)

#button
canvas_level=tk.Canvas(frame_form,bg="black",width=500,height=100,highlightthickness=0)
canvas_level.place(relx=0.6,rely=0.5)

canvas_level.create_image(0,0,image=photo_for_name_entry,anchor="nw")

canvas_level.create_text(110,25,width=330,font=font_45_b,text="難易度を選択してね",anchor="nw",fill="white")

canvas_level.create_image(400,0,image=photo_for_name_entry,anchor="nw")
easy_button=ctk.CTkButton(
    frame_form,
    font=font_30,
    text="easy",
    fg_color="black",
    text_color="white",
    command=lambda:Base(1),
    width=100,height=100
)

normal_button=ctk.CTkButton(
    frame_form,
    font=font_30,
    text="normal",
    fg_color="black",
    text_color="white",
    command=lambda:Base(2),
    width=100,height=100
)

hard_button=ctk.CTkButton(
    frame_form,
    font=font_30,
    text="hard",
    fg_color="black",
    text_color="white",
    command=lambda:Base(3),
    width=100,height=100
)

easy_button.place(relx=0.62,rely=0.7)
normal_button.place(relx=0.74,rely=0.7)
hard_button.place(relx=0.86,rely=0.7)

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
    width=75,
    height=75,
    image=dice_dict[1],
    text=""
)

label_animation_2=ctk.CTkLabel(
    frame_log,
    width=75,
    height=75,
    image=dice_dict[1],
    text=""
)

label_animation_3=ctk.CTkLabel(
    frame_log,
    width=75,
    height=75,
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
    width=200
)

hp_status=tk.IntVar(value=200)
label_hp_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=hp_status,
    text_color="white",
    font=font_45_b,
    width=60
)

label_mp=ctk.CTkLabel(
    frame_player_status,
    text="MP:",
    text_color="white",
    font=font_45_b,
    width=200
)

mp_status=tk.IntVar(value=30)
label_mp_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=mp_status,
    text_color="white",
    font=font_45_b,
    width=60
)

label_hp_enemy=ctk.CTkLabel(
    frame_enemy_status,
    text="残りHP:",
    text_color="white",
    font=font_45_b,
    width=200
)


hp_status_enemy=tk.IntVar(value=random.randint(200,250))
label_hp_status_enemy=ctk.CTkLabel(
    frame_enemy_status,
    textvariable=hp_status_enemy,
    font=font_45_b,
    text_color="white",
    width=60
)

label_count_dice=ctk.CTkLabel(
    frame_player_status,
    text="残りダイス:",
    text_color="white",
    font=font_45_b,
    width=200
)


count_status=tk.IntVar(value=3)
label_count_dice_status=ctk.CTkLabel(
    frame_player_status,
    textvariable=count_status,
    text_color="white",
    font=font_45_b,
    width=60
)

label_count_turn=ctk.CTkLabel(
    frame_cureent,
    text="ターン:",
    font=font_45_b,
    width=120
)


count_turn_status=tk.IntVar(value=1)
label_count_turn_status=ctk.CTkLabel(
    frame_cureent,
    textvariable=count_turn_status,
    font=font_45_b,
    width=30
)

burned_status=ctk.CTkLabel(
    frame_enemy_status,
    width=300,
    text="じょうたい：ふつう",
    font=font_45_b,
)
#プレイヤーコマンド
button_dice.place(relx=0.1,rely=0.1,relwidth=0.8,relheight=0.25)
button_attack.place(relx=0.1,rely=0.38,relwidth=0.8,relheight=0.25)
button_special.place(relx=0.1,rely=0.70,relwidth=0.8,relheight=0.25)

frame_player_command.place(relx=0.05,rely=0.55,)
frame_player_command.propagate(False)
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

#ステータス配置
label_hp.place(x=10,y=80,anchor="nw")
label_hp_status.place(x=210,y=80,anchor="nw")
label_mp.place(x=10,y=150,anchor="nw")
label_mp_status.place(x=210,y=150,anchor="nw")
label_count_dice.place(x=10,y=220,anchor="nw")
label_count_dice_status.place(x=210,y=220,anchor="nw")

label_hp_enemy.place(x=30,y=30)
label_hp_status_enemy.place(x=230,y=30)
burned_status.place(x=30,y=130)

label_count_turn.place(x=30,y=100,anchor="nw")
label_count_turn_status.place(x=130,y=100,anchor="nw")


frame_form.tkraise()

root.mainloop()
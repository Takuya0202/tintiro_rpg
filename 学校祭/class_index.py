import random
import tkinter as tk
import customtkinter as ctk
from PIL import Image,ImageTk
import time
from tkinter import messagebox
import pygame
import csv
import threading

pygame.mixer.init()

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class app(ctk.CTk):
    def __init__(self):
        super().__init__()

        #ウィンドウ
        self.title("チンチロRPG")
        self.attributes("-fullscreen",True)
        
        #データを保存するためのリスト
        self.store_for_dice_list=[]

        self.store_for_powerup_list=[]

        self.store_for_burned_list=[]
        #標準フォント
        self.font=("k8x12",30)
        #基礎ステ
        self.hp=200
        self.mp=30
        self.dice=3
        self.turn=1
        #dice
        self.dice_dict={
            1:ctk.CTkImage(light_image=Image.open("dice1.png"),dark_image=Image.open("dice1.png"),size=(75,75)),
            2:ctk.CTkImage(light_image=Image.open("dice2.png"),dark_image=Image.open("dice2.png"),size=(75,75)),
            3:ctk.CTkImage(light_image=Image.open("dice3.png"),dark_image=Image.open("dice3.png"),size=(75,75)),
            4:ctk.CTkImage(light_image=Image.open("dice4.png"),dark_image=Image.open("dice4.png"),size=(75,75)),
            5:ctk.CTkImage(light_image=Image.open("dice5.png"),dark_image=Image.open("dice5.png"),size=(75,75)),
            6:ctk.CTkImage(light_image=Image.open("dice6.png"),dark_image=Image.open("dice6.png"),size=(75,75))
        }
        self.create_form()


    #form画面
    def create_form(self):
        #フレームを設定
        self.frame_form=tk.Frame(self,bg="black")
        self.frame_form.place(relheight=1,relwidth=1,relx=0,rely=0)

        #フォーム画面のタイトルを作成,左側アイコン
        self.canvas_title=tk.Canvas(self.frame_form,bg="black",width=800,height=250,highlightthickness=0)
        self.canvas_title.place(relx=0.2,rely=0.1)
        self.image=Image.open("dice_03.png")
        self.image=self.image.resize((150,150),Image.LANCZOS)
        self.photo=ImageTk.PhotoImage(self.image)
        self.canvas_title.create_image(0,75,image=self.photo,anchor="nw")

        #文字
        self.font_title=("k8x12",120,"bold")
        self.canvas_title.create_text(180,85,text="チンチロRPG",fill="white",font=self.font_title,width=500,anchor="nw")
        #右側アイコnn
        self.canvas_title.create_image(650,75,image=self.photo,anchor="nw")
        #名前入力
        self.canvas_name_entry=tk.Canvas(self.frame_form,bg="black",width=500,height=100,highlightthickness=0)
        self.image_for_name_entry=self.image.resize((100,100),Image.LANCZOS)
        self.photo_for_name_entry=ImageTk.PhotoImage(self.image_for_name_entry)
        self.canvas_name_entry.place(relx=0.1,rely=0.5)
        self.canvas_name_entry.create_image(0,0,image=self.photo_for_name_entry,anchor="nw")

        self.font_name_level=("k8x12",45,"bold")
        self.canvas_name_entry.create_text(130,25,width=300,font=self.font_name_level,text="名前を入力してね",fill="white",anchor="nw")

        self.canvas_name_entry.create_image(400,0,image=self.photo_for_name_entry,anchor="nw")

        self.entry_name=ctk.CTkEntry(self.frame_form,placeholder_text="ざえもん(4文字まで)",border_width=2,corner_radius=10,border_color="grey",width=300,height=75)
        self.entry_name.place(relx=0.155,rely=0.68)

        #仕切り
        self.canvas_partition=tk.Canvas(self.frame_form,width=10,height=300,highlightthickness=0)
        self.canvas_partition.create_rectangle(0,0,10,500,fill="white")
        self.canvas_partition.place(relx=0.5,rely=0.5)

        #難易度(image画像はname欄と同じ画像)
        self.canvas_level=tk.Canvas(self.frame_form,bg="black",width=500,height=100,highlightthickness=0)
        self.canvas_level.place(relx=0.6,rely=0.5)

        self.canvas_level.create_image(0,0,image=self.photo_for_name_entry,anchor="nw")

        self.canvas_level.create_text(110,25,width=300,font=self.font_name_level,text="難易度を選択してね",anchor="nw",fill="white")

        self.canvas_level.create_image(400,0,image=self.photo_for_name_entry,anchor="nw")

        self.easy_button=ctk.CTkButton(self.frame_form,font=self.font,text="easy",fg_color="black",width=100,height=100,command=self.delete_form)
        self.normal_button=ctk.CTkButton(self.frame_form,font=self.font,text="normal",fg_color="black",width=100,height=100)
        self.hard_button=ctk.CTkButton(self.frame_form,font=self.font,text="hard",fg_color="black",width=100,height=100)
        self.easy_button.place(relx=0.62,rely=0.7)
        self.normal_button.place(relx=0.74,rely=0.7)
        self.hard_button.place(relx=0.86,rely=0.7)

    def delete_form(self):
        for widget in self.frame_form.winfo_children():
            widget.forget()
        self.frame_clean=tk.Frame(self,bg="black")#黒背景
        self.frame_clean.place(relheight=1,relwidth=1)
        #nameがgetされているか確認

        self.create_battle()

    def create_battle(self):
        #ステータス画面,フレーム
        self.frame_status=ctk.CTkFrame(self,fg_color="black",width=300,height=300)
        self.frame_status.place(relx=0.05,rely=0.05)
        self.border_vertical_1=tk.Canvas(self.frame_status,bg="white",width=10,height=280,highlightthickness=0)
        self.border_vertical_2=tk.Canvas(self.frame_status,bg="white",width=10,height=280,highlightthickness=0)
        self.border_vertical_1.place(x=0,y=10,anchor="nw")
        self.border_vertical_2.place(x=290,y=10,anchor="nw")
        self.border_beside_1=tk.Canvas(self.frame_status,bg="white",width=280,height=10,highlightthickness=0)
        self.border_beside_2=tk.Canvas(self.frame_status,bg="white",width=280,height=10,highlightthickness=0)
        self.border_beside_1.place(x=10,y=0,anchor="nw")
        self.border_beside_2.place(x=10,y=290)
        #canvas生成
        self.canvas_status=tk.Canvas(self.frame_status,width=280,height=280,bg="black",highlightthickness=0,)
        self.canvas_status.place(x=10,y=10,anchor="nw")
        #name,hp,mp,dice
        self.font_status=("k8x12",50,"bold")
        self.name_entry=self.entry_name.get()
        self.name=self.canvas_status.create_text(30,20,anchor="nw",text=f"勇者:{self.name_entry}",font=self.font_status,fill="white",width=350)
        self.hp_str=self.canvas_status.create_text(30,110,anchor="nw",text=f"HP  {self.hp}",width=350,fill="white",font=self.font_status)
        self.mp_str=self.canvas_status.create_text(30,200,anchor="nw",text=f"MP  {self.mp}",width=350,fill="white",font=self.font_status)
        #コマンド入力画面,フレーム
        self.frame_player_commnad=tk.Frame(self,bg="black",width=300,height=400)
        self.frame_player_commnad.place(relx=0.05,rely=0.5)
        self.border_shake_bartical_up=tk.Canvas(self.frame_player_commnad,bg="white",highlightthickness=0,width=10,height=380)
        self.border_shake_bartical_down=tk.Canvas(self.frame_player_commnad,bg="white",highlightthickness=0,width=10,height=380)
        self.border_shake_bartical_up.place(x=0,y=10,anchor="nw")
        self.border_shake_bartical_down.place(x=290,y=10,anchor="nw")
        self.border_shake_beside_up=tk.Canvas(self.frame_player_commnad,bg="white",highlightthickness=0,width=280,height=10)
        self.border_shake_beside_down=tk.Canvas(self.frame_player_commnad,bg="white",highlightthickness=0,width=280,height=10)
        self.border_shake_beside_up.place(x=10,y=0,anchor="nw")
        self.border_shake_beside_down.place(x=10,y=390)
        #button
        self.shake_button=ctk.CTkButton(self.frame_player_commnad,width=260,height=80,text="ダイスを振る",text_color="white",font=self.font,fg_color="black",command=self.shake_dice)
        self.shake_button.place(x=20,y=20,anchor="nw")
        self.dice_str=ctk.CTkLabel(self.frame_player_commnad,text=f"残りダイス{self.dice}",font=self.font,text_color="white",width=260,height=80,justify="center")
        self.dice_str.place(x=20,y=110,anchor="nw")
        self.attack_button=ctk.CTkButton(self.frame_player_commnad,width=260,height=80,text="攻撃する",text_color="white",font=self.font,fg_color="black")
        self.attack_button.place(x=20,y=200,anchor="nw")
        self.select_button=ctk.CTkButton(self.frame_player_commnad,width=260,height=80,text="魔法",text_color="white",font=self.font,fg_color="black")
        self.select_button.place(x=20,y=290)
        #log
        self.frame_log=tk.Frame(self,width=600,height=300,bg="black")
        self.frame_log.place(relx=0.3,rely=0.6)
        self.border_log_vartical_up=tk.Canvas(self.frame_log,bg="white",highlightthickness=0,width=10,height=280)
        self.border_log_vartical_down=tk.Canvas(self.frame_log,bg="white",highlightthickness=0,width=10,height=280)
        self.border_log_vartical_up.place(x=0,y=10,anchor="nw")
        self.border_log_vartical_down.place(x=590,y=10,anchor="nw")
        self.border_log_beside_up=tk.Canvas(self.frame_log,bg="white",highlightthickness=0,width=580,height=10)
        self.border_log_beside_down=tk.Canvas(self.frame_log,bg="white",highlightthickness=0,width=580,height=10)
        self.border_log_beside_up.place(x=10,y=0,anchor="nw")
        self.border_log_beside_down.place(x=10,y=290,anchor="nw")
        self.dice_1=ctk.CTkLabel(self.frame_log,width=75,height=75,text="")
        self.dice_1.place(x=30,y=20)
        self.dice_2=ctk.CTkLabel(self.frame_log,width=75,height=75,text="")
        self.dice_2.place(x=110,y=20)
        self.dice_3=ctk.CTkLabel(self.frame_log,width=75,height=75,text="")
        self.dice_3.place(x=190,y=20)
        self.judge=ctk.CTkLabel(self.frame_log,width=280,height=75,text="",fg_color="black",font=self.font,justify="center")
        self.judge.place(x=30,y=150)


    def roll_dice(self):
        return random.randint(1,6)
    
    def shake_dice_animation(self):
        for i in range(10):
            self.current_dice_1=self.roll_dice()
            self.current_dice_2=self.roll_dice()
            self.current_dice_3=self.roll_dice()
            self.dice_1.configure(image=self.dice_dict[self.current_dice_1])
            self.dice_2.configure(image=self.dice_dict[self.current_dice_2])
            self.dice_3.configure(image=self.dice_dict[self.current_dice_3])
            self.update()
            time.sleep(0.2)
            if i==9:
                self.first=self.current_dice_1
                self.second=self.current_dice_2
                self.third=self.current_dice_3


    def shake_dice(self):
        #diceの結果を表示
        if self.dice>0:
            self.shake_dice_animation()
            if self.first==self.second==self.first==self.third==1:
                self.judge.configure(text="ピンゾロ　予想:180ダメージ")
                return self.store_for_dice_list.append(random.randint(150,216))
            elif self.first==self.second==self.third!=1:
                self.judge.configure(text=f"ゾロ目　予想:110ダメージ")
                return self.store_for_dice_list.append(random.randint(100,120))
            elif (self.first!=self.second and self.second!=self.third and self.first!=self.third)and(self.first+self.second+self.third==15):
                self.judge.configure(text=f"しごろ　予想:50ダメージ")
                return self.store_for_dice_list.append(random.randint(45,56))
            elif self.first==self.second!=self.third:
                self.judge.configure(text=f"通常　予想:{self.third**2+5}ダメージ")
                return self.store_for_dice_list.append(self.third**2+random.randint(1,10))
            elif self.second==self.third!=self.first:
                self.judge.configure(text=f"通常　予想:{self.first**2+5}ダメージ")
                return self.store_for_dice_list.append(self.first**2+random.randint(1,10))
            elif self.third==self.first!=self.second:
                self.judge.configure(text=f"通常　予想:{self.second**2+5}ダメージ")
                return self.store_for_dice_list.append(self.second**2+random.randint(1,10))
            elif self.first!=self.second!=self.third and self.first+self.second+self.third==6:
                self.judge.configure(text="ひふみ。。。")
                return self.store_for_dice_list.append(0)
            else:
                self.judge.configure(text="役なし、、")
                return self.store_for_dice_list.append(random.randint(5,10))
        return self.shake_dice
    
    def cash_dice(self):
        if self.dice>0:
            self.dice-=1
            self.dice_str.configure(text=f"残りダイス{self.dice}")
        else:
            pass
        return self.dice











if __name__=="__main__":
    app=app()
    app.mainloop()
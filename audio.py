"""効果音・BGM の再生をまとめたモジュール（pygame ラッパ）。

パスはリポジトリ相対。main.py が起動時に os.chdir でリポジトリ直下へ移動するため、
そのまま解決される。
"""
import time
import pygame

pygame.mixer.init()


def play_bgm(path):
    pygame.mixer.music.load(path)
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)


def stop_bgm():
    pygame.mixer.music.stop()


def attack_music_normal():
    music = pygame.mixer.Sound("asset/se/attack_normal.mp3")
    music.play()


def attack_music_high():
    music = pygame.mixer.Sound("asset/se/attack_high.mp3")
    music.play()


def attacked_music_normal():
    music = pygame.mixer.Sound("asset/se/attacked_normal_1.wav")
    music.play()
    time.sleep(0.25)
    music = pygame.mixer.Sound("asset/se/attacked_normal_2.mp3")
    music.play()


def attacked_music_high():
    music = pygame.mixer.Sound("asset/se/attacked_high.mp3")
    music.play()


def heal_music():
    music = pygame.mixer.Sound("asset/se/heal.wav")
    music.play()


def powerup_music():
    music = pygame.mixer.Sound("asset/se/powerUp.wav")
    music.play()


def burn():
    music = pygame.mixer.Sound("asset/se/burn.mp3")
    music.play()


def win():
    music = pygame.mixer.Sound("asset/se/win.wav")
    music.play()


def lose():
    music = pygame.mixer.Sound("asset/se/lose.wav")
    music.play()


def miss():
    music = pygame.mixer.Sound("asset/se/miss.wav")
    music.play()


def enemy_masic():
    music = pygame.mixer.Sound("asset/se/heal.wav")
    music.play()
    time.sleep(0.25)
    music = pygame.mixer.Sound("asset/se/attacked_normal_2.mp3")
    music.play()

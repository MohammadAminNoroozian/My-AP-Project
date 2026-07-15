import pygame
import sys
import json
import os
import random
import math

# --- تنظیمات عمومی و ابعاد صفحه نمایش ---
WIDTH = 1400
HEIGHT = 850
FPS = 60
USERS_FILE = "users.json"
LEADERBOARD_FILE = "leaderboard.json"

# --- پالت رنگی استاندارد بازی ---
BG_COLOR = (255, 230, 210)       # رنگ پس‌زمینه اصلی (هلویی ملایم)
HUD_BG = (60, 45, 50)            # رنگ پانل اطلاعات (شکلاتی تیره)
WHITE = (255, 255, 255)
GRAY = (200, 180, 185)           # رنگ باکس‌های غیرفعال
DARK_GRAY = (100, 80, 85)        # رنگ متون فرعی و خطوط مرزی
GREEN = (50, 200, 120)
RED = (220, 70, 70)
BLUE = (70, 130, 220)
YELLOW = (240, 200, 50)
LIGHT_BLUE = (50, 180, 180)
PINK = (220, 70, 220)
ORANGE = (255, 140, 0)
TARGET_COLORS = [RED, YELLOW, LIGHT_BLUE, PINK, GREEN]


class DataManager: # جدول امتیازات بازیکن‌ها در قالب JSON.
    def __init__(self, users_file, leaderboard_file):
        self.users_file = users_file
        self.leaderboard_file = leaderboard_file
        self.load_data()

    def load_data(self): # ساخت فایل‌های JSON.
        if not os.path.exists(self.users_file):
            with open(self.users_file, "w") as f:
                json.dump({}, f)
        if not os.path.exists(self.leaderboard_file):
            with open(self.leaderboard_file, "w") as f:
                json.dump([], f)

    def get_users(self): # دریافت لیست کاربران ثبت شده.
        with open(self.users_file, "r") as f:
            return json.load(f)

    def save_users(self, users): # ذخیره اطلاعات جدید کاربران.
        with open(self.users_file, "w") as f:
            json.dump(users, f, indent=4)

    def get_leaderboard(self): # دریافت لیست امتیازات ثبت شده.
        with open(self.leaderboard_file, "r") as f:
            return json.load(f)

    def save_leaderboard(self, leaderboard): # ذخیره جدول امتیازات به‌روزرسانی شده.
        with open(self.leaderboard_file, "w") as f:
            json.dump(leaderboard, f, indent=4)


class GameObject: # کلاس مربوط به تمامی اشیا موجود در محیط بازی که دارای موقعیت، شعاع و رنگ هستند.
    def __init__(self, x, y, radius, color):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

    def is_hit(self, shot_x, shot_y): # بررسی اینکه آیا مختصات شلیک داخل محدوده شعاع شیء قرار دارد یا خیر.
        distance_sq = (shot_x - self.x) ** 2 + (shot_y - self.y) ** 2
        return distance_sq <= self.radius ** 2


class Target(GameObject): # کلاس سیبل‌های معمولی بازی که از GameObject ارث‌بری می‌کند.
    def __init__(self, x, y, radius, color, img=None):
        super().__init__(x, y, radius, color)
        self.type = "NORMAL"
        self.img = img

    def draw(self, screen): # رسم سیبل (استفاده از تصویر در صورت وجود، در غیر این صورت رسم دایره ساده).
        if self.img:
            rect = self.img.get_rect(center=(self.x, self.y))
            screen.blit(self.img, rect)
        else:
            super().draw(screen)


class AmmoItem(Target): # آیتم ویژه افزایش تعداد تیر.
    def __init__(self, x, y, radius=24):
        super().__init__(x, y, radius, ORANGE)
        self.type = "AMMO"
        self.bonus = 5

    def draw(self, screen, font, images_dict):
        img = images_dict.get("AMMO") if images_dict else None
        if img:
            rect = img.get_rect(center=(self.x, self.y))
            screen.blit(img, rect)
        else:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius + 4, 1)
            super().draw(screen)
        
        text = font.render("+5 Ammo", True, HUD_BG)
        text_rect = text.get_rect(center=(self.x, self.y - self.radius - 15))
        screen.blit(text, text_rect)


class TimeItem(Target): # آیتم ویژه افزایش زمان بازی.
    def __init__(self, x, y, radius=24):
        super().__init__(x, y, radius, LIGHT_BLUE)
        self.type = "TIME"
        self.bonus = 5

    def draw(self, screen, font, images_dict):
        img = images_dict.get("TIME") if images_dict else None
        if img:
            rect = img.get_rect(center=(self.x, self.y))
            screen.blit(img, rect)
        else:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius + 4, 1)
            super().draw(screen)
        
        text = font.render("+5s Time", True, HUD_BG)
        text_rect = text.get_rect(center=(self.x, self.y - self.radius - 15))
        screen.blit(text, text_rect)


class ScoreItem(Target): # آیتم ویژه امتیازی کمکی
    def __init__(self, x, y, radius=24):
        super().__init__(x, y, radius, PINK)
        self.type = "SCORE"
        self.bonus = 3

    def draw(self, screen, font, images_dict):
        img = images_dict.get("SCORE") if images_dict else None
        if img:
            rect = img.get_rect(center=(self.x, self.y))
            screen.blit(img, rect)
        else:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius + 4, 1)
            super().draw(screen)
        
        text = font.render("+3 Score", True, HUD_BG)
        text_rect = text.get_rect(center=(self.x, self.y - self.radius - 15))
        screen.blit(text, text_rect)


class ExplosionItem(Target): # آیتم ویژه انفجار که نشانه شلیک (Crosshair) را موقتاً مرئی نگه می‌دارد.
    def __init__(self, x, y, radius=24):
        super().__init__(x, y, radius, RED)
        self.type = "EXPLOSION"
        self.bonus = 4 * 60  # معادل ۲۴۰ فریم (۴ ثانیه زمان کارکرد)

    def draw(self, screen, font, images_dict):
        img = images_dict.get("EXPLOSION") if images_dict else None
        if img:
            rect = img.get_rect(center=(self.x, self.y))
            screen.blit(img, rect)
        else:
            pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius + 4, 1)
            super().draw(screen)
        
        text = font.render("Explosion!", True, HUD_BG)
        text_rect = text.get_rect(center=(self.x, self.y - self.radius - 15))
        screen.blit(text, text_rect)


class Player: # کلاس مدیریت بازیکنان، موقعیت، حرکت، سیستم شلیک، کمبو و مدیریت منابع (تیر و زمان).
    def __init__(self, username, x, y, color, controls, shoot_key):
        self.username = username
        self.x = x
        self.y = y
        self.color = color
        self.controls = controls
        self.shoot_key = shoot_key
        
        self.score = 0
        self.ammo = 14
        self.time_left = 60 * 60  # زمان اولیه معادل ۱ دقیقه (۳۶۰۰ فریم)
        self.speed = 5
        
        self.flash_pos = None
        self.flash_timer = 0
        
        self.prev_hit_x = None
        self.prev_hit_y = None
        self.combo_streak = 0
        self.crosshair_visible_timer = 0

    def move(self, keys): # موومنت‌ها یا همان حرکت‌های بازیکنان بر اساس فشرده شدن دکمه
        if self.time_left <= 0 or self.ammo <= 0:
            return
            
        if keys[self.controls["left"]]: 
            self.x -= self.speed
        if keys[self.controls["right"]]: 
            self.x += self.speed
        if keys[self.controls["up"]]: 
            self.y -= self.speed
        if keys[self.controls["down"]]: 
            self.y += self.speed
        
        # محدود کردن موقعیت بازیکن در کادر مجاز بازی
        self.x = max(20, min(self.x, WIDTH - 20))
        self.y = max(120, min(self.y, HEIGHT - 20))

    def update_timers(self): # کاهش فریم به فریم تایمرهای مربوط به زمان بازی، فلش شلیک و رویت نشانه شلیک.
        if self.time_left > 0 and self.ammo > 0:
            self.time_left -= 1
            
        if self.flash_timer > 0:
            self.flash_timer -= 1
        else:
            self.flash_pos = None
            
        if self.crosshair_visible_timer > 0:
            self.crosshair_visible_timer -= 1

    def draw_flash(self, screen, crosshair_img=None): # رسم نشانه شلیک در صورت فعال بودن تایمر رویت (به دلیل انفجار یا شلیک لحظه‌ای).
        if self.crosshair_visible_timer > 0 or self.flash_timer > 0:
            if crosshair_img:
                rect = crosshair_img.get_rect(center=(self.x, self.y))
                screen.blit(crosshair_img, rect)
            else:
                pygame.draw.circle(screen, self.color, (self.x, self.y), 20, 2)
                pygame.draw.line(screen, self.color, (self.x - 30, self.y), (self.x + 30, self.y), 2)
                pygame.draw.line(screen, self.color, (self.x, self.y - 30), (self.x, self.y + 30), 2)


class Button: # طراحی و مدیریت دکمه‌های گرافیکی منوها به همراه افکت تغییر رنگ هنگام هاور (Hover).
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color

    def draw(self, screen, font): # رسم دکمه با بررسی هوشمندانه وضعیت قرارگیری موس روی آن.
        mouse_pos = pygame.mouse.get_pos()
        current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        pygame.draw.rect(screen, current_color, self.rect, border_radius=8)
        
        text_surface = font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, event): # بررسی فشرده‌شدن دکمه با کلیک چپ موس
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False


class GameManager: # کلاس اصلی مدیریت کل چرخه‌ی حیات بازی (Game Loop)، استیت‌ها، رندر کردن تصاویر، صداها و رویدادها.
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Aim Competition")
        self.clock = pygame.time.Clock()
        
        # بارگذاری فونت‌های اصلی پروژه
        self.font = pygame.font.Font("PoetsenOne-Regular.ttf", 24)
        self.title_font = pygame.font.Font("PoetsenOne-Regular.ttf", 48)
        
        self.db = DataManager(USERS_FILE, LEADERBOARD_FILE)
        self.state = "MAIN_MENU"
        
        self.p1_name = ""
        self.p2_name = ""
        self.active_box = None
        
        self.p1_box = pygame.Rect(WIDTH // 2 - 200, 180, 400, 42)
        self.p2_box = pygame.Rect(WIDTH // 2 - 200, 250, 400, 42)
        
        # دکمه‌های بخش‌های مختلف منوی اصلی
        self.main_menu_buttons = [
            Button(WIDTH // 2 - 120, 390, 240, 45, "Start Game", GREEN, (70, 240, 120)),
            Button(WIDTH // 2 - 120, 450, 240, 45, "Leaderboard", BLUE, (90, 150, 240)),
            Button(WIDTH // 2 - 120, 510, 240, 45, "How to Play", ORANGE, (255, 190, 70)),
            Button(WIDTH // 2 - 120, 570, 240, 45, "Exit", RED, (240, 90, 90)),
        ]
        
        self.back_button = Button(50, 50, 100, 40, "Back", DARK_GRAY, GRAY)
        self.reset_btn = Button(WIDTH // 2 - 130, 650, 260, 45, "Reset Leaderboard", RED, (250, 100, 100))
        self.game_over_buttons = [
            Button(WIDTH // 2 - 130, 400, 260, 50, "Play Again", GREEN, (70, 240, 120)),
            Button(WIDTH // 2 - 130, 470, 260, 50, "Main Menu", BLUE, (90, 150, 240)),
        ]
        
        self.exit_confirm_active = False
        self.confirm_yes_btn = Button(WIDTH // 2 - 130, HEIGHT // 2 + 15, 110, 42, "Yes", RED, (250, 100, 100))
        self.confirm_no_btn = Button(WIDTH // 2 + 20, HEIGHT // 2 + 15, 110, 42, "No", HUD_BG, DARK_GRAY)

        self.targets = []
        self._load_resources()

    def _load_resources(self): # بارگذاری فایل‌های گرافیکی و صوتی
        try:
            self.lamp_img = pygame.image.load("lamp.png").convert_alpha()
            self.lamp_img = pygame.transform.scale(self.lamp_img, (24, 24))
            
            self.rocket_img = pygame.image.load("rocket.png").convert_alpha()
            self.rocket_img = pygame.transform.scale(self.rocket_img, (24, 24))
            
            self.gamepad_img = pygame.image.load("gamepad.png").convert_alpha()
            self.gamepad_img = pygame.transform.scale(self.gamepad_img, (24, 24))
            
            self.lightning_img = pygame.image.load("lightning.png").convert_alpha()
            self.lightning_img = pygame.transform.scale(self.lightning_img, (24, 24))
            
            self.red_circle_img = pygame.image.load("red_circle.png").convert_alpha()
            self.red_circle_img = pygame.transform.scale(self.red_circle_img, (24, 24))
            
            self.blue_circle_img = pygame.image.load("blue_circle.png").convert_alpha()
            self.blue_circle_img = pygame.transform.scale(self.blue_circle_img, (24, 24))
            
            self.gift_img = pygame.image.load("gift.png").convert_alpha()
            self.gift_img = pygame.transform.scale(self.gift_img, (24, 24))
            
            self.ammo_img = pygame.image.load("bullet.png").convert_alpha()
            self.ammo_img = pygame.transform.scale(self.ammo_img, (48, 48))
            
            self.time_img = pygame.image.load("extratime.png").convert_alpha()
            self.time_img = pygame.transform.scale(self.time_img, (48, 48))
            
            self.score_img = pygame.image.load("bonus.png").convert_alpha()
            self.score_img = pygame.transform.scale(self.score_img, (48, 48))

            self.explosion_img = pygame.image.load("explosion.png").convert_alpha()
            self.explosion_img = pygame.transform.scale(self.explosion_img, (48, 48))

            self.normal_target_images = []
            target_files = ["black_target.png", "red_target.png", "blue_target.png", "pink_target.png", "yellow_target.png"] 
            for file in target_files:
                try:
                    img = pygame.image.load(file).convert_alpha()
                    img = pygame.transform.scale(img, (70, 70))
                    self.normal_target_images.append(img)
                except pygame.error as e:
                    print(f"Warning: Could not load {file}: {e}")
                
            self.crosshair_p1_img = pygame.image.load("crosshair_p1.png").convert_alpha()
            self.crosshair_p1_img = pygame.transform.scale(self.crosshair_p1_img, (40, 40))
            
            self.crosshair_p2_img = pygame.image.load("crosshair_p2.png").convert_alpha()
            self.crosshair_p2_img = pygame.transform.scale(self.crosshair_p2_img, (40, 40))

            self.hit_sound = pygame.mixer.Sound("hit_sound.wav") 
            self.hit_sound.set_volume(0.5)

            self.bonus_sound = pygame.mixer.Sound("bonus.wav")
            self.bonus_sound.set_volume(0.6)

            self.gameover_sound = pygame.mixer.Sound("gameover.wav")
            self.gameover_sound.set_volume(0.7)
            
        except pygame.error as e:
            print(f"Warning: Could not load some game images or sounds: {e}")
            self.lamp_img = None
            self.rocket_img = None
            self.gamepad_img = None
            self.lightning_img = None
            self.red_circle_img = None
            self.blue_circle_img = None
            self.gift_img = None
            self.ammo_img = None
            self.time_img = None
            self.score_img = None
            self.explosion_img = None
            self.normal_target_images = []
            self.crosshair_p1_img = None
            self.crosshair_p2_img = None
            self.hit_sound = None
            self.bonus_sound = None
            self.gameover_sound = None

        self.item_images = {
            "AMMO": self.ammo_img,
            "TIME": self.time_img,
            "SCORE": self.score_img,
            "EXPLOSION": self.explosion_img,
        }

    def start_game(self): # مقداردهی اولیه بازیکنان و سیبل‌ها برای شروع یک رقابت جدید.
        p1 = self.p1_name.strip() if self.p1_name.strip() else "Player 1"
        p2 = self.p2_name.strip() if self.p2_name.strip() else "Player 2"
        
        self.player1 = Player(
            p1, random.randint(100, 400), random.randint(200, 600), RED, 
            {"left": pygame.K_LEFT, "right": pygame.K_RIGHT, "up": pygame.K_UP, "down": pygame.K_DOWN}, 
            pygame.K_RETURN
        )
                             
        self.player2 = Player(
            p2, random.randint(600, 900), random.randint(200, 600), BLUE, 
            {"left": pygame.K_a, "right": pygame.K_d, "up": pygame.K_w, "down": pygame.K_s}, 
            pygame.K_SPACE
        )
        
        self.targets = [self.create_random_target() for _ in range(5)]
        self.state = "PLAYING"

    def create_random_target(self): # تولید تصادفی یک هدف معمولی یا یکی از آیتم‌های ویژه بر اساس شانس مشخص.
        x = random.randint(50, WIDTH - 50)
        y = random.randint(150, HEIGHT - 50)
        color = random.choice(TARGET_COLORS)
        
        rand_val = random.random()
        if rand_val < 0.10:
            return AmmoItem(x, y)
        elif rand_val < 0.20:
            return TimeItem(x, y)
        elif rand_val < 0.28:  
            return ExplosionItem(x, y)
        elif rand_val < 0.38:
            return ScoreItem(x, y)
        else:
            selected_img = random.choice(self.normal_target_images) if self.normal_target_images else None
            return Target(x, y, 35, color, img=selected_img)

    def shoot(self, player): # پردازش فرآیند شلیک بازیکن، بررسی اصابت به سیبل‌ها، محاسبه امتیاز و کمبو و اعمال تاثیر آیتم‌های ویژه.
        if player.ammo <= 0 or player.time_left <= 0:
            return

        player.ammo -= 1
        player.flash_pos = (player.x, player.y)
        player.flash_timer = 10
        
        hit_target = None
        for target in self.targets:
            if target.is_hit(player.x, player.y):
                hit_target = target
                break

        if hit_target:
            # پخش صدای مناسب بر اساس نوع هدف
            if hit_target.type == "NORMAL":
                if self.hit_sound:
                    self.hit_sound.play()
            else:
                if getattr(self, 'bonus_sound', None):
                    self.bonus_sound.play()
                elif self.hit_sound:
                    self.hit_sound.play()

            # محاسبه امتیاز پایه بر اساس فاصله فیزیکی تا هدف قبلی که اصابت کرده بود
            base_score = 1
            if player.prev_hit_x is not None and player.prev_hit_y is not None:
                distance = math.sqrt((player.x - player.prev_hit_x)**2 + (player.y - player.prev_hit_y)**2)
                if distance < 60: 
                    base_score = 5
                elif distance < 180: 
                    base_score = 3
                else: 
                    base_score = 1
            
            combo_bonus = 2 if player.combo_streak >= 1 else 0
            player.score += (base_score + combo_bonus)
            
            player.prev_hit_x = player.x
            player.prev_hit_y = player.y
            player.combo_streak += 1

            # اعمال منطق اختصاصی آیتم‌ها در صورت برخورد
            if hit_target.type == "NORMAL":
                self.targets.remove(hit_target)
                self.targets.append(self.create_random_target())
            else:
                if hit_target.type == "AMMO": 
                    player.ammo += hit_target.bonus
                elif hit_target.type == "TIME": 
                    player.time_left += hit_target.bonus * 60
                elif hit_target.type == "SCORE": 
                    player.score += hit_target.bonus
                elif hit_target.type == "EXPLOSION": 
                    player.crosshair_visible_timer = hit_target.bonus
                
                self.targets.remove(hit_target)
                self.targets.append(self.create_random_target())
        else:
            player.combo_streak = 0

    def update(self): # به‌روزرسانی وضعیت فریم‌های زنده بازی و چک کردن شروط پایان مسابقه.
        if self.state == "PLAYING":
            keys = pygame.key.get_pressed()
            self.player1.move(keys)
            self.player2.move(keys)
            
            self.player1.update_timers()
            self.player2.update_timers()
            
            # پایان بازی زمانی رخ می‌دهد که هر دو بازیکن فاقد مهمات یا فاقد تایم مجاز باشند
            if (self.player1.time_left <= 0 or self.player1.ammo <= 0) and \
               (self.player2.time_left <= 0 or self.player2.ammo <= 0):
                self.end_game()

    def end_game(self): # اتمام رقابت، ذخیره‌سازی امتیازهای جدید و به روزرسانی بهترین امتیازها در فایل JSON.
        if getattr(self, 'gameover_sound', None):
            self.gameover_sound.play()
        self.state = "GAME_OVER"
        
        lb = self.db.get_leaderboard()
        for p in [self.player1, self.player2]:
            lb.append({"username": p.username, "score": p.score})
        # مرتب‌سازی بر اساس بالاترین امتیاز و ذخیره حداکثر ۱۰ نفر برتر
        lb = sorted(lb, key=lambda x: x["score"], reverse=True)[:10]
        self.db.save_leaderboard(lb)

    def draw(self): # رندر و ترسیم فریم فعلی بازی بر اساس استیت جاری سیستم.
        if self.state == "MAIN_MENU":
            self.draw_main_menu()
            if self.exit_confirm_active:
                self.draw_exit_confirmation()
        elif self.state == "PLAYING":
            self.draw_playing()
        elif self.state == "LEADERBOARD":
            self.draw_leaderboard()
        elif self.state == "GUIDE":
            self.draw_guide()
        elif self.state == "GAME_OVER":
            self.draw_game_over()
        pygame.display.flip()

    def draw_main_menu(self): # رسم منوی اصلی شامل فیلدهای ورودی نام بازیکنان و دکمه‌های ناوبری.
        self.screen.fill(BG_COLOR)
        
        title_surface = self.title_font.render("Aim Competition", True, HUD_BG)
        title_rect = title_surface.get_rect(center=(WIDTH // 2, 90))
        self.screen.blit(title_surface, title_rect)
        
        self.draw_input_box(self.p1_box, self.p1_name, "Player 1 Name...", self.active_box == "p1")
        self.draw_input_box(self.p2_box, self.p2_name, "Player 2 Name...", self.active_box == "p2")
        
        guide_font = pygame.font.Font("PoetsenOne-Regular.ttf", 18)
        guide_color = (120, 110, 100)
        
        text_1 = guide_font.render(" Press [TAB] to switch between fields", True, guide_color)
        text_2 = guide_font.render(" Press [ENTER] to start the game instantly", True, guide_color)
        
        if self.lamp_img and self.rocket_img:
            total_w1 = self.lamp_img.get_width() + text_1.get_width()
            start_x1 = WIDTH // 2 - total_w1 // 2
            self.screen.blit(self.lamp_img, (start_x1, 315))
            self.screen.blit(text_1, (start_x1 + self.lamp_img.get_width() + 5, 315))
            
            total_w2 = self.rocket_img.get_width() + text_2.get_width()
            start_x2 = WIDTH // 2 - total_w2 // 2
            self.screen.blit(self.rocket_img, (start_x2, 340))
            self.screen.blit(text_2, (start_x2 + self.rocket_img.get_width() + 5, 340))
        else:
            self.screen.blit(text_1, text_1.get_rect(center=(WIDTH // 2, 315)))
            self.screen.blit(text_2, text_2.get_rect(center=(WIDTH // 2, 340)))
            
        for button in self.main_menu_buttons:
            button.draw(self.screen, self.font)

    def draw_exit_confirmation(self): # طراحی کادر تأیید خروج روی صفحه برای جلوگیری از بستن اتفاقی بازی در صورت فشردن دکمه Esc.
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        modal_w, modal_h = 440, 220
        modal_rect = pygame.Rect(WIDTH // 2 - modal_w // 2, HEIGHT // 2 - modal_h // 2, modal_w, modal_h)
        
        pygame.draw.rect(self.screen, BG_COLOR, modal_rect, border_radius=12)
        pygame.draw.rect(self.screen, HUD_BG, modal_rect, 3, border_radius=12)
        
        question_text = self.font.render("Are you sure you want to exit?", True, HUD_BG)
        self.screen.blit(question_text, question_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        
        self.confirm_yes_btn.draw(self.screen, self.font)
        self.confirm_no_btn.draw(self.screen, self.font)

    def draw_input_box(self, rect, text_val, placeholder, is_active): # رسم باکس‌های ورود متن به صورت تعاملی.
        box_color = HUD_BG if is_active else GRAY
        pygame.draw.rect(self.screen, box_color, rect, 2, border_radius=5)
        
        if text_val:
            display_text = text_val
            text_color = HUD_BG
        else:
            display_text = placeholder
            text_color = DARK_GRAY
            
        text_surface = self.font.render(display_text, True, text_color)
        self.screen.blit(text_surface, (rect.x + 15, rect.y + 7))

    def draw_playing(self): # رسم محیط مسابقه زنده، نمایش سیبل‌ها، افکت‌های فلش و پانل اطلاعات بالای صفحه (HUD).
        self.screen.fill(BG_COLOR)
        
        for target in self.targets:
            if target.type == "NORMAL":
                target.draw(self.screen)
            else:
                target.draw(self.screen, self.font, self.item_images)

        self.player1.draw_flash(self.screen, self.crosshair_p1_img)
        self.player2.draw_flash(self.screen, self.crosshair_p2_img)
        
        pygame.draw.rect(self.screen, HUD_BG, (0, 0, WIDTH, 100))
        pygame.draw.line(self.screen, DARK_GRAY, (0, 100), (WIDTH, 100), 3)
        
        p1_info = f"P1: {self.player1.username}  |  Score: {self.player1.score}  |  Ammo: {self.player1.ammo}  |  Time: {max(0, self.player1.time_left // 60)}s"
        p2_info = f"P2: {self.player2.username}  |  Score: {self.player2.score}  |  Ammo: {self.player2.ammo}  |  Time: {max(0, self.player2.time_left // 60)}s"
        
        p1_surface = self.font.render(p1_info, True, (255, 130, 130))
        p2_surface = self.font.render(p2_info, True, (130, 190, 255))
        
        self.screen.blit(p1_surface, (30, 35))
        p2_x_position = WIDTH - p2_surface.get_width() - 30
        self.screen.blit(p2_surface, (p2_x_position, 35))

    def draw_leaderboard(self): # نمایش رتبه‌بندی ۵ بازیکن برتر ثبت‌شده به صورت جدول گرافیکی تمیز.
        self.screen.fill(BG_COLOR)
        title = self.title_font.render("Leaderboard", True, HUD_BG)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))
        
        leaderboard_data = self.db.get_leaderboard()
        
        if not leaderboard_data:
            no_data = self.font.render("No records yet. Play a game first!", True, DARK_GRAY)
            self.screen.blit(no_data, no_data.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        else:
            headers = ["Rank", "Username", "Score"]
            col_widths = [150, 400, 200]
            start_x = WIDTH // 2 - 350
            
            for idx, header in enumerate(headers):
                header_txt = self.font.render(header, True, HUD_BG)
                x_pos = start_x + sum(col_widths[:idx])
                self.screen.blit(header_txt, (x_pos, 160))
            
            pygame.draw.line(self.screen, DARK_GRAY, (start_x, 200), (start_x + sum(col_widths), 200), 2)
            
            for i, row in enumerate(leaderboard_data[:5]):
                if i == 0: row_color = (210, 160, 10)
                elif i == 1: row_color = (130, 140, 150)
                elif i == 2: row_color = (160, 100, 60)
                else: row_color = DARK_GRAY
                
                rank_txt = self.font.render(f"#{i+1}", True, row_color)
                name_txt = self.font.render(str(row.get("username", "Unknown")), True, HUD_BG)
                score_txt = self.font.render(str(row.get("score", 0)), True, HUD_BG)
                
                y_pos = 220 + i * 45
                self.screen.blit(rank_txt, (start_x, y_pos))
                self.screen.blit(name_txt, (start_x + col_widths[0], y_pos))
                self.screen.blit(score_txt, (start_x + col_widths[0] + col_widths[1], y_pos))
        
        self.back_button.draw(self.screen, self.font)
        self.reset_btn.draw(self.screen, self.font)

    def draw_guide(self): # منوی راهنما برای بازیکن‌ها.
        self.screen.fill(BG_COLOR)
        title = self.title_font.render("How to Play", True, HUD_BG)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 70)))
        
        lines_data = [
            {"img": self.gamepad_img, "text": " Gameplay: Crosshairs are HIDDEN! Remember your position.", "color": HUD_BG},
            {"img": self.lightning_img, "text": " Tip: Shoot once to flash your crosshair location momentarily.", "color": HUD_BG},
            {"img": None, "text": "", "color": HUD_BG},
            {"img": self.red_circle_img, "text": " Player 1 (Red Info Bar):", "color": RED},
            {"img": None, "text": "   • Move: ARROW KEYS (Up, Down, Left, Right)", "color": RED},
            {"img": None, "text": "   • Shoot: ENTER Key", "color": RED},
            {"img": None, "text": "", "color": HUD_BG},
            {"img": self.blue_circle_img, "text": " Player 2 (Blue Info Bar):", "color": BLUE},
            {"img": None, "text": "   • Move: W, A, S, D Keys", "color": BLUE},
            {"img": None, "text": "   • Shoot: SPACEBAR Key", "color": BLUE},
            {"img": None, "text": "", "color": HUD_BG},
            {"img": self.explosion_img, "text": " Explosion Item: Keeps your crosshair visible for 4 seconds!", "color": ORANGE}
        ]
        
        start_x = WIDTH // 2 - 320
        start_y = 130 
        line_height = 34
        
        for idx, line in enumerate(lines_data):
            current_y = start_y + idx * line_height
            if line["img"]:
                self.screen.blit(line["img"], (start_x, current_y + 2))
                txt_surface = self.font.render(line["text"], True, line["color"])
                self.screen.blit(txt_surface, (start_x + line["img"].get_width(), current_y))
            else:
                txt_surface = self.font.render(line["text"], True, line["color"])
                self.screen.blit(txt_surface, (start_x, current_y))
                
        last_line_y = start_y + len(lines_data) * line_height
        final_text = self.font.render(" Hit special items to gain Ammo, Time, or Score!", True, HUD_BG)
        
        if self.gift_img:
            total_width = self.gift_img.get_width() + 5 + final_text.get_width()
            final_start_x = WIDTH // 2 - total_width // 2
            self.screen.blit(self.gift_img, (final_start_x, last_line_y + 2))
            self.screen.blit(final_text, (final_start_x + self.gift_img.get_width() + 5, last_line_y))
        else:
            self.screen.blit(final_text, final_text.get_rect(center=(WIDTH // 2, last_line_y)))
            
        self.back_button.draw(self.screen, self.font)

    def draw_game_over(self): # ترسیم صفحه پایان مسابقه به همراه نمایش برنده و لیست کل امتیازها.
        self.screen.fill(BG_COLOR)
        title = self.title_font.render("Game Over", True, RED)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 100)))
        
        if self.player1.score > self.player2.score:
            res, color = f"Winner: {self.player1.username}", RED
        elif self.player2.score > self.player1.score:
            res, color = f"Winner: {self.player2.username}", BLUE
        else:
            res, color = "Draw!", HUD_BG
            
        self.screen.blit(self.title_font.render(res, True, color), title.get_rect(center=(WIDTH // 2, 180)))
        
        p1_s = self.font.render(f"{self.player1.username}: {self.player1.score} points", True, RED)
        p2_s = self.font.render(f"{self.player2.username}: {self.player2.score} points", True, BLUE)
        self.screen.blit(p1_s, p1_s.get_rect(center=(WIDTH // 2, 270)))
        self.screen.blit(p2_s, p2_s.get_rect(center=(WIDTH // 2, 320)))
        
        for btn in self.game_over_buttons:
            btn.draw(self.screen, self.font)

    def handle_events(self): # نظارت بر تمامی رویدادهای فشرده شدن کلیدها، کلیک‌ها و تعاملات منوها.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # رویدادهای مربوط به وضعیت منوی اصلی و کادر خروج
            if self.state == "MAIN_MENU":
                if self.exit_confirm_active:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.confirm_yes_btn.is_clicked(event):
                            pygame.quit()
                            sys.exit()
                        elif self.confirm_no_btn.is_clicked(event):
                            self.exit_confirm_active = False
                    
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            self.exit_confirm_active = False
                        elif event.key == pygame.K_RETURN:
                            pygame.quit()
                            sys.exit()
                    continue

                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.p1_box.collidepoint(event.pos): 
                        self.active_box = "p1"
                    elif self.p2_box.collidepoint(event.pos): 
                        self.active_box = "p2"
                    else: 
                        self.active_box = None
                    
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.active_box:
                            self.active_box = None
                        else:
                            self.exit_confirm_active = True
                            
                    elif event.key == pygame.K_TAB:
                        if self.active_box == "p1":
                            self.active_box = "p2"
                        elif self.active_box == "p2":
                            self.active_box = "p1"
                        else:
                            self.active_box = "p1"
                    
                    elif self.active_box:
                        if event.key == pygame.K_BACKSPACE:
                            if self.active_box == "p1": 
                                self.p1_name = self.p1_name[:-1]
                            else: 
                                self.p2_name = self.p2_name[:-1]
                        else:
                            if len(self.p1_name) < 15 and self.active_box == "p1" and event.unicode.isalnum(): 
                                self.p1_name += event.unicode
                            if len(self.p2_name) < 15 and self.active_box == "p2" and event.unicode.isalnum(): 
                                self.p2_name += event.unicode
                        
                for idx, btn in enumerate(self.main_menu_buttons):
                    if btn.is_clicked(event):
                        if idx == 0: 
                            self.start_game()
                        elif idx == 1: 
                            self.state = "LEADERBOARD"
                        elif idx == 2: 
                            self.state = "GUIDE"
                        elif idx == 3:
                            self.exit_confirm_active = True
                            
            # رویدادهای صفحه رکوردها
            elif self.state == "LEADERBOARD":
                if self.back_button.is_clicked(event):
                    self.state = "MAIN_MENU"
                if self.reset_btn.is_clicked(event):
                    self.db.save_leaderboard([])
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "MAIN_MENU"
                    
            # رویدادهای صفحه راهنما
            elif self.state == "GUIDE":
                if self.back_button.is_clicked(event):
                    self.state = "MAIN_MENU"
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "MAIN_MENU"
                    
            # رویدادهای شلیک در حین بازی
            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == self.player1.shoot_key:
                        self.shoot(self.player1)
                    if event.key == self.player2.shoot_key:
                        self.shoot(self.player2)
                        
            # رویدادهای صفحه پایان بازی
            elif self.state == "GAME_OVER":
                for idx, btn in enumerate(self.game_over_buttons):
                    if btn.is_clicked(event):
                        if idx == 0: 
                            self.start_game()
                        elif idx == 1: 
                            self.state = "MAIN_MENU"

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = GameManager()
    game.run()
import pygame
import math
import sys
import random
from typing import Dict, List, Optional, Tuple, Any

# ==========================================
# 1. CẤU HÌNH & HẰNG SỐ
# ==========================================
pygame.init()

WIDTH, HEIGHT, FPS = 1000, 600, 60
WHITE, BLACK, RED, GREEN, BLUE, GOLD = (255, 255, 255), (0, 0, 0), (220, 20, 60), (50, 205, 50), (65, 105, 225), (255, 215, 0)
SKY_BLUE, BROWN, LIGHT_BROWN, GROUND_COLOR, PALE_YELLOW, GRAY = (173, 216, 230), (139, 69, 19), (180, 100, 50), (205, 133, 63), (255, 255, 220), (100, 100, 100)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tower Defense - Final Edition")
clock = pygame.time.Clock()

try:
    font_main = pygame.font.SysFont("tahoma", 16, bold=True)
    font_small = pygame.font.SysFont("tahoma", 14, bold=True)
    font_large = pygame.font.SysFont("tahoma", 45, bold=True)
except:
    font_main = pygame.font.SysFont("Arial", 16, bold=True)
    font_small = pygame.font.SysFont("Arial", 14, bold=True)
    font_large = pygame.font.SysFont("Arial", 45, bold=True)

STATE_MENU, STATE_PLAYING, STATE_DIFFICULTY, STATE_PAUSED, STATE_WON, STATE_LOST = "MENU", "PLAYING", "DIFFICULTY", "PAUSED", "WON", "LOST"

# ==========================================
# 2. HÀM TIỆN ÍCH
# ==========================================
def load_image_safe(path: str, size: Tuple[int, int]) -> pygame.Surface:
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    except:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill((random.randint(50, 200), random.randint(50, 200), random.randint(50, 200), 180))
        pygame.draw.rect(surf, BLACK, surf.get_rect(), 2, border_radius=5)
        return surf

def draw_text_with_shadow(surface, text, font, color, x, y, center=False):
    txt_surf = font.render(text, True, color)
    shadow_surf = font.render(text, True, BLACK)
    if center: x -= txt_surf.get_width() // 2; y -= txt_surf.get_height() // 2
    surface.blit(shadow_surf, (x + 2, y + 2))
    surface.blit(txt_surf, (x, y))

def draw_interactive_button(surface, rect, text, font, mouse_pos, is_active=False):
    is_hovered = rect.collidepoint(mouse_pos)
    bg_color = GREEN if is_active else (LIGHT_BROWN if is_hovered else BROWN)
    pygame.draw.rect(surface, bg_color, rect, border_radius=10)
    pygame.draw.rect(surface, GOLD if is_active else BLACK, rect, 3, border_radius=10)
    draw_text_with_shadow(surface, text, font, WHITE, rect.centerx, rect.centery, center=True)

def draw_stat_tooltip(surface, x, y, data):
    width, height = 180, 110
    tt_rect = pygame.Rect(x + 15, y - height - 10, width, height)
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 220))
    surface.blit(overlay, (tt_rect.x, tt_rect.y))
    pygame.draw.rect(surface, GOLD, tt_rect, 2, border_radius=5)
    draw_text_with_shadow(surface, f"--- {data['name']} ---", font_small, GOLD, tt_rect.x + 10, tt_rect.y + 10)
    draw_text_with_shadow(surface, f"Giá: {data['cost']}", font_small, WHITE, tt_rect.x + 10, tt_rect.y + 35)
    if "hp" in data:
        draw_text_with_shadow(surface, f"HP: {data['hp']} | Dame: {data['dmg']}", font_small, WHITE, tt_rect.x + 10, tt_rect.y + 55)
        draw_text_with_shadow(surface, f"Tầm: {data['range']}", font_small, WHITE, tt_rect.x + 10, tt_rect.y + 75)
    else:
        draw_text_with_shadow(surface, f"Dame: {data['dmg']} | CD: {data['cd']}", font_small, WHITE, tt_rect.x + 10, tt_rect.y + 55)
        draw_text_with_shadow(surface, f"Tầm bắn: {data['range']}", font_small, WHITE, tt_rect.x + 10, tt_rect.y + 75)

# ==========================================
# 3. DỮ LIỆU
# ==========================================
IMG_BASE_P = load_image_safe("castle_blue.png", (100, 180))
IMG_BASE_E = load_image_safe("castle_red.png", (100, 180))

DIFFICULTY_SETTINGS = {
    "Dễ": {"money": 800, "spawn_rate": 150},
    "Bình thường": {"money": 400, "spawn_rate": 100},
    "Khó": {"money": 200, "spawn_rate": 60}
}

TROOP_DATA = [
    {"name": "Kiếm", "cost": 20, "hp": 120, "dmg": 15, "speed": 2.2, "range": 35, "img": "knight_blue.png", "img_e": "goblin_red.png"},
    {"name": "Súng", "cost": 65, "hp": 80, "dmg": 35, "speed": 1.8, "range": 200, "img": "archer_blue.png", "img_e": "mage_red.png"},
    {"name": "Vàng", "cost": 150, "hp": 400, "dmg": 8, "speed": 1.0, "range": 40, "img": "golem_blue.png", "img_e": "troll_red.png"}
]

TOWER_DATA = [
    {"name": "Cung", "cost": 250, "range": 250, "dmg": 20, "cd": 40, "hp": 500, "img": "tower_wood.png", "color": (139, 69, 19)},
    {"name": "Phép", "cost": 500, "range": 350, "dmg": 70, "cd": 100, "hp": 400, "img": "tower_crystal.png", "color": (128, 0, 128)},
    {"name": "Pháo", "cost": 750, "range": 300, "dmg": 50, "cd": 70, "hp": 800, "img": "tower_cannon.png", "color": (50, 50, 50)}
]

# ==========================================
# 4. THỰC THỂ
# ==========================================
class FloatingText:
    def __init__(self, text, x, y, color):
        self.text, self.x, self.y, self.color, self.timer = text, x, y, color, 40
    def update(self): self.y -= 1.5; self.timer -= 1
    def draw(self, surface): draw_text_with_shadow(surface, self.text, font_main, self.color, int(self.x), int(self.y), center=True)

class Base:
    def __init__(self, x, is_player):
        self.x, self.y, self.is_player, self.hp, self.max_hp = x, 450, is_player, 2000.0, 2000.0
        self.image = IMG_BASE_P if is_player else IMG_BASE_E
    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y - 180))
        bar_x = 20 if self.is_player else WIDTH - 220
        pygame.draw.rect(surface, (50, 50, 50), (bar_x, 20, 200, 22), border_radius=5)
        hp_ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, GREEN if hp_ratio > 0.4 else RED, (bar_x, 20, int(200 * hp_ratio), 22), border_radius=5)
        draw_text_with_shadow(surface, f"{int(self.hp)}/{int(self.max_hp)}", font_small, WHITE, bar_x + 100, 31, center=True)

class Troop:
    def __init__(self, x, is_player, stats):
        self.x, self.y, self.is_player, self.hp, self.max_hp = x, 435.0, is_player, stats["hp"], stats["hp"]
        self.dmg, self.range, self.speed, self.cd, self.current_cd = stats["dmg"], stats["range"], stats["speed"] if is_player else -stats["speed"], 60, 0
        img_path = stats["img"] if is_player else stats["img_e"]
        raw_img = load_image_safe(img_path, (50, 50))
        self.img = raw_img if is_player else pygame.transform.flip(raw_img, True, False)
    def move(self, target, floating_texts):
        if target:
            if self.current_cd <= 0:
                target.hp -= self.dmg
                floating_texts.append(FloatingText(f"-{int(self.dmg)}", target.x, target.y - 50, RED))
                self.current_cd = self.cd
            else: self.current_cd -= 1
        else: self.x += self.speed
    def draw(self, surface):
        surface.blit(self.img, (int(self.x - 25), int(self.y - 40)))
        pygame.draw.rect(surface, BLACK, (self.x - 21, self.y - 56, 42, 6))
        hp_ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, GREEN if hp_ratio > 0.3 else RED, (self.x - 20, self.y - 55, int(40 * hp_ratio), 4))

class Tower:
    def __init__(self, x, stats, is_player):
        self.x, self.y, self.is_player = x, 450, is_player
        self.range, self.dmg, self.cd, self.hp, self.max_hp, self.color = stats["range"], stats["dmg"], stats["cd"], stats.get("hp", 500), stats.get("hp", 500), stats["color"]
        self.current_cd = 0
        raw_img = load_image_safe(stats["img"], (60, 110))
        self.img = raw_img if is_player else pygame.transform.flip(raw_img, True, False)
    def draw(self, surface):
        surface.blit(self.img, (self.x - 30, self.y - 110))
        bar_y = self.y - 120
        pygame.draw.rect(surface, BLACK, (self.x - 26, bar_y - 1, 52, 6))
        hp_ratio = max(0.0, self.hp / self.max_hp)
        pygame.draw.rect(surface, GREEN if hp_ratio > 0.3 else RED, (self.x - 25, bar_y, int(50 * hp_ratio), 4))

# ==========================================
# 5. VÒNG LẶP CHÍNH
# ==========================================
def main():
    game_state, current_diff = STATE_MENU, "Bình thường"
    p_money, e_money, p_base, e_base, troops, towers, f_texts = 0, 0, None, None, [], [], []
    enemy_timer, passive_timer, player_summon_cd = 0, 0, 0
    show_m_linh, show_m_tru, selected_tower = False, False, None

    ui_menu = {"CHƠI MỚI": pygame.Rect(WIDTH//2 - 120, 250, 240, 55), "ĐỘ KHÓ": pygame.Rect(WIDTH//2 - 120, 320, 240, 55), "THOÁT": pygame.Rect(WIDTH//2 - 120, 390, 240, 55)}
    ui_diff = {"Dễ": pygame.Rect(WIDTH//2 - 120, 200, 240, 55), "Bình thường": pygame.Rect(WIDTH//2 - 120, 270, 240, 55), "Khó": pygame.Rect(WIDTH//2 - 120, 340, 240, 55)}
    ui_pause = {"Tiếp tục": pygame.Rect(WIDTH//2 - 120, 250, 240, 55), "Về Menu": pygame.Rect(WIDTH//2 - 120, 320, 240, 55)}
    ui_end = {"CHƠI LẠI": pygame.Rect(WIDTH//2 - 120, 320, 240, 55), "MENU CHÍNH": pygame.Rect(WIDTH//2 - 120, 390, 240, 55)}
    btn_linh, btn_tru, btn_pause = pygame.Rect(20, 500, 80, 80), pygame.Rect(120, 500, 80, 80), pygame.Rect(WIDTH - 60, 15, 40, 40)

    def reset():
        nonlocal p_money, e_money, p_base, e_base, troops, towers, f_texts, enemy_timer, passive_timer, player_summon_cd
        p_money = e_money = DIFFICULTY_SETTINGS[current_diff]["money"]
        p_base, e_base = Base(20, True), Base(WIDTH - 120, False)
        troops.clear(); towers.clear(); f_texts.clear(); enemy_timer = passive_timer = player_summon_cd = 0
    reset()

    while True:
        m_pos = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.MOUSEBUTTONDOWN:
                if game_state == STATE_MENU and ev.button == 1:
                    if ui_menu["CHƠI MỚI"].collidepoint(m_pos): reset(); game_state = STATE_PLAYING
                    elif ui_menu["ĐỘ KHÓ"].collidepoint(m_pos): game_state = STATE_DIFFICULTY
                    elif ui_menu["THOÁT"].collidepoint(m_pos): pygame.quit(); sys.exit()
                elif game_state == STATE_DIFFICULTY and ev.button == 1:
                    for d_n, d_r in ui_diff.items():
                        if d_r.collidepoint(m_pos): current_diff = d_n; game_state = STATE_MENU
                elif game_state == STATE_PAUSED and ev.button == 1:
                    if ui_pause["Tiếp tục"].collidepoint(m_pos): game_state = STATE_PLAYING
                    elif ui_pause["Về Menu"].collidepoint(m_pos): game_state = STATE_MENU
                elif game_state in [STATE_WON, STATE_LOST] and ev.button == 1:
                    if ui_end["CHƠI LẠI"].collidepoint(m_pos): reset(); game_state = STATE_PLAYING
                    elif ui_end["MENU CHÍNH"].collidepoint(m_pos): game_state = STATE_MENU
                elif game_state == STATE_PLAYING:
                    if ev.button == 3: selected_tower = None; show_m_linh = show_m_tru = False
                    elif ev.button == 1:
                        if btn_pause.collidepoint(m_pos): game_state = STATE_PAUSED; continue
                        if selected_tower:
                            if m_pos[1] < 450 and m_pos[0] < WIDTH // 2 - 20 and p_money >= selected_tower["cost"]:
                                towers.append(Tower(m_pos[0], selected_tower, True)); p_money -= selected_tower["cost"]; selected_tower = None
                            continue
                        clicked_sub = False
                        if show_m_linh:
                            for i, d in enumerate(TROOP_DATA):
                                if pygame.Rect(30 + i * 90, 435, 80, 45).collidepoint(m_pos):
                                    clicked_sub = True
                                    if p_money >= d["cost"] and player_summon_cd <= 0:
                                        p_money -= d["cost"]; troops.append(Troop(p_base.x + 100, True, d))
                                        # ĐẶT THỜI GIAN COOLDOWN LÀ 90 FRAMES (1.5 GIÂY)
                                        player_summon_cd = 90
                        if show_m_tru:
                            for i, d in enumerate(TOWER_DATA):
                                if pygame.Rect(130 + i * 90, 435, 80, 45).collidepoint(m_pos):
                                    clicked_sub = True; selected_tower = d; show_m_tru = False
                        if not clicked_sub:
                            if btn_linh.collidepoint(m_pos): show_m_linh, show_m_tru = not show_m_linh, False
                            elif btn_tru.collidepoint(m_pos): show_m_tru, show_m_linh = not show_m_tru, False
                            else: show_m_linh = show_m_tru = False

        if game_state == STATE_PLAYING:
            if player_summon_cd > 0: player_summon_cd -= 1
            passive_timer += 1
            if passive_timer >= 60: p_money += 15; e_money += 20; passive_timer = 0
            for ft in f_texts[:]:
                ft.update()
                if ft.timer <= 0: f_texts.remove(ft)
            enemy_timer += 1
            if enemy_timer > DIFFICULTY_SETTINGS[current_diff]["spawn_rate"]:
                act = random.choices(["troop", "tower"], weights=[80, 20])[0]
                if act == "troop":
                    aff = [t for t in TROOP_DATA if t["cost"] <= e_money]
                    if aff: d = random.choice(aff); e_money -= d["cost"]; troops.append(Troop(e_base.x, False, d))
                else:
                    aff = [t for t in TOWER_DATA if t["cost"] <= e_money]
                    if aff and sum(1 for tw in towers if not tw.is_player) < 4:
                        d = random.choice(aff); e_money -= d["cost"]; towers.append(Tower(random.randint(WIDTH//2+50, e_base.x-50), d, False))
                enemy_timer = 0
            for tw in towers[:]:
                if tw.hp <= 0: towers.remove(tw); continue
                if tw.current_cd > 0: tw.current_cd -= 1
                else:
                    for t in troops:
                        if tw.is_player != t.is_player and abs(tw.x - t.x) < tw.range:
                            pygame.draw.line(screen, tw.color, (tw.x, tw.y-80), (t.x, t.y), 4)
                            t.hp -= tw.dmg; tw.current_cd = tw.cd; break
            for t in troops[:]:
                target = None
                for o in troops:
                    if t.is_player != o.is_player and abs(t.x - o.x) < t.range + 10: target = o; break
                if not target:
                    for tw in towers:
                        if t.is_player != tw.is_player and abs(t.x - tw.x) < t.range + 30: target = tw; break
                if not target:
                    if t.is_player and abs(t.x - e_base.x) < t.range + 20: target = e_base
                    elif not t.is_player and abs(t.x - p_base.x - 100) < t.range + 20: target = p_base
                t.move(target, f_texts)
                if t.hp <= 0:
                    rew = t.max_hp // 4
                    if not t.is_player: p_money += rew; f_texts.append(FloatingText(f"+{int(rew)}", t.x, t.y, GOLD))
                    else: e_money += rew
                    troops.remove(t)
            if p_base.hp <= 0: game_state = STATE_LOST
            elif e_base.hp <= 0: game_state = STATE_WON

        screen.fill(SKY_BLUE)
        if game_state == STATE_MENU:
            draw_text_with_shadow(screen, "TOWER DEFENSE", font_large, GOLD, WIDTH//2, 100, center=True)
            for n, r in ui_menu.items(): draw_interactive_button(screen, r, n, font_main, m_pos)
        elif game_state == STATE_DIFFICULTY:
            draw_text_with_shadow(screen, "CHỌN ĐỘ KHÓ", font_large, GOLD, WIDTH//2, 100, center=True)
            for n, r in ui_diff.items(): draw_interactive_button(screen, r, n, font_main, m_pos, n == current_diff)
        elif game_state in [STATE_PLAYING, STATE_PAUSED, STATE_WON, STATE_LOST]:
            pygame.draw.rect(screen, GROUND_COLOR, (0, 450, WIDTH, 150))
            pygame.draw.rect(screen, GREEN, (0, 450, WIDTH, 10))
            p_base.draw(screen); e_base.draw(screen)
            for tw in towers: tw.draw(screen)
            for t in troops: t.draw(screen)
            for ft in f_texts: ft.draw(screen)
            
            if game_state == STATE_PLAYING:
                # HIỂN THỊ TẦM TRỤ KHI ĐANG CẦM TRỤ TRÊN TAY
                if selected_tower:
                    s = pygame.Surface((selected_tower["range"]*2, selected_tower["range"]*2), pygame.SRCALPHA)
                    pygame.draw.circle(s, (255,255,255,50), (selected_tower["range"], selected_tower["range"]), selected_tower["range"])
                    screen.blit(s, (m_pos[0]-selected_tower["range"], m_pos[1]-selected_tower["range"]))
                    img = load_image_safe(selected_tower["img"], (60, 110)); img.set_alpha(150); screen.blit(img, (m_pos[0]-30, m_pos[1]-110))
                    draw_text_with_shadow(screen, "Chuột phải để hủy", font_small, WHITE, m_pos[0], m_pos[1] + 20, center=True)

                draw_interactive_button(screen, btn_pause, "||", font_main, m_pos)
                draw_text_with_shadow(screen, f"Tiền: {int(p_money)}", font_large, GOLD, 40, 60)
                
                for r, txt in [(btn_linh, "Lính"), (btn_tru, "Trụ")]:
                    pygame.draw.ellipse(screen, LIGHT_BROWN if r.collidepoint(m_pos) else BROWN, r)
                    draw_text_with_shadow(screen, txt, font_main, GOLD, r.centerx, r.centery, center=True)
                
                h_d = None
                
                # VẼ MENU LÍNH VÀ XỬ LÝ GIAO DIỆN COOLDOWN
                if show_m_linh:
                    for i, d in enumerate(TROOP_DATA):
                        r = pygame.Rect(30 + i*90, 435, 80, 45)
                        
                        # NẾU ĐANG TRONG THỜI GIAN CD
                        if player_summon_cd > 0:
                            pygame.draw.rect(screen, GRAY, r, border_radius=10)
                            pygame.draw.rect(screen, BLACK, r, 2, border_radius=10)
                            # Hiển thị số giây còn lại (chỉ lấy 1 số thập phân)
                            time_left = player_summon_cd / FPS
                            draw_text_with_shadow(screen, f"{time_left:.1f}s", font_small, WHITE, r.centerx, r.centery, center=True)
                        else:
                            draw_interactive_button(screen, r, d["name"], font_small, m_pos)
                            
                        # Chỉ hiện Tooltip khi hover và KHÔNG bị dính Cooldown
                        if r.collidepoint(m_pos) and player_summon_cd <= 0: h_d = d
                
                if show_m_tru:
                    for i, d in enumerate(TOWER_DATA):
                        r = pygame.Rect(130 + i*90, 435, 80, 45)
                        draw_interactive_button(screen, r, d["name"], font_small, m_pos)
                        if r.collidepoint(m_pos): h_d = d
                
                if h_d: draw_stat_tooltip(screen, m_pos[0], m_pos[1], h_d)
            
            if game_state in [STATE_PAUSED, STATE_WON, STATE_LOST]:
                ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); ov.fill((0,0,0,180)); screen.blit(ov, (0,0))
                if game_state == STATE_PAUSED:
                    draw_text_with_shadow(screen, "TẠM DỪNG", font_large, GOLD, WIDTH//2, 120, center=True)
                    for n, r in ui_pause.items(): draw_interactive_button(screen, r, n, font_main, m_pos)
                elif game_state == STATE_WON:
                    draw_text_with_shadow(screen, "CHIẾN THẮNG!", font_large, GREEN, WIDTH//2, 150, center=True)
                    for n, r in ui_end.items(): draw_interactive_button(screen, r, n, font_main, m_pos)
                elif game_state == STATE_LOST:
                    draw_text_with_shadow(screen, "THẤT BẠI!", font_large, RED, WIDTH//2, 150, center=True)
                    for n, r in ui_end.items(): draw_interactive_button(screen, r, n, font_main, m_pos)

        pygame.display.flip(); clock.tick(FPS)

if __name__ == "__main__": main()
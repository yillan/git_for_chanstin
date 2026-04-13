import pygame
import random
import sys
import os

# 初始化 pygame
pygame.init()

# 屏幕尺寸
WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chanstin 的跑酷游戏")

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
BLUE = (50, 50, 255)
GROUND_COLOR = (100, 100, 100)

# 加载支持中文的字体
def get_chinese_font(size):
    # 尝试加载常见的 Windows 中文字体
    fonts = ['microsoftyahei', 'simhei', 'simsun']
    for f in fonts:
        try:
            return pygame.font.SysFont(f, size)
        except:
            continue
    # 备选：使用系统默认字体
    return pygame.font.Font(None, size)

font = get_chinese_font(36)
large_font = get_chinese_font(48)

# 尝试加载全局障碍物图片
obstacle_img_source = None
if os.path.exists("obstacle.png"):
    try:
        obstacle_img_source = pygame.image.load("obstacle.png").convert_alpha()
    except Exception as e:
        print(f"障碍物图片加载失败: {e}")

# 尝试加载开场图片
start_screen_img = None
if os.path.exists("start_bg.png"):
    try:
        start_screen_img = pygame.image.load("start_bg.png").convert()
        # 缩小为屏幕大小的四分之一 (宽高各一半)
        start_screen_img = pygame.transform.scale(start_screen_img, (WIDTH // 2, HEIGHT // 2))
    except Exception as e:
        print(f"开场图片加载失败: {e}")
elif os.path.exists("start_bg.jpg"):
    try:
        start_screen_img = pygame.image.load("start_bg.jpg").convert()
        start_screen_img = pygame.transform.scale(start_screen_img, (WIDTH // 2, HEIGHT // 2))
    except Exception as e:
        print(f"开场图片加载失败: {e}")

class Player:
    def __init__(self):
        # 默认基础高度，用于计算重力和跳跃，实际绘制尺寸根据图片等比缩放
        self.base_height = 100 
        
        self.vel_y = 0
        self.gravity = 0.8
        # 因为障碍物变大了，需要增加跳跃的初始速度（更强力的跳跃）
        self.jump_power = -17
        
        self.is_jumping = False
        self.is_ducking = False
        
        # 尝试加载玩家提供的图片
        self.image = None
        self.duck_image = None
        
        # 默认尺寸，如果没有图片就用这个
        self.width = 60
        self.height = self.base_height
        
        if os.path.exists("character.png"):
            try:
                original_image = pygame.image.load("character.png").convert_alpha()
                # 保持图片的原始比例，以 base_height 为基准缩放
                img_w, img_h = original_image.get_size()
                scale_ratio = self.base_height / img_h
                self.width = int(img_w * scale_ratio)
                self.height = self.base_height
                
                # 正常站立的图片，等比例缩放
                self.image = pygame.transform.smoothscale(original_image, (self.width, self.height))
                
                # 趴下的图片（高度减半，但宽度保持不变，或者只截取上半身避免被压扁得太难看）
                # 这里我们稍微缩放高度到 60%，宽度稍微增加一点，模拟蹲下身体变宽的效果，而不是硬生生压扁一半
                duck_h = int(self.height * 0.6)
                duck_w = int(self.width * 1.1)
                self.duck_image = pygame.transform.smoothscale(original_image, (duck_w, duck_h))
            except Exception as e:
                print(f"图片加载失败: {e}")
                
        self.x = 100
        self.y = HEIGHT - 50 - self.height
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def jump(self):
        if not self.is_jumping:
            self.vel_y = self.jump_power
            self.is_jumping = True
            # 如果在跳跃时处于趴下状态，先恢复站立
            if self.is_ducking:
                self.stand()

    def duck(self):
        if not self.is_jumping and not self.is_ducking:
            self.is_ducking = True
            self.rect.height = self.height // 2
            self.rect.y = HEIGHT - 50 - self.rect.height

    def stand(self):
        if self.is_ducking:
            self.is_ducking = False
            self.rect.height = self.height
            if not self.is_jumping:
                self.rect.y = HEIGHT - 50 - self.rect.height

    def update(self):
        # 应用重力
        self.vel_y += self.gravity
        self.rect.y += self.vel_y

        # 地面碰撞检测
        if self.rect.bottom >= HEIGHT - 50:
            self.rect.bottom = HEIGHT - 50
            self.is_jumping = False
            self.vel_y = 0

    def draw(self, surface):
        # 添加伪 3D 阴影（随高度变化而变化）
        shadow_width = self.width - 10
        shadow_height = 15
        
        if self.is_jumping:
            # 跳跃时，阴影变小、变淡
            jump_height = (HEIGHT - 50 - self.height) - self.rect.y
            shadow_width = max(20, self.width - 10 - jump_height // 3)
            shadow_height = max(5, 15 - jump_height // 10)
            shadow_color = (150, 150, 150)
        else:
            shadow_color = (80, 80, 80)
            
        shadow_rect = pygame.Rect(0, 0, shadow_width, shadow_height)
        shadow_rect.centerx = self.rect.centerx
        shadow_rect.centery = HEIGHT - 45 # 阴影固定在地面上
        
        # 绘制椭圆阴影
        shadow_surface = pygame.Surface((shadow_width, shadow_height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, shadow_color + (128,), (0, 0, shadow_width, shadow_height))
        surface.blit(shadow_surface, shadow_rect.topleft)

        # 绘制角色本身
        if self.image:
            if self.is_ducking:
                surface.blit(self.duck_image, (self.rect.x, self.rect.y))
            else:
                surface.blit(self.image, (self.rect.x, self.rect.y))
        else:
            pygame.draw.rect(surface, BLUE, self.rect)

class Obstacle:
    def __init__(self, speed):
        self.speed = speed
        self.x = WIDTH
        self.type = random.choice(['low', 'high'])
        
        # 调整为适中的大小：90~110，既能看清文字，又不会大到跳不过去
        self.height = random.randint(90, 110)
        self.width = self.height
        
        if obstacle_img_source:
            img_w, img_h = obstacle_img_source.get_size()
            self.width = int((img_w / img_h) * self.height)
            self.image = pygame.transform.smoothscale(obstacle_img_source, (self.width, self.height))
        else:
            self.image = None
            
        if self.type == 'low':
            # 地面障碍物
            self.y = HEIGHT - 50 - self.height
        else:
            # 悬空障碍物高度精确计算：
            # 玩家站立时头部最高点 Y坐标在 HEIGHT - 50 - 100 = HEIGHT - 150
            # 玩家趴下时头部最高点 Y坐标在 HEIGHT - 50 - 60 = HEIGHT - 110
            # 所以悬空障碍物底部只要在 HEIGHT - 110 到 HEIGHT - 150 之间即可
            # 我们把障碍物底部设在 HEIGHT - 130，这样不趴下必定撞到头部，趴下就能完美躲过
            self.y = HEIGHT - 130 - self.height

        # 设置较小的实际碰撞箱（Hitbox），因为心形边缘有空白和透明区域
        # 大幅增加游戏容错率，不用担心“擦边死”
        hitbox_w = int(self.width * 0.7)
        hitbox_h = int(self.height * 0.7)
        self.offset_x = (self.width - hitbox_w) // 2
        self.offset_y = (self.height - hitbox_h) // 2
        
        if self.type == 'low':
            # 地面障碍物，碰撞箱偏下（贴地）
            self.rect = pygame.Rect(self.x + self.offset_x, self.y + self.height - hitbox_h, hitbox_w, hitbox_h)
        else:
            # 悬空障碍物，碰撞箱居中偏上
            self.rect = pygame.Rect(self.x + self.offset_x, self.y + self.offset_y, hitbox_w, hitbox_h)

    def update(self):
        self.x -= self.speed
        self.rect.x = self.x + self.offset_x

    def draw(self, surface):
        if self.image:
            # 渲染图片使用真实的 x, y 坐标，使其看起来很大
            surface.blit(self.image, (self.x, self.y))
        else:
            pygame.draw.rect(surface, RED, self.rect)

def main():
    clock = pygame.time.Clock()
    player = Player()
    obstacles = []
    
    spawn_timer = 0
    game_speed = 6
    score = 0
    
    # 游戏状态：'start', 'playing', 'game_over'
    game_state = 'start'

    running = True
    while running:
        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                if game_state == 'start':
                    # 任意键开始游戏
                    game_state = 'playing'
                elif game_state == 'playing':
                    if event.key == pygame.K_UP:
                        player.jump()
                    elif event.key == pygame.K_DOWN:
                        player.duck()
                elif game_state == 'game_over':
                    if event.key == pygame.K_SPACE:
                        # 重新开始游戏
                        player = Player()
                        obstacles = []
                        game_state = 'playing'
                        score = 0
                        game_speed = 6
                        spawn_timer = 0
                    
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN and game_state == 'playing':
                    player.stand()

        # 根据不同状态进行更新和绘制
        if game_state == 'start':
            # 背景填充
            screen.fill(WHITE)
            
            # 绘制开场图片（左上角）
            if start_screen_img:
                screen.blit(start_screen_img, (0, 0))
            
            # 绘制操作提示（右上角）
            # 我们将文字拆成两行以适应右上角空间
            controls_msg1 = "操作提示："
            controls_msg2 = "[↑] 跳跃躲避矮障碍"
            controls_msg3 = "[↓] 趴下躲避高障碍"
            # 稍微小一点的字体
            small_font = get_chinese_font(28)
            
            controls_surface1 = small_font.render(controls_msg1, True, BLACK)
            controls_surface2 = small_font.render(controls_msg2, True, BLUE)
            controls_surface3 = small_font.render(controls_msg3, True, BLUE)
            
            # 右上角定位，x坐标设为屏幕宽度的 3/4 处
            right_x = WIDTH * 3 / 4
            screen.blit(controls_surface1, controls_surface1.get_rect(center=(right_x, HEIGHT/4 - 40)))
            screen.blit(controls_surface2, controls_surface2.get_rect(center=(right_x, HEIGHT/4)))
            screen.blit(controls_surface3, controls_surface3.get_rect(center=(right_x, HEIGHT/4 + 40)))
            
            # 绘制开场文字（下半部分居中）
            title_msg = "小菜鸡，超过作者的分数可找作者领取一个奖品"
            title_surface = font.render(title_msg, True, RED)
            title_rect = title_surface.get_rect(center=(WIDTH/2, HEIGHT * 3/4 - 20))
            screen.blit(title_surface, title_rect)
            
            start_msg = "按 任意键 开始游戏"
            start_surface = font.render(start_msg, True, BLACK)
            # 添加闪烁效果
            if pygame.time.get_ticks() % 1000 < 500:
                start_rect = start_surface.get_rect(center=(WIDTH/2, HEIGHT * 3/4 + 40))
                screen.blit(start_surface, start_rect)
            
        elif game_state == 'playing':
            # 背景填充
            screen.fill(WHITE)
            
            # 绘制地面
            pygame.draw.rect(screen, GROUND_COLOR, (0, HEIGHT - 50, WIDTH, 50))
            
            player.update()

            # 生成障碍物
            spawn_timer += 1
            # 随着分数增加，生成频率和速度提升
            spawn_threshold = max(50, 100 - score)
            if spawn_timer > spawn_threshold:
                obstacles.append(Obstacle(game_speed))
                spawn_timer = 0
                game_speed += 0.1  # 速度递增

            # 更新和绘制障碍物，检测碰撞
            for obs in obstacles[:]:
                obs.update()
                
                # 移除屏幕外的障碍物并加分
                if obs.x + obs.width < 0:
                    obstacles.remove(obs)
                    score += 1
                
                # 碰撞检测
                if player.rect.colliderect(obs.rect):
                    game_state = 'game_over'

            # 绘制玩家和障碍物
            player.draw(screen)
            for obs in obstacles:
                obs.draw(screen)

            # 绘制分数
            score_text = font.render(f"得分: {score}", True, BLACK)
            screen.blit(score_text, (10, 10))

        elif game_state == 'game_over':
            # 游戏结束时保持最后的游戏画面
            # 背景填充
            screen.fill(WHITE)
            pygame.draw.rect(screen, GROUND_COLOR, (0, HEIGHT - 50, WIDTH, 50))
            player.draw(screen)
            for obs in obstacles:
                obs.draw(screen)
            score_text = font.render(f"得分: {score}", True, BLACK)
            screen.blit(score_text, (10, 10))
            
            # 绘制游戏结束文字
            game_over_msg = "chanstin泥小子还是做不到吗"
            text_surface = large_font.render(game_over_msg, True, RED)
            text_rect = text_surface.get_rect(center=(WIDTH/2, HEIGHT/2 - 20))
            screen.blit(text_surface, text_rect)
            
            restart_msg = "按 空格键 重新开始"
            restart_surface = font.render(restart_msg, True, BLACK)
            restart_rect = restart_surface.get_rect(center=(WIDTH/2, HEIGHT/2 + 40))
            screen.blit(restart_surface, restart_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()

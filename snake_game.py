import pygame
import random
import json
import os
import time
from datetime import datetime

# 初始化pygame
pygame.init()
pygame.mixer.init()

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (213, 50, 80)
GREEN = (0, 255, 0)
BLUE = (50, 153, 213)
YELLOW = (255, 255, 102)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
PINK = (255, 192, 203)
DARK_GREEN = (0, 100, 0)

# 游戏参数
BLOCK_SIZE = 20
WIDTH = 800
HEIGHT = 600
SCORE_BOARD_HEIGHT = 60

# 难度设置
DIFFICULTY_SETTINGS = {
    'easy': {'speed': 10, 'name': '简单', 'score_multiplier': 1},
    'medium': {'speed': 15, 'name': '中等', 'score_multiplier': 1.5},
    'hard': {'speed': 20, 'name': '困难', 'score_multiplier': 2},
    'expert': {'speed': 25, 'name': '专家', 'score_multiplier': 3}
}

# 关卡设置
LEVEL_SETTINGS = {
    1: {'speed_increase': 0, 'score_multiplier_bonus': 0, 'name': '新手'},
    2: {'speed_increase': 2, 'score_multiplier_bonus': 0.2, 'name': '初级'},
    3: {'speed_increase': 3, 'score_multiplier_bonus': 0.5, 'name': '中级'},
    4: {'speed_increase': 4, 'score_multiplier_bonus': 0.8, 'name': '高级'},
    5: {'speed_increase': 5, 'score_multiplier_bonus': 1.2, 'name': '大师'}
}

# 数据文件路径
DATA_FILE = os.path.join(os.path.dirname(__file__), 'game_data.json')


class GameData:
    """游戏数据管理类"""
    
    def __init__(self):
        self.high_score = 0
        self.games_played = 0
        self.total_score = 0
        self.best_level = 1
        self.game_history = []
        self.load_data()
    
    def load_data(self):
        """加载游戏数据"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.high_score = data.get('high_score', 0)
                    self.games_played = data.get('games_played', 0)
                    self.total_score = data.get('total_score', 0)
                    self.best_level = data.get('best_level', 1)
                    self.game_history = data.get('game_history', [])
            except (json.JSONDecodeError, IOError):
                self.reset_data()
        else:
            self.reset_data()
    
    def save_data(self):
        """保存游戏数据"""
        data = {
            'high_score': self.high_score,
            'games_played': self.games_played,
            'total_score': self.total_score,
            'best_level': self.best_level,
            'game_history': self.game_history[-10:]  # 只保留最近10条记录
        }
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except IOError:
            pass
    
    def reset_data(self):
        """重置游戏数据"""
        self.high_score = 0
        self.games_played = 0
        self.total_score = 0
        self.best_level = 1
        self.game_history = []
    
    def record_game(self, score, level, duration, difficulty):
        """记录一局游戏"""
        self.games_played += 1
        self.total_score += score
        
        if score > self.high_score:
            self.high_score = score
        
        if level > self.best_level:
            self.best_level = level
        
        game_record = {
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'score': score,
            'level': level,
            'duration': round(duration, 2),
            'difficulty': difficulty
        }
        self.game_history.append(game_record)
        self.save_data()


class Snake:
    """蛇类"""
    
    def __init__(self, color=GREEN, block_size=BLOCK_SIZE):
        self.block_size = block_size
        self.color = color
        self.head_color = DARK_GREEN
        self.reset()
    
    def reset(self):
        """重置蛇"""
        self.x = WIDTH / 2
        self.y = (HEIGHT - SCORE_BOARD_HEIGHT) / 2 + SCORE_BOARD_HEIGHT
        self.x_change = 0
        self.y_change = 0
        self.body = [
            [self.x, self.y],
            [self.x - self.block_size, self.y],
            [self.x - 2 * self.block_size, self.y]
        ]
        self.direction = 'right'  # right, left, up, down
    
    def move(self):
        """移动蛇"""
        self.x += self.x_change
        self.y += self.y_change
        
        # 更新身体
        self.body.insert(0, [self.x, self.y])
        self.body.pop()
    
    def grow(self):
        """蛇身增长"""
        # 在尾部添加一个新块
        tail = self.body[-1].copy()
        self.body.append(tail)
    
    def change_direction(self, direction):
        """改变方向"""
        if direction == 'left' and self.direction != 'right':
            self.x_change = -self.block_size
            self.y_change = 0
            self.direction = direction
        elif direction == 'right' and self.direction != 'left':
            self.x_change = self.block_size
            self.y_change = 0
            self.direction = direction
        elif direction == 'up' and self.direction != 'down':
            self.y_change = -self.block_size
            self.x_change = 0
            self.direction = direction
        elif direction == 'down' and self.direction != 'up':
            self.y_change = self.block_size
            self.x_change = 0
            self.direction = direction
    
    def draw(self, screen):
        """绘制蛇"""
        # 绘制蛇头
        pygame.draw.rect(screen, self.head_color, 
                         [self.body[0][0], self.body[0][1], 
                          self.block_size, self.block_size])
        
        # 绘制蛇身
        for segment in self.body[1:]:
            pygame.draw.rect(screen, self.color, 
                             [segment[0], segment[1], 
                              self.block_size, self.block_size])
    
    def check_collision(self):
        """检查碰撞"""
        # 检查墙壁碰撞
        if self.x >= WIDTH or self.x < 0 or \
           self.y >= HEIGHT or self.y < SCORE_BOARD_HEIGHT:
            return True
        
        # 检查自身碰撞
        for segment in self.body[1:]:
            if self.x == segment[0] and self.y == segment[1]:
                return True
        
        return False


class Food:
    """食物类"""
    
    def __init__(self, snake_body, color=RED, block_size=BLOCK_SIZE):
        self.block_size = block_size
        self.color = color
        self.special_color = GOLD = (255, 215, 0)
        self.is_special = False
        self.generate(snake_body)
    
    def generate(self, snake_body):
        """生成新食物"""
        # 随机位置，但不能在蛇身上
        max_x = (WIDTH - self.block_size) // self.block_size
        max_y = (HEIGHT - SCORE_BOARD_HEIGHT - self.block_size) // self.block_size
        
        while True:
            x = random.randrange(0, max_x) * self.block_size
            y = random.randrange(SCORE_BOARD_HEIGHT // self.block_size, max_y + SCORE_BOARD_HEIGHT // self.block_size) * self.block_size
            
            # 检查是否在蛇身上
            collision = False
            for segment in snake_body:
                if x == segment[0] and y == segment[1]:
                    collision = True
                    break
            
            if not collision:
                self.x = x
                self.y = y
                # 20%概率生成特殊食物
                self.is_special = random.random() < 0.2
                break
    
    def draw(self, screen):
        """绘制食物"""
        color = self.special_color if self.is_special else self.color
        pygame.draw.rect(screen, color, 
                         [self.x, self.y, self.block_size, self.block_size])


class GameEffect:
    """游戏特效类"""
    
    def __init__(self):
        self.particles = []
        self.background_offset = 0
        self.background_colors = [
            (30, 30, 40),
            (35, 35, 45),
            (40, 40, 50)
        ]
    
    def update_background(self, score, level):
        """更新背景特效"""
        self.background_offset = (self.background_offset + 0.5) % 100
        
        # 根据分数和关卡调整背景颜色
        intensity = min(score / 100 + level * 5, 50)
        r = int(30 + intensity)
        g = int(30 + intensity * 0.5)
        b = int(40 + intensity * 0.3)
        
        self.background_colors = [
            (r, g, b),
            (r + 5, g + 5, b + 5),
            (r + 10, g + 10, b + 10)
        ]
    
    def draw_background(self, screen):
        """绘制动态背景"""
        # 绘制渐变背景
        for y in range(SCORE_BOARD_HEIGHT, HEIGHT, 20):
            offset = int((y - SCORE_BOARD_HEIGHT + self.background_offset) % 60 / 20)
            color = self.background_colors[offset]
            pygame.draw.rect(screen, color, [0, y, WIDTH, 20])
        
        # 绘制网格线
        for x in range(0, WIDTH, BLOCK_SIZE):
            pygame.draw.line(screen, (50, 50, 60), (x, SCORE_BOARD_HEIGHT), (x, HEIGHT), 1)
        for y in range(SCORE_BOARD_HEIGHT, HEIGHT, BLOCK_SIZE):
            pygame.draw.line(screen, (50, 50, 60), (0, y), (WIDTH, y), 1)
    
    def add_particle(self, x, y, color):
        """添加粒子效果"""
        for _ in range(5):
            particle = {
                'x': x,
                'y': y,
                'vx': random.uniform(-3, 3),
                'vy': random.uniform(-3, 3),
                'life': 30,
                'color': color
            }
            self.particles.append(particle)
    
    def update_particles(self):
        """更新粒子效果"""
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def draw_particles(self, screen):
        """绘制粒子效果"""
        for particle in self.particles:
            alpha = particle['life'] / 30
            size = int(4 * alpha)
            color = particle['color']
            
            # 绘制半透明粒子
            surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, 
                             (color[0], color[1], color[2], int(255 * alpha)),
                             (size, size), size)
            screen.blit(surface, (particle['x'] - size, particle['y'] - size))


class GameNotification:
    """游戏提示模块"""
    
    def __init__(self):
        self.notifications = []
    
    def add_notification(self, message, notification_type='info', duration=2000):
        """添加提示"""
        notification = {
            'message': message,
            'type': notification_type,  # 'info', 'success', 'warning', 'danger'
            'start_time': pygame.time.get_ticks(),
            'duration': duration,
            'alpha': 255
        }
        self.notifications.append(notification)
    
    def update(self):
        """更新提示"""
        current_time = pygame.time.get_ticks()
        for notification in self.notifications[:]:
            elapsed = current_time - notification['start_time']
            
            # 计算透明度
            if elapsed < 200:
                # 淡入
                notification['alpha'] = int(255 * (elapsed / 200))
            elif elapsed > notification['duration'] - 200:
                # 淡出
                remaining = notification['duration'] - elapsed
                notification['alpha'] = int(255 * (remaining / 200))
            
            # 移除过期提示
            if elapsed >= notification['duration']:
                self.notifications.remove(notification)
    
    def draw(self, screen, font):
        """绘制提示"""
        screen_width = WIDTH
        y_offset = 100
        
        for notification in self.notifications:
            # 设置颜色
            colors = {
                'info': BLUE,
                'success': GREEN,
                'warning': ORANGE,
                'danger': RED
            }
            color = colors.get(notification['type'], WHITE)
            
            # 渲染文字
            text = font.render(notification['message'], True, color)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            
            # 创建半透明表面
            surface = pygame.Surface((text_rect.width + 20, text_rect.height + 10), pygame.SRCALPHA)
            surface.fill((0, 0, 0, int(180 * (notification['alpha'] / 255))))
            
            # 绘制背景和文字
            screen.blit(surface, (text_rect.x - 10, text_rect.y - 5))
            
            # 绘制文字（应用透明度）
            text_alpha = text.copy()
            text_alpha.fill((255, 255, 255, notification['alpha']), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(text_alpha, text_rect)
            
            y_offset += 40


class SnakeGame:
    """贪吃蛇游戏主类"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption('贪吃蛇经典游戏')
        
        # 字体
        try:
            self.font_small = pygame.font.SysFont("arial", 20)
            self.font_medium = pygame.font.SysFont("arial", 30)
            self.font_large = pygame.font.SysFont("arial", 50)
        except:
            # 如果系统字体不可用，使用默认字体
            self.font_small = pygame.font.Font(None, 20)
            self.font_medium = pygame.font.Font(None, 30)
            self.font_large = pygame.font.Font(None, 50)
        
        # 游戏数据
        self.game_data = GameData()
        
        # 游戏特效
        self.game_effect = GameEffect()
        
        # 游戏提示
        self.game_notification = GameNotification()
        
        # 游戏状态
        self.game_over = False
        self.game_close = False
        self.paused = False
        self.start_screen = True
        self.high_score_screen = False
        
        # 游戏参数
        self.difficulty = 'medium'
        self.score = 0
        self.level = 1
        self.game_start_time = 0
        self.pause_start_time = 0
        self.total_pause_time = 0
        
        # 游戏对象
        self.snake = None
        self.food = None
    
    def show_message(self, msg, color, y_displace=0, size='medium'):
        """显示消息"""
        if size == 'small':
            font = self.font_small
        elif size == 'large':
            font = self.font_large
        else:
            font = self.font_medium
        
        mesg = font.render(msg, True, color)
        text_rect = mesg.get_rect(center=(WIDTH / 2, HEIGHT / 2 + y_displace))
        self.screen.blit(mesg, text_rect)
    
    def draw_score_board(self):
        """绘制计分板"""
        # 绘制背景
        pygame.draw.rect(self.screen, (50, 50, 60), [0, 0, WIDTH, SCORE_BOARD_HEIGHT])
        pygame.draw.line(self.screen, (100, 100, 120), (0, SCORE_BOARD_HEIGHT), (WIDTH, SCORE_BOARD_HEIGHT), 2)
        
        # 计算游戏时间
        if not self.start_screen and not self.high_score_screen:
            if self.paused:
                current_time = self.pause_start_time
            else:
                current_time = time.time()
            
            game_duration = current_time - self.game_start_time - self.total_pause_time
            minutes = int(game_duration // 60)
            seconds = int(game_duration % 60)
            time_str = f"{minutes:02d}:{seconds:02d}"
        else:
            time_str = "00:00"
        
        # 绘制各项信息
        # 分数
        score_text = self.font_small.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 15))
        
        # 关卡
        level_text = self.font_small.render(f"关卡: {self.level} ({LEVEL_SETTINGS[self.level]['name']})", True, ORANGE)
        self.screen.blit(level_text, (150, 15))
        
        # 难度
        diff_text = self.font_small.render(f"难度: {DIFFICULTY_SETTINGS[self.difficulty]['name']}", True, PURPLE)
        self.screen.blit(diff_text, (320, 15))
        
        # 分数倍率
        multiplier = DIFFICULTY_SETTINGS[self.difficulty]['score_multiplier'] + LEVEL_SETTINGS[self.level]['score_multiplier_bonus']
        multi_text = self.font_small.render(f"倍率: x{multiplier:.1f}", True, GREEN)
        self.screen.blit(multi_text, (470, 15))
        
        # 时间
        time_text = self.font_small.render(f"时间: {time_str}", True, YELLOW)
        self.screen.blit(time_text, (600, 15))
        
        # 最高分
        high_text = self.font_small.render(f"最高分: {self.game_data.high_score}", True, PINK)
        self.screen.blit(high_text, (700, 15))
    
    def draw_start_screen(self):
        """绘制开始界面"""
        self.screen.fill(BLACK)
        
        self.show_message("贪吃蛇经典游戏", GREEN, -150, 'large')
        self.show_message("选择难度开始游戏", WHITE, -80)
        
        # 显示难度选项
        difficulties = list(DIFFICULTY_SETTINGS.keys())
        for i, diff in enumerate(difficulties):
            settings = DIFFICULTY_SETTINGS[diff]
            color = GREEN if diff == self.difficulty else WHITE
            y_pos = -30 + i * 40
            
            text = f"{i+1}. {settings['name']} (速度:{settings['speed']}, 倍率:x{settings['score_multiplier']})"
            mesg = self.font_small.render(text, True, color)
            text_rect = mesg.get_rect(center=(WIDTH / 2, HEIGHT / 2 + y_pos))
            self.screen.blit(mesg, text_rect)
        
        self.show_message("↑↓: 选择难度  Enter: 开始游戏", WHITE, 100)
        self.show_message("H: 查看历史最高分  Q: 退出", WHITE, 130)
    
    def draw_high_score_screen(self):
        """绘制最高分界面"""
        self.screen.fill(BLACK)
        
        self.show_message("游戏历史记录", ORANGE, -200, 'large')
        
        # 显示统计信息
        stats = [
            f"总游戏次数: {self.game_data.games_played}",
            f"总分数: {self.game_data.total_score}",
            f"最高分: {self.game_data.high_score}",
            f"最高关卡: {self.game_data.best_level}"
        ]
        
        for i, stat in enumerate(stats):
            mesg = self.font_small.render(stat, True, WHITE)
            text_rect = mesg.get_rect(center=(WIDTH / 2, HEIGHT / 2 - 100 + i * 30))
            self.screen.blit(mesg, text_rect)
        
        # 显示最近游戏记录
        self.show_message("最近游戏记录:", YELLOW, 20)
        
        if self.game_data.game_history:
            for i, record in enumerate(self.game_data.game_history[-5:]):
                text = f"{i+1}. {record['date']} - 分数:{record['score']} 关卡:{record['level']} 时间:{record['duration']}秒 难度:{record['difficulty']}"
                mesg = self.font_small.render(text, True, WHITE)
                text_rect = mesg.get_rect(center=(WIDTH / 2, HEIGHT / 2 + 60 + i * 25))
                self.screen.blit(mesg, text_rect)
        else:
            self.show_message("暂无游戏记录", WHITE, 60)
        
        self.show_message("按 B 键返回开始界面", GREEN, 200)
    
    def draw_game_over_screen(self):
        """绘制游戏结束界面"""
        self.game_effect.draw_background(self.screen)
        self.draw_score_board()
        
        self.show_message("游戏结束!", RED, -50, 'large')
        self.show_message(f"最终分数: {self.score}", WHITE, 20)
        self.show_message(f"到达关卡: {self.level}", WHITE, 50)
        
        if self.score >= self.game_data.high_score:
            self.show_message("新纪录!", GREEN, 80)
        
        self.show_message("C: 重新开始  Q: 退出", WHITE, 120)
    
    def draw_pause_screen(self):
        """绘制暂停界面"""
        self.game_effect.draw_background(self.screen)
        self.draw_score_board()
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # 半透明遮罩
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        self.show_message("游戏暂停", YELLOW, -20, 'large')
        self.show_message("按 P 键继续游戏", WHITE, 30)
    
    def check_level_up(self):
        """检查是否升级"""
        # 每获得100分升级
        new_level = min(self.score // 100 + 1, 5)
        
        if new_level > self.level:
            self.level = new_level
            self.game_notification.add_notification(
                f"恭喜! 升级到 {LEVEL_SETTINGS[self.level]['name']} 关卡!",
                'success',
                3000
            )
    
    def get_game_speed(self):
        """获取当前游戏速度"""
        base_speed = DIFFICULTY_SETTINGS[self.difficulty]['speed']
        level_bonus = LEVEL_SETTINGS[self.level]['speed_increase']
        return base_speed + level_bonus
    
    def get_score_multiplier(self):
        """获取分数倍率"""
        base_multiplier = DIFFICULTY_SETTINGS[self.difficulty]['score_multiplier']
        level_bonus = LEVEL_SETTINGS[self.level]['score_multiplier_bonus']
        return base_multiplier + level_bonus
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_close = True
            
            elif event.type == pygame.KEYDOWN:
                # 开始界面处理
                if self.start_screen:
                    if event.key == pygame.K_UP:
                        # 切换到上一个难度
                        diffs = list(DIFFICULTY_SETTINGS.keys())
                        current_idx = diffs.index(self.difficulty)
                        new_idx = (current_idx - 1) % len(diffs)
                        self.difficulty = diffs[new_idx]
                    
                    elif event.key == pygame.K_DOWN:
                        # 切换到下一个难度
                        diffs = list(DIFFICULTY_SETTINGS.keys())
                        current_idx = diffs.index(self.difficulty)
                        new_idx = (current_idx + 1) % len(diffs)
                        self.difficulty = diffs[new_idx]
                    
                    elif event.key == pygame.K_RETURN:
                        # 开始游戏
                        self.start_screen = False
                        self.start_game()
                    
                    elif event.key == pygame.K_h:
                        # 查看最高分
                        self.start_screen = False
                        self.high_score_screen = True
                    
                    elif event.key == pygame.K_q:
                        # 退出
                        self.game_close = True
                
                # 最高分界面处理
                elif self.high_score_screen:
                    if event.key == pygame.K_b:
                        self.high_score_screen = False
                        self.start_screen = True
                
                # 游戏结束界面处理
                elif self.game_over:
                    if event.key == pygame.K_c:
                        self.start_game()
                    elif event.key == pygame.K_q:
                        self.game_close = True
                
                # 游戏中处理
                else:
                    if event.key == pygame.K_LEFT:
                        self.snake.change_direction('left')
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction('right')
                    elif event.key == pygame.K_UP:
                        self.snake.change_direction('up')
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction('down')
                    elif event.key == pygame.K_p:
                        # 暂停/继续
                        self.paused = not self.paused
                        if self.paused:
                            self.pause_start_time = time.time()
                            self.game_notification.add_notification("游戏已暂停", 'warning')
                        else:
                            self.total_pause_time += time.time() - self.pause_start_time
                            self.game_notification.add_notification("游戏继续", 'info')
    
    def start_game(self):
        """开始游戏"""
        self.snake = Snake()
        self.food = Food(self.snake.body)
        self.score = 0
        self.level = 1
        self.game_over = False
        self.paused = False
        self.game_start_time = time.time()
        self.total_pause_time = 0
        self.game_notification.add_notification("游戏开始! 按方向键移动", 'info', 2000)
    
    def game_loop(self):
        """游戏主循环"""
        clock = pygame.time.Clock()
        
        while not self.game_close:
            self.handle_events()
            
            if self.start_screen:
                self.draw_start_screen()
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.high_score_screen:
                self.draw_high_score_screen()
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.game_over:
                self.draw_game_over_screen()
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.paused:
                self.draw_pause_screen()
                pygame.display.update()
                clock.tick(15)
                continue
            
            # 游戏逻辑
            self.snake.move()
            
            # 检查碰撞
            if self.snake.check_collision():
                self.game_over = True
                
                # 计算游戏时长
                game_duration = time.time() - self.game_start_time - self.total_pause_time
                
                # 记录游戏数据
                self.game_data.record_game(
                    self.score,
                    self.level,
                    game_duration,
                    DIFFICULTY_SETTINGS[self.difficulty]['name']
                )
                
                self.game_notification.add_notification("游戏结束! 按 C 重新开始", 'danger', 5000)
            
            # 检查是否吃到食物
            if self.snake.x == self.food.x and self.snake.y == self.food.y:
                # 蛇身增长
                self.snake.grow()
                
                # 计算得分
                points = 10
                if self.food.is_special:
                    points = 50
                
                score_multiplier = self.get_score_multiplier()
                earned_score = int(points * score_multiplier)
                self.score += earned_score
                
                # 添加粒子效果
                self.game_effect.add_particle(self.food.x + BLOCK_SIZE//2, 
                                               self.food.y + BLOCK_SIZE//2, 
                                               GOLD if self.food.is_special else RED)
                
                # 显示得分提示
                if self.food.is_special:
                    self.game_notification.add_notification(
                        f"吃到特殊食物! +{earned_score}分", 
                        'success'
                    )
                else:
                    self.game_notification.add_notification(
                        f"+{earned_score}分", 
                        'info',
                        1000
                    )
                
                # 检查升级
                self.check_level_up()
                
                # 生成新食物
                self.food.generate(self.snake.body)
            
            # 更新特效
            self.game_effect.update_background(self.score, self.level)
            self.game_effect.update_particles()
            
            # 更新提示
            self.game_notification.update()
            
            # 绘制
            self.game_effect.draw_background(self.screen)
            self.draw_score_board()
            self.snake.draw(self.screen)
            self.food.draw(self.screen)
            self.game_effect.draw_particles(self.screen)
            self.game_notification.draw(self.screen, self.font_small)
            
            pygame.display.update()
            
            # 控制游戏速度
            clock.tick(self.get_game_speed())
        
        pygame.quit()
        quit()


def main():
    """主函数"""
    game = SnakeGame()
    game.game_loop()


if __name__ == "__main__":
    main()
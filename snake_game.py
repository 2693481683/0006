import pygame
import random
import json
import os
import time
from datetime import datetime
from collections import deque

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
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)

# 游戏参数
DEFAULT_BLOCK_SIZE = 20
DEFAULT_WIDTH = 800
DEFAULT_HEIGHT = 600
SCORE_BOARD_HEIGHT = 60

# 全局常量（用于兼容旧代码）
WIDTH = DEFAULT_WIDTH
HEIGHT = DEFAULT_HEIGHT
BLOCK_SIZE = DEFAULT_BLOCK_SIZE

# 难度设置
DIFFICULTY_SETTINGS = {
    'easy': {'speed': 8, 'name': '简单', 'score_multiplier': 1, 'description': '适合新手入门'},
    'medium': {'speed': 12, 'name': '中等', 'score_multiplier': 1.5, 'description': '标准游戏难度'},
    'hard': {'speed': 18, 'name': '困难', 'score_multiplier': 2, 'description': '高手的挑战'},
    'expert': {'speed': 25, 'name': '专家', 'score_multiplier': 3, 'description': '极限速度挑战'}
}

# 关卡设置
LEVEL_SETTINGS = {
    1: {'speed_increase': 0, 'score_multiplier_bonus': 0, 'name': '新手村', 'goal': 100},
    2: {'speed_increase': 2, 'score_multiplier_bonus': 0.2, 'name': '初级赛道', 'goal': 250},
    3: {'speed_increase': 3, 'score_multiplier_bonus': 0.5, 'name': '中级迷宫', 'goal': 500},
    4: {'speed_increase': 4, 'score_multiplier_bonus': 0.8, 'name': '高级竞技场', 'goal': 800},
    5: {'speed_increase': 5, 'score_multiplier_bonus': 1.2, 'name': '大师殿堂', 'goal': 1200},
    6: {'speed_increase': 6, 'score_multiplier_bonus': 1.5, 'name': '传奇之路', 'goal': 1800},
    7: {'speed_increase': 7, 'score_multiplier_bonus': 2.0, 'name': '神话境界', 'goal': 2500}
}

# 游戏模式设置
GAME_MODES = {
    'classic': {'name': '经典模式', 'description': '传统贪吃蛇玩法，不断成长挑战最高分'},
    'timed': {'name': '限时挑战', 'description': '在限定时间内获得尽可能高的分数'},
    'obstacle': {'name': '障碍闯关', 'description': '穿越随机生成的障碍物，到达目标分数'},
    'endless': {'name': '无尽模式', 'description': '无限成长，挑战你的极限'},
    'story': {'name': '剧情模式', 'description': '跟随故事线完成关卡目标，解锁成就'}
}

# 道具设置
POWERUPS = {
    'speed': {'name': '加速', 'color': ORANGE, 'duration': 5000, 'description': '临时提升移动速度', 'symbol': '⚡'},
    'slow': {'name': '减速', 'color': BLUE, 'duration': 5000, 'description': '临时降低移动速度', 'symbol': '🐌'},
    'ghost': {'name': '穿墙', 'color': PURPLE, 'duration': 3000, 'description': '可以穿过墙壁和自身', 'symbol': '👻'},
    'invincible': {'name': '无敌', 'color': GOLD, 'duration': 5000, 'description': '免疫所有碰撞伤害', 'symbol': '🛡️'},
    'shrink': {'name': '缩小', 'color': PINK, 'duration': 0, 'description': '蛇身减少3节', 'symbol': '✨'},
    'double': {'name': '双倍', 'color': YELLOW, 'duration': 10000, 'description': '分数获得翻倍', 'symbol': '×2'},
    'magnet': {'name': '磁铁', 'color': CYAN, 'duration': 8000, 'description': '吸引附近的食物', 'symbol': '🧲'},
    'shield': {'name': '护盾', 'color': GREEN, 'duration': 0, 'description': '抵挡一次碰撞', 'symbol': '💎'},
    'bonus': {'name': '奖励', 'color': MAGENTA, 'duration': 0, 'description': '获得额外分数奖励', 'symbol': '🎁'}
}

# 主题皮肤设置
THEMES = {
    'classic': {
        'name': '经典绿',
        'background': [(30, 30, 40), (35, 35, 45), (40, 40, 50)],
        'snake_head': (0, 100, 0),
        'snake_body': (0, 255, 0),
        'food': (213, 50, 80),
        'grid': (50, 50, 60),
        'scoreboard': (50, 50, 60)
    },
    'ocean': {
        'name': '海洋蓝',
        'background': [(0, 50, 80), (0, 70, 100), (0, 90, 120)],
        'snake_head': (0, 100, 150),
        'snake_body': (0, 150, 200),
        'food': (255, 100, 100),
        'grid': (0, 100, 130),
        'scoreboard': (0, 60, 90)
    },
    'fire': {
        'name': '烈焰红',
        'background': [(50, 20, 0), (70, 30, 0), (90, 40, 0)],
        'snake_head': (200, 50, 0),
        'snake_body': (255, 100, 0),
        'food': (255, 255, 0),
        'grid': (100, 50, 0),
        'scoreboard': (80, 30, 0)
    },
    'forest': {
        'name': '森林绿',
        'background': [(20, 60, 20), (30, 80, 30), (40, 100, 40)],
        'snake_head': (0, 80, 0),
        'snake_body': (50, 150, 50),
        'food': (255, 50, 150),
        'grid': (40, 90, 40),
        'scoreboard': (30, 70, 30)
    },
    'neon': {
        'name': '霓虹紫',
        'background': [(20, 0, 30), (30, 0, 50), (40, 0, 70)],
        'snake_head': (150, 0, 200),
        'snake_body': (200, 0, 255),
        'food': (0, 255, 200),
        'grid': (60, 0, 80),
        'scoreboard': (40, 0, 60)
    }
}

# 成就系统
ACHIEVEMENTS = {
    'first_game': {'name': '初次尝试', 'description': '完成第一局游戏', 'icon': '🎮'},
    'score_100': {'name': '百分达人', 'description': '单局获得100分', 'icon': '💯'},
    'score_500': {'name': '五百分王', 'description': '单局获得500分', 'icon': '👑'},
    'score_1000': {'name': '千分传奇', 'description': '单局获得1000分', 'icon': '🏆'},
    'level_3': {'name': '晋级之路', 'description': '到达第3关', 'icon': '⭐'},
    'level_5': {'name': '大师之路', 'description': '到达第5关', 'icon': '🌟'},
    'level_7': {'name': '神话之路', 'description': '到达第7关', 'icon': '💫'},
    'powerup_collector': {'name': '道具收集者', 'description': '收集10个道具', 'icon': '🎁'},
    'long_snake': {'name': '长蛇之王', 'description': '蛇身达到20节', 'icon': '🐍'},
    'survivor': {'name': '生存专家', 'description': '单局游戏超过5分钟', 'icon': '⏰'},
    'all_themes': {'name': '时尚达人', 'description': '使用所有主题皮肤', 'icon': '🎨'},
    'all_modes': {'name': '全能玩家', 'description': '尝试所有游戏模式', 'icon': '🎯'},
    'no_powerups': {'name': '纯粹主义', 'description': '不使用任何道具获得200分', 'icon': '🎭'},
    'perfect_round': {'name': '完美一局', 'description': '单局不碰到任何障碍物获得300分', 'icon': '💎'},
    'speed_demon': {'name': '速度恶魔', 'description': '在专家难度下获得200分', 'icon': '🔥'}
}

# 数据文件路径
DATA_FILE = os.path.join(os.path.dirname(__file__), 'game_data.json')
SAVE_FILE = os.path.join(os.path.dirname(__file__), 'game_saves.json')


class SoundManager:
    """音效管理器"""
    
    def __init__(self):
        self.sounds = {}
        self.music_playing = False
        self.sound_enabled = True
        self.music_enabled = True
    
    def load_sound(self, name, sound_type='effect'):
        """加载音效"""
        # 由于没有实际音效文件，我们使用pygame的内置音效或跳过
        pass
    
    def play_sound(self, sound_name):
        """播放音效"""
        if not self.sound_enabled:
            return
        
        # 简单的音效模拟（实际项目中应该加载真实音效文件）
        try:
            # 尝试播放简单的蜂鸣声
            pass
        except:
            pass
    
    def play_background_music(self):
        """播放背景音乐"""
        if not self.music_enabled or self.music_playing:
            return
        
        # 实际项目中应该加载并播放背景音乐
        self.music_playing = True
    
    def stop_background_music(self):
        """停止背景音乐"""
        if self.music_playing:
            pygame.mixer.music.stop()
            self.music_playing = False
    
    def toggle_sound(self):
        """切换音效开关"""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled
    
    def toggle_music(self):
        """切换音乐开关"""
        self.music_enabled = not self.music_enabled
        if not self.music_enabled and self.music_playing:
            self.stop_background_music()
        return self.music_enabled


class PlayerProfile:
    """玩家资料"""
    
    def __init__(self, name="玩家"):
        self.name = name
        self.total_score = 0
        self.games_played = 0
        self.high_score = 0
        self.best_level = 1
        self.total_play_time = 0
        self.unlocked_achievements = []
        self.used_themes = ['classic']
        self.played_modes = ['classic']
        self.powerups_collected = 0
        self.longest_snake = 3
        self.join_date = datetime.now().strftime('%Y-%m-%d')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'name': self.name,
            'total_score': self.total_score,
            'games_played': self.games_played,
            'high_score': self.high_score,
            'best_level': self.best_level,
            'total_play_time': self.total_play_time,
            'unlocked_achievements': self.unlocked_achievements,
            'used_themes': self.used_themes,
            'played_modes': self.played_modes,
            'powerups_collected': self.powerups_collected,
            'longest_snake': self.longest_snake,
            'join_date': self.join_date
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建"""
        profile = cls(data.get('name', '玩家'))
        profile.total_score = data.get('total_score', 0)
        profile.games_played = data.get('games_played', 0)
        profile.high_score = data.get('high_score', 0)
        profile.best_level = data.get('best_level', 1)
        profile.total_play_time = data.get('total_play_time', 0)
        profile.unlocked_achievements = data.get('unlocked_achievements', [])
        profile.used_themes = data.get('used_themes', ['classic'])
        profile.played_modes = data.get('played_modes', ['classic'])
        profile.powerups_collected = data.get('powerups_collected', 0)
        profile.longest_snake = data.get('longest_snake', 3)
        profile.join_date = data.get('join_date', datetime.now().strftime('%Y-%m-%d'))
        return profile


class GameDataManager:
    """游戏数据管理器"""
    
    def __init__(self):
        self.players = {}
        self.current_player = "玩家1"
        self.global_high_scores = []
        self.game_saves = []
        self.load_data()
    
    def load_data(self):
        """加载游戏数据"""
        # 加载玩家数据
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                    # 加载玩家
                    players_data = data.get('players', {})
                    for name, player_data in players_data.items():
                        self.players[name] = PlayerProfile.from_dict(player_data)
                    
                    # 加载当前玩家
                    self.current_player = data.get('current_player', "玩家1")
                    if self.current_player not in self.players:
                        self.players[self.current_player] = PlayerProfile(self.current_player)
                    
                    # 加载排行榜
                    self.global_high_scores = data.get('global_high_scores', [])
                    
            except (json.JSONDecodeError, IOError):
                self.init_default_data()
        else:
            self.init_default_data()
        
        # 加载存档
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                    self.game_saves = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.game_saves = []
    
    def init_default_data(self):
        """初始化默认数据"""
        self.players = {"玩家1": PlayerProfile("玩家1")}
        self.current_player = "玩家1"
        self.global_high_scores = []
    
    def save_data(self):
        """保存游戏数据"""
        # 保存玩家数据
        data = {
            'players': {name: player.to_dict() for name, player in self.players.items()},
            'current_player': self.current_player,
            'global_high_scores': self.global_high_scores[-20:]  # 只保留前20名
        }
        
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except IOError:
            pass
        
        # 保存存档
        try:
            with open(SAVE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.game_saves[-10:], f, ensure_ascii=False, indent=4)
        except IOError:
            pass
    
    def get_current_player(self):
        """获取当前玩家"""
        if self.current_player not in self.players:
            self.players[self.current_player] = PlayerProfile(self.current_player)
        return self.players[self.current_player]
    
    def add_player(self, name):
        """添加新玩家"""
        if name not in self.players:
            self.players[name] = PlayerProfile(name)
            self.current_player = name
            self.save_data()
            return True
        return False
    
    def switch_player(self, name):
        """切换玩家"""
        if name in self.players:
            self.current_player = name
            self.save_data()
            return True
        return False
    
    def update_high_score(self, score, level, duration, game_mode, difficulty):
        """更新最高分和排行榜"""
        player = self.get_current_player()
        
        # 更新玩家数据
        player.games_played += 1
        player.total_score += score
        player.total_play_time += duration
        
        if score > player.high_score:
            player.high_score = score
        
        if level > player.best_level:
            player.best_level = level
        
        # 添加到全局排行榜
        score_entry = {
            'player': player.name,
            'score': score,
            'level': level,
            'duration': round(duration, 2),
            'mode': GAME_MODES[game_mode]['name'],
            'difficulty': DIFFICULTY_SETTINGS[difficulty]['name'],
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        self.global_high_scores.append(score_entry)
        self.global_high_scores.sort(key=lambda x: x['score'], reverse=True)
        self.global_high_scores = self.global_high_scores[:20]
        
        self.save_data()
    
    def save_game_state(self, score, level, snake_length, game_mode, difficulty, custom_settings=None):
        """保存游戏状态"""
        save_data = {
            'player': self.current_player,
            'score': score,
            'level': level,
            'snake_length': snake_length,
            'game_mode': game_mode,
            'difficulty': difficulty,
            'custom_settings': custom_settings or {},
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        self.game_saves.append(save_data)
        self.save_data()
        return len(self.game_saves) - 1
    
    def unlock_achievement(self, achievement_id):
        """解锁成就"""
        player = self.get_current_player()
        if achievement_id not in player.unlocked_achievements:
            player.unlocked_achievements.append(achievement_id)
            self.save_data()
            return True, ACHIEVEMENTS[achievement_id]
        return False, None
    
    def check_achievements(self, score, level, snake_length, play_time, powerups_used, game_mode, theme_used, obstacles_hit=0):
        """检查成就"""
        unlocked = []
        player = self.get_current_player()
        
        # 记录使用的主题和模式
        if theme_used not in player.used_themes:
            player.used_themes.append(theme_used)
        
        if game_mode not in player.played_modes:
            player.played_modes.append(game_mode)
        
        # 更新最长蛇身
        if snake_length > player.longest_snake:
            player.longest_snake = snake_length
        
        # 检查各个成就
        # 初次尝试
        if player.games_played >= 1:
            result = self.unlock_achievement('first_game')
            if result[0]:
                unlocked.append(result[1])
        
        # 分数成就
        if score >= 100:
            result = self.unlock_achievement('score_100')
            if result[0]:
                unlocked.append(result[1])
        
        if score >= 500:
            result = self.unlock_achievement('score_500')
            if result[0]:
                unlocked.append(result[1])
        
        if score >= 1000:
            result = self.unlock_achievement('score_1000')
            if result[0]:
                unlocked.append(result[1])
        
        # 关卡成就
        if level >= 3:
            result = self.unlock_achievement('level_3')
            if result[0]:
                unlocked.append(result[1])
        
        if level >= 5:
            result = self.unlock_achievement('level_5')
            if result[0]:
                unlocked.append(result[1])
        
        if level >= 7:
            result = self.unlock_achievement('level_7')
            if result[0]:
                unlocked.append(result[1])
        
        # 道具收集者
        if player.powerups_collected >= 10:
            result = self.unlock_achievement('powerup_collector')
            if result[0]:
                unlocked.append(result[1])
        
        # 长蛇之王
        if snake_length >= 20:
            result = self.unlock_achievement('long_snake')
            if result[0]:
                unlocked.append(result[1])
        
        # 生存专家
        if play_time >= 300:  # 5分钟
            result = self.unlock_achievement('survivor')
            if result[0]:
                unlocked.append(result[1])
        
        # 时尚达人
        if len(player.used_themes) >= len(THEMES):
            result = self.unlock_achievement('all_themes')
            if result[0]:
                unlocked.append(result[1])
        
        # 全能玩家
        if len(player.played_modes) >= len(GAME_MODES):
            result = self.unlock_achievement('all_modes')
            if result[0]:
                unlocked.append(result[1])
        
        # 纯粹主义（不使用道具获得200分）
        if score >= 200 and powerups_used == 0:
            result = self.unlock_achievement('no_powerups')
            if result[0]:
                unlocked.append(result[1])
        
        # 完美一局（不碰障碍物获得300分）
        if score >= 300 and obstacles_hit == 0:
            result = self.unlock_achievement('perfect_round')
            if result[0]:
                unlocked.append(result[1])
        
        self.save_data()
        return unlocked


class PowerUp:
    """道具类"""
    
    def __init__(self, snake_body, obstacles=None, block_size=DEFAULT_BLOCK_SIZE):
        self.block_size = block_size
        self.obstacles = obstacles or []
        self.type = random.choice(list(POWERUPS.keys()))
        self.settings = POWERUPS[self.type]
        self.generate(snake_body)
    
    def generate(self, snake_body):
        """生成新道具"""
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
            
            # 检查是否在障碍物上
            if not collision:
                for obs in self.obstacles:
                    if x == obs[0] and y == obs[1]:
                        collision = True
                        break
            
            if not collision:
                self.x = x
                self.y = y
                break
    
    def draw(self, screen, font):
        """绘制道具"""
        # 绘制背景
        pygame.draw.rect(screen, self.settings['color'], 
                         [self.x, self.y, self.block_size, self.block_size])
        
        # 绘制边框
        pygame.draw.rect(screen, WHITE, 
                         [self.x, self.y, self.block_size, self.block_size], 2)
        
        # 绘制符号
        text = font.render(self.settings['symbol'], True, WHITE)
        text_rect = text.get_rect(center=(self.x + self.block_size//2, self.y + self.block_size//2))
        screen.blit(text, text_rect)


class Obstacle:
    """障碍物类"""
    
    def __init__(self, snake_body, count=5, block_size=DEFAULT_BLOCK_SIZE):
        self.block_size = block_size
        self.obstacles = []
        self.generate(snake_body, count)
    
    def generate(self, snake_body, count):
        """生成障碍物"""
        max_x = (WIDTH - self.block_size) // self.block_size
        max_y = (HEIGHT - SCORE_BOARD_HEIGHT - self.block_size) // self.block_size
        
        for _ in range(count):
            while True:
                x = random.randrange(0, max_x) * self.block_size
                y = random.randrange(SCORE_BOARD_HEIGHT // self.block_size, max_y + SCORE_BOARD_HEIGHT // self.block_size) * self.block_size
                
                # 检查是否在蛇身上
                collision = False
                for segment in snake_body:
                    if x == segment[0] and y == segment[1]:
                        collision = True
                        break
                
                # 检查是否与其他障碍物重叠
                if not collision:
                    for obs in self.obstacles:
                        if x == obs[0] and y == obs[1]:
                            collision = True
                            break
                
                if not collision:
                    self.obstacles.append([x, y])
                    break
    
    def check_collision(self, x, y):
        """检查碰撞"""
        for obs in self.obstacles:
            if x == obs[0] and y == obs[1]:
                return True
        return False
    
    def draw(self, screen):
        """绘制障碍物"""
        for obs in self.obstacles:
            pygame.draw.rect(screen, DARK_GRAY, 
                             [obs[0], obs[1], self.block_size, self.block_size])
            pygame.draw.rect(screen, GRAY, 
                             [obs[0], obs[1], self.block_size, self.block_size], 2)


class AdvancedSnake:
    """高级蛇类"""
    
    def __init__(self, color=GREEN, head_color=DARK_GREEN, block_size=DEFAULT_BLOCK_SIZE, theme='classic'):
        self.block_size = block_size
        self.color = color
        self.head_color = head_color
        self.theme = theme
        self.reset()
        
        # 道具效果
        self.active_powerups = {}
        self.has_shield = False
        self.powerups_used = 0
    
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
        self.direction = 'right'
        self.active_powerups = {}
        self.has_shield = False
    
    def activate_powerup(self, powerup_type, duration):
        """激活道具效果"""
        self.powerups_used += 1
        
        if powerup_type == 'shield':
            self.has_shield = True
        elif powerup_type == 'shrink':
            # 缩小蛇身
            if len(self.body) > 3:
                remove_count = min(3, len(self.body) - 3)
                self.body = self.body[:-remove_count]
        elif duration > 0:
            # 持续效果
            self.active_powerups[powerup_type] = {
                'start_time': pygame.time.get_ticks(),
                'duration': duration
            }
    
    def update_powerups(self):
        """更新道具效果"""
        current_time = pygame.time.get_ticks()
        expired = []
        
        for powerup_type, data in self.active_powerups.items():
            if current_time - data['start_time'] >= data['duration']:
                expired.append(powerup_type)
        
        for powerup_type in expired:
            del self.active_powerups[powerup_type]
        
        return expired
    
    def has_powerup(self, powerup_type):
        """检查是否有特定道具效果"""
        return powerup_type in self.active_powerups
    
    def get_remaining_time(self, powerup_type):
        """获取道具剩余时间"""
        if powerup_type in self.active_powerups:
            data = self.active_powerups[powerup_type]
            remaining = data['duration'] - (pygame.time.get_ticks() - data['start_time'])
            return max(0, remaining)
        return 0
    
    def move(self, magnet_active=False, food_position=None):
        """移动蛇"""
        # 磁铁效果：吸引食物
        if magnet_active and food_position:
            # 简单的吸引逻辑
            pass
        
        # 计算速度修正
        speed_modifier = 1
        if self.has_powerup('speed'):
            speed_modifier = 1.5
        elif self.has_powerup('slow'):
            speed_modifier = 0.7
        
        # 移动
        self.x += self.x_change
        self.y += self.y_change
        
        # 穿墙效果
        if self.has_powerup('ghost'):
            if self.x >= WIDTH:
                self.x = 0
            elif self.x < 0:
                self.x = WIDTH - self.block_size
            if self.y >= HEIGHT:
                self.y = SCORE_BOARD_HEIGHT
            elif self.y < SCORE_BOARD_HEIGHT:
                self.y = HEIGHT - self.block_size
        
        # 更新身体
        self.body.insert(0, [self.x, self.y])
        self.body.pop()
    
    def grow(self):
        """蛇身增长"""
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
        # 检查是否有特殊效果
        is_invincible = self.has_powerup('invincible')
        is_ghost = self.has_powerup('ghost')
        
        # 绘制蛇头
        head_color = GOLD if is_invincible else self.head_color
        if is_ghost:
            # 半透明效果
            surface = pygame.Surface((self.block_size, self.block_size), pygame.SRCALPHA)
            pygame.draw.rect(surface, (*head_color, 128), [0, 0, self.block_size, self.block_size])
            screen.blit(surface, (self.body[0][0], self.body[0][1]))
        else:
            pygame.draw.rect(screen, head_color, 
                             [self.body[0][0], self.body[0][1], 
                              self.block_size, self.block_size])
        
        # 绘制蛇身
        for i, segment in enumerate(self.body[1:]):
            # 渐变颜色
            color_intensity = max(0.5, 1 - i * 0.02)
            body_color = (
                int(self.color[0] * color_intensity),
                int(self.color[1] * color_intensity),
                int(self.color[2] * color_intensity)
            )
            
            if is_ghost:
                surface = pygame.Surface((self.block_size, self.block_size), pygame.SRCALPHA)
                pygame.draw.rect(surface, (*body_color, 128), [0, 0, self.block_size, self.block_size])
                screen.blit(surface, (segment[0], segment[1]))
            else:
                pygame.draw.rect(screen, body_color, 
                                 [segment[0], segment[1], 
                                  self.block_size, self.block_size])
        
        # 绘制护盾效果
        if self.has_shield:
            # 在蛇头周围绘制护盾光环
            pygame.draw.circle(screen, CYAN, 
                             (int(self.body[0][0] + self.block_size//2), 
                              int(self.body[0][1] + self.block_size//2)), 
                             self.block_size, 2)
    
    def check_collision(self, obstacles=None):
        """检查碰撞"""
        obstacles = obstacles or []
        
        # 无敌效果：免疫所有碰撞
        if self.has_powerup('invincible'):
            return False
        
        # 穿墙效果：不检查墙壁碰撞
        if not self.has_powerup('ghost'):
            # 检查墙壁碰撞
            if self.x >= WIDTH or self.x < 0 or \
               self.y >= HEIGHT or self.y < SCORE_BOARD_HEIGHT:
                # 检查护盾
                if self.has_shield:
                    self.has_shield = False
                    return False
                return True
        
        # 检查自身碰撞（穿墙模式下也检查）
        for segment in self.body[1:]:
            if self.x == segment[0] and self.y == segment[1]:
                if self.has_shield:
                    self.has_shield = False
                    return False
                return True
        
        # 检查障碍物碰撞
        for obs in obstacles:
            if self.x == obs[0] and self.y == obs[1]:
                if self.has_shield:
                    self.has_shield = False
                    return False
                return True
        
        return False


class AdvancedFood:
    """高级食物类"""
    
    def __init__(self, snake_body, obstacles=None, color=RED, block_size=DEFAULT_BLOCK_SIZE):
        self.block_size = block_size
        self.color = color
        self.special_color = GOLD
        self.obstacles = obstacles or []
        self.is_special = False
        self.generate(snake_body)
    
    def generate(self, snake_body):
        """生成新食物"""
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
            
            # 检查是否在障碍物上
            if not collision:
                for obs in self.obstacles:
                    if x == obs[0] and y == obs[1]:
                        collision = True
                        break
            
            if not collision:
                self.x = x
                self.y = y
                self.is_special = random.random() < 0.15  # 15%概率特殊食物
                break
    
    def draw(self, screen):
        """绘制食物"""
        color = self.special_color if self.is_special else self.color
        
        # 绘制圆形食物
        pygame.draw.circle(screen, color,
                         (int(self.x + self.block_size//2), 
                          int(self.y + self.block_size//2)),
                         self.block_size//2 - 2)
        
        # 特殊食物添加光晕效果
        if self.is_special:
            pygame.draw.circle(screen, WHITE,
                             (int(self.x + self.block_size//2), 
                              int(self.y + self.block_size//2)),
                             self.block_size//2, 1)


class GameNotification:
    """游戏提示模块"""
    
    def __init__(self):
        self.notifications = []
    
    def add_notification(self, message, notification_type='info', duration=2000):
        """添加提示"""
        notification = {
            'message': message,
            'type': notification_type,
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
                notification['alpha'] = int(255 * (elapsed / 200))
            elif elapsed > notification['duration'] - 200:
                remaining = notification['duration'] - elapsed
                notification['alpha'] = int(255 * (remaining / 200))
            
            if elapsed >= notification['duration']:
                self.notifications.remove(notification)
    
    def draw(self, screen, font):
        """绘制提示"""
        screen_width = WIDTH
        y_offset = 100
        
        for notification in self.notifications:
            colors = {
                'info': BLUE,
                'success': GREEN,
                'warning': ORANGE,
                'danger': RED
            }
            color = colors.get(notification['type'], WHITE)
            
            text = font.render(notification['message'], True, color)
            text_rect = text.get_rect(center=(screen_width // 2, y_offset))
            
            surface = pygame.Surface((text_rect.width + 20, text_rect.height + 10), pygame.SRCALPHA)
            surface.fill((0, 0, 0, int(180 * (notification['alpha'] / 255))))
            
            screen.blit(surface, (text_rect.x - 10, text_rect.y - 5))
            
            text_alpha = text.copy()
            text_alpha.fill((255, 255, 255, notification['alpha']), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(text_alpha, text_rect)
            
            y_offset += 40


class AdvancedGameEffect:
    """高级游戏特效类"""
    
    def __init__(self, theme='classic'):
        self.particles = []
        self.background_offset = 0
        self.theme = theme
        self.update_theme(theme)
    
    def update_theme(self, theme):
        """更新主题"""
        self.theme = theme
        theme_settings = THEMES[theme]
        self.background_colors = theme_settings['background']
        self.grid_color = theme_settings['grid']
    
    def update_background(self, score, level):
        """更新背景特效"""
        self.background_offset = (self.background_offset + 0.5) % 100
        
        # 根据分数和关卡调整背景亮度
        intensity = min(score / 200 + level * 3, 30)
        
        # 基于当前主题调整
        base_colors = THEMES[self.theme]['background']
        self.background_colors = [
            (min(255, c[0] + intensity), 
             min(255, c[1] + intensity), 
             min(255, c[2] + intensity)) 
            for c in base_colors
        ]
    
    def draw_background(self, screen):
        """绘制动态背景"""
        # 绘制渐变背景
        for y in range(SCORE_BOARD_HEIGHT, HEIGHT, 20):
            offset = int((y - SCORE_BOARD_HEIGHT + self.background_offset) % 60 / 20)
            if offset < len(self.background_colors):
                color = self.background_colors[offset]
            else:
                color = self.background_colors[0]
            pygame.draw.rect(screen, color, [0, y, WIDTH, 20])
        
        # 绘制网格线
        grid_color = THEMES[self.theme]['grid']
        for x in range(0, WIDTH, DEFAULT_BLOCK_SIZE):
            pygame.draw.line(screen, grid_color, (x, SCORE_BOARD_HEIGHT), (x, HEIGHT), 1)
        for y in range(SCORE_BOARD_HEIGHT, HEIGHT, DEFAULT_BLOCK_SIZE):
            pygame.draw.line(screen, grid_color, (0, y), (WIDTH, y), 1)
    
    def add_particle(self, x, y, color, count=8):
        """添加粒子效果"""
        for _ in range(count):
            particle = {
                'x': x,
                'y': y,
                'vx': random.uniform(-4, 4),
                'vy': random.uniform(-4, 4),
                'life': 40,
                'max_life': 40,
                'color': color,
                'size': random.randint(2, 5)
            }
            self.particles.append(particle)
    
    def add_death_effect(self, snake_body, theme):
        """添加死亡特效"""
        theme_settings = THEMES[theme]
        for segment in snake_body:
            self.add_particle(
                segment[0] + DEFAULT_BLOCK_SIZE//2,
                segment[1] + DEFAULT_BLOCK_SIZE//2,
                theme_settings['snake_body'],
                count=3
            )
    
    def update_particles(self):
        """更新粒子效果"""
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['life'] -= 1
            particle['vx'] *= 0.98
            particle['vy'] *= 0.98
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
    
    def draw_particles(self, screen):
        """绘制粒子效果"""
        for particle in self.particles:
            alpha = particle['life'] / particle['max_life']
            size = int(particle['size'] * alpha)
            color = particle['color']
            
            surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, 
                             (color[0], color[1], color[2], int(255 * alpha)),
                             (size, size), size)
            screen.blit(surface, (particle['x'] - size, particle['y'] - size))


class MenuSystem:
    """菜单系统"""
    
    def __init__(self, game):
        self.game = game
        self.current_menu = 'main'
        self.menu_options = {
            'main': ['开始游戏', '游戏模式', '主题皮肤', '自定义设置', '玩家资料', '排行榜', '成就系统', '游戏存档', '音效设置', '退出游戏'],
            'mode': ['经典模式', '限时挑战', '障碍闯关', '无尽模式', '剧情模式', '返回'],
            'theme': list(THEMES.keys()) + ['返回'],
            'settings': ['初始速度', '地图大小', '食物频率', '蛇身长度', '恢复默认', '返回'],
            'player': ['创建新玩家', '切换玩家', '查看资料', '返回'],
            'achievement': ['查看成就', '返回'],
            'save': ['保存游戏', '加载存档', '删除存档', '返回'],
            'sound': ['音效开关', '音乐开关', '返回']
        }
        self.selected_index = 0
        self.menu_stack = []
    
    def draw_menu(self, screen):
        """绘制菜单"""
        if self.current_menu == 'main':
            self.draw_main_menu(screen)
        elif self.current_menu == 'mode':
            self.draw_mode_menu(screen)
        elif self.current_menu == 'theme':
            self.draw_theme_menu(screen)
        elif self.current_menu == 'settings':
            self.draw_settings_menu(screen)
        elif self.current_menu == 'player':
            self.draw_player_menu(screen)
        elif self.current_menu == 'achievement':
            self.draw_achievement_menu(screen)
        elif self.current_menu == 'save':
            self.draw_save_menu(screen)
        elif self.current_menu == 'sound':
            self.draw_sound_menu(screen)
    
    def draw_main_menu(self, screen):
        """绘制主菜单"""
        screen.fill(BLACK)
        
        # 标题
        title = self.game.font_large.render("🐍 贪吃蛇豪华版 🐍", True, GREEN)
        title_rect = title.get_rect(center=(WIDTH//2, 100))
        screen.blit(title, title_rect)
        
        # 当前玩家信息
        player = self.game.data_manager.get_current_player()
        player_info = self.game.font_small.render(f"当前玩家: {player.name} | 最高分: {player.high_score}", True, YELLOW)
        player_rect = player_info.get_rect(center=(WIDTH//2, 160))
        screen.blit(player_info, player_rect)
        
        # 菜单选项
        start_y = 220
        for i, option in enumerate(self.menu_options['main']):
            color = GREEN if i == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{i+1}. {option}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, start_y + i * 40))
            screen.blit(text, text_rect)
        
        # 操作提示
        hint = self.game.font_small.render("↑↓: 选择 | Enter: 确认 | ESC: 返回", True, GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - 50))
        screen.blit(hint, hint_rect)
    
    def draw_mode_menu(self, screen):
        """绘制游戏模式菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("选择游戏模式", True, BLUE)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        start_y = 150
        modes = list(GAME_MODES.keys())
        
        for i, mode_key in enumerate(modes):
            mode = GAME_MODES[mode_key]
            color = GREEN if i == self.selected_index else WHITE
            
            # 模式名称
            name_text = self.game.font_medium.render(f"{i+1}. {mode['name']}", True, color)
            name_rect = name_text.get_rect(center=(WIDTH//2, start_y + i * 60))
            screen.blit(name_text, name_rect)
            
            # 模式描述
            desc_text = self.game.font_small.render(mode['description'], True, GRAY)
            desc_rect = desc_text.get_rect(center=(WIDTH//2, start_y + i * 60 + 25))
            screen.blit(desc_text, desc_rect)
        
        # 返回选项
        return_color = GREEN if self.selected_index == len(modes) else WHITE
        return_text = self.game.font_medium.render("返回", True, return_color)
        return_rect = return_text.get_rect(center=(WIDTH//2, start_y + len(modes) * 60))
        screen.blit(return_text, return_rect)
        
        # 当前选择的模式
        current_text = self.game.font_small.render(f"当前模式: {GAME_MODES[self.game.game_mode]['name']}", True, YELLOW)
        current_rect = current_text.get_rect(center=(WIDTH//2, HEIGHT - 80))
        screen.blit(current_text, current_rect)
    
    def draw_theme_menu(self, screen):
        """绘制主题皮肤菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("选择主题皮肤", True, PURPLE)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        start_y = 150
        themes = list(THEMES.keys())
        
        for i, theme_key in enumerate(themes):
            theme = THEMES[theme_key]
            color = GREEN if i == self.selected_index else WHITE
            
            # 主题名称
            name_text = self.game.font_medium.render(f"{i+1}. {theme['name']}", True, color)
            name_rect = name_text.get_rect(center=(WIDTH//2, start_y + i * 45))
            screen.blit(name_text, name_rect)
            
            # 颜色预览
            preview_x = WIDTH//2 + 150
            preview_y = start_y + i * 45 - 10
            
            # 蛇身颜色预览
            pygame.draw.rect(screen, theme['snake_head'], 
                           [preview_x, preview_y, 20, 20])
            pygame.draw.rect(screen, theme['snake_body'], 
                           [preview_x + 25, preview_y, 20, 20])
            pygame.draw.rect(screen, theme['food'], 
                           [preview_x + 50, preview_y, 20, 20])
        
        # 返回选项
        return_color = GREEN if self.selected_index == len(themes) else WHITE
        return_text = self.game.font_medium.render("返回", True, return_color)
        return_rect = return_text.get_rect(center=(WIDTH//2, start_y + len(themes) * 45))
        screen.blit(return_text, return_rect)
        
        # 当前选择的主题
        current_text = self.game.font_small.render(f"当前主题: {THEMES[self.game.current_theme]['name']}", True, YELLOW)
        current_rect = current_text.get_rect(center=(WIDTH//2, HEIGHT - 50))
        screen.blit(current_text, current_rect)
    
    def draw_settings_menu(self, screen):
        """绘制自定义设置菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("自定义游戏设置", True, ORANGE)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        # 当前设置值
        settings = [
            f"初始速度: {self.game.custom_speed}",
            f"地图大小: {self.game.custom_width}x{self.game.custom_height}",
            f"食物频率: {self.game.food_spawn_rate}",
            f"初始蛇身: {self.game.initial_snake_length}节"
        ]
        
        start_y = 150
        for i, setting in enumerate(settings):
            color = GREEN if i == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{i+1}. {setting}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, start_y + i * 45))
            screen.blit(text, text_rect)
        
        # 其他选项
        options = ['恢复默认', '返回']
        for i, option in enumerate(options):
            idx = len(settings) + i
            color = GREEN if idx == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{idx+1}. {option}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, start_y + (len(settings) + i) * 45))
            screen.blit(text, text_rect)
        
        # 提示
        hint = self.game.font_small.render("选择选项后使用 ← → 调整数值", True, GRAY)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - 50))
        screen.blit(hint, hint_rect)
    
    def draw_player_menu(self, screen):
        """绘制玩家菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("玩家管理", True, PINK)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        # 显示所有玩家
        players = list(self.game.data_manager.players.keys())
        current_player = self.game.data_manager.get_current_player()
        
        start_y = 150
        player_text = self.game.font_medium.render(f"当前玩家: {current_player.name}", True, YELLOW)
        player_rect = player_text.get_rect(center=(WIDTH//2, start_y))
        screen.blit(player_text, player_rect)
        
        # 玩家统计
        stats_y = start_y + 40
        stats = [
            f"总游戏次数: {current_player.games_played}",
            f"总分数: {current_player.total_score}",
            f"最高分: {current_player.high_score}",
            f"最高关卡: {current_player.best_level}",
            f"已解锁成就: {len(current_player.unlocked_achievements)}/{len(ACHIEVEMENTS)}"
        ]
        
        for i, stat in enumerate(stats):
            text = self.game.font_small.render(stat, True, WHITE)
            text_rect = text.get_rect(center=(WIDTH//2, stats_y + i * 25))
            screen.blit(text, text_rect)
        
        # 菜单选项
        options = ['创建新玩家', '切换玩家', '查看资料', '返回']
        menu_start_y = stats_y + len(stats) * 25 + 30
        
        for i, option in enumerate(options):
            color = GREEN if i == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{i+1}. {option}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, menu_start_y + i * 40))
            screen.blit(text, text_rect)
    
    def draw_achievement_menu(self, screen):
        """绘制成就菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("🏆 成就系统 🏆", True, GOLD)
        title_rect = title.get_rect(center=(WIDTH//2, 60))
        screen.blit(title, title_rect)
        
        player = self.game.data_manager.get_current_player()
        unlocked_count = len(player.unlocked_achievements)
        total_count = len(ACHIEVEMENTS)
        
        # 进度显示
        progress_text = self.game.font_medium.render(f"已解锁: {unlocked_count}/{total_count}", True, YELLOW)
        progress_rect = progress_text.get_rect(center=(WIDTH//2, 100))
        screen.blit(progress_text, progress_rect)
        
        # 显示成就列表
        start_y = 140
        achievements_list = list(ACHIEVEMENTS.items())
        
        for i, (ach_id, achievement) in enumerate(achievements_list):
            is_unlocked = ach_id in player.unlocked_achievements
            color = GREEN if is_unlocked else GRAY
            
            # 成就图标和名称
            text = self.game.font_small.render(
                f"{achievement['icon']} {achievement['name']}", 
                True, color
            )
            text_rect = text.get_rect(x=100, y=start_y + i * 35)
            screen.blit(text, text_rect)
            
            # 成就描述
            desc_text = self.game.font_small.render(
                achievement['description'], 
                True, GRAY if not is_unlocked else LIGHT_GRAY
            )
            desc_rect = desc_text.get_rect(x=350, y=start_y + i * 35)
            screen.blit(desc_text, desc_rect)
        
        # 返回选项
        return_color = GREEN if self.selected_index == len(achievements_list) else WHITE
        return_text = self.game.font_medium.render("返回", True, return_color)
        return_rect = return_text.get_rect(center=(WIDTH//2, HEIGHT - 50))
        screen.blit(return_text, return_rect)
    
    def draw_save_menu(self, screen):
        """绘制存档菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("游戏存档", True, CYAN)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        # 显示存档列表
        saves = self.game.data_manager.game_saves
        
        start_y = 140
        if saves:
            for i, save in enumerate(saves[-5:]):  # 显示最近5个存档
                text = self.game.font_small.render(
                    f"{i+1}. {save['date']} - 分数:{save['score']} 关卡:{save['level']} 模式:{save['game_mode']}",
                    True, WHITE
                )
                text_rect = text.get_rect(center=(WIDTH//2, start_y + i * 30))
                screen.blit(text, text_rect)
        else:
            no_save_text = self.game.font_medium.render("暂无存档", True, GRAY)
            no_save_rect = no_save_text.get_rect(center=(WIDTH//2, start_y))
            screen.blit(no_save_text, no_save_rect)
        
        # 菜单选项
        options = ['保存游戏', '加载存档', '删除存档', '返回']
        menu_start_y = start_y + 180
        
        for i, option in enumerate(options):
            color = GREEN if i == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{i+1}. {option}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, menu_start_y + i * 40))
            screen.blit(text, text_rect)
    
    def draw_sound_menu(self, screen):
        """绘制音效菜单"""
        screen.fill(BLACK)
        
        title = self.game.font_large.render("音效设置", True, MAGENTA)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        screen.blit(title, title_rect)
        
        # 当前状态
        sound_status = "开启" if self.game.sound_manager.sound_enabled else "关闭"
        music_status = "开启" if self.game.sound_manager.music_enabled else "关闭"
        
        options = [
            f"音效: {sound_status}",
            f"音乐: {music_status}",
            "返回"
        ]
        
        start_y = 180
        for i, option in enumerate(options):
            color = GREEN if i == self.selected_index else WHITE
            text = self.game.font_medium.render(f"{i+1}. {option}", True, color)
            text_rect = text.get_rect(center=(WIDTH//2, start_y + i * 50))
            screen.blit(text, text_rect)
    
    def handle_menu_input(self, event):
        """处理菜单输入"""
        if event.type == pygame.KEYDOWN:
            options = self.menu_options.get(self.current_menu, [])
            max_index = len(options) - 1 if options else 0
            
            # 上下选择
            if event.key == pygame.K_UP:
                self.selected_index = max(0, self.selected_index - 1)
            elif event.key == pygame.K_DOWN:
                self.selected_index = min(max_index, self.selected_index + 1)
            
            # 确认选择
            elif event.key == pygame.K_RETURN:
                self.execute_menu_option()
            
            # 返回
            elif event.key == pygame.K_ESCAPE:
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
                else:
                    self.current_menu = 'main'
                    self.selected_index = 0
            
            # 设置调整
            elif self.current_menu == 'settings':
                if event.key == pygame.K_LEFT:
                    self.adjust_setting(-1)
                elif event.key == pygame.K_RIGHT:
                    self.adjust_setting(1)
    
    def execute_menu_option(self):
        """执行菜单选项"""
        if self.current_menu == 'main':
            options = self.menu_options['main']
            if self.selected_index < len(options):
                option = options[self.selected_index]
                if option == '开始游戏':
                    self.game.start_game()
                elif option == '游戏模式':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'mode'
                    self.selected_index = 0
                elif option == '主题皮肤':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'theme'
                    self.selected_index = 0
                elif option == '自定义设置':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'settings'
                    self.selected_index = 0
                elif option == '玩家资料':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'player'
                    self.selected_index = 0
                elif option == '排行榜':
                    self.game.show_leaderboard = True
                elif option == '成就系统':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'achievement'
                    self.selected_index = 0
                elif option == '游戏存档':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'save'
                    self.selected_index = 0
                elif option == '音效设置':
                    self.menu_stack.append(self.current_menu)
                    self.current_menu = 'sound'
                    self.selected_index = 0
                elif option == '退出游戏':
                    self.game.game_close = True
        
        elif self.current_menu == 'mode':
            modes = list(GAME_MODES.keys())
            if self.selected_index < len(modes):
                self.game.game_mode = modes[self.selected_index]
                self.game_notification.add_notification(
                    f"已选择: {GAME_MODES[modes[self.selected_index]]['name']}",
                    'success'
                )
            else:
                # 返回
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
        
        elif self.current_menu == 'theme':
            themes = list(THEMES.keys())
            if self.selected_index < len(themes):
                self.game.current_theme = themes[self.selected_index]
                self.game.game_effect.update_theme(themes[self.selected_index])
                # 记录使用的主题
                player = self.game.data_manager.get_current_player()
                if themes[self.selected_index] not in player.used_themes:
                    player.used_themes.append(themes[self.selected_index])
                    self.game.data_manager.save_data()
            else:
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
        
        elif self.current_menu == 'sound':
            if self.selected_index == 0:
                self.game.sound_manager.toggle_sound()
            elif self.selected_index == 1:
                self.game.sound_manager.toggle_music()
            else:
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
        
        elif self.current_menu == 'save':
            if self.selected_index == 0:
                # 保存游戏
                if not self.game.game_over and not self.game.in_menu:
                    save_idx = self.game.data_manager.save_game_state(
                        self.game.score,
                        self.game.level,
                        len(self.game.snake.body),
                        self.game.game_mode,
                        self.game.difficulty,
                        {
                            'custom_speed': self.game.custom_speed,
                            'custom_width': self.game.custom_width,
                            'custom_height': self.game.custom_height
                        }
                    )
                    self.game_notification.add_notification(f"游戏已保存! (存档 #{save_idx + 1})", 'success')
            elif self.selected_index == 3:
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
        
        else:
            # 其他菜单的返回处理
            options = self.menu_options.get(self.current_menu, [])
            if self.selected_index == len(options) - 1:  # 最后一个选项是返回
                if self.menu_stack:
                    self.current_menu = self.menu_stack.pop()
                    self.selected_index = 0
    
    def adjust_setting(self, direction):
        """调整设置值"""
        if self.selected_index == 0:
            # 初始速度
            self.game.custom_speed = max(5, min(30, self.game.custom_speed + direction * 2))
        elif self.selected_index == 1:
            # 地图大小
            if direction > 0:
                if self.game.custom_width < 1200:
                    self.game.custom_width += 100
                    self.game.custom_height += 75
            else:
                if self.game.custom_width > 600:
                    self.game.custom_width -= 100
                    self.game.custom_height -= 75
        elif self.selected_index == 2:
            # 食物频率 (1-10，越小越快)
            self.game.food_spawn_rate = max(1, min(10, self.game.food_spawn_rate + direction))
        elif self.selected_index == 3:
            # 初始蛇身长度
            self.game.initial_snake_length = max(3, min(10, self.game.initial_snake_length + direction))


class AdvancedSnakeGame:
    """高级贪吃蛇游戏主类"""
    
    def __init__(self):
        # 游戏设置
        self.custom_width = DEFAULT_WIDTH
        self.custom_height = DEFAULT_HEIGHT
        self.custom_speed = 15
        self.food_spawn_rate = 5  # 每吃5个食物生成一个道具
        self.initial_snake_length = 3
        
        # 创建窗口
        self.screen = pygame.display.set_mode((self.custom_width, self.custom_height))
        pygame.display.set_caption('🐍 贪吃蛇豪华版 🐍')
        
        # 字体
        try:
            self.font_small = pygame.font.SysFont("arial", 18)
            self.font_medium = pygame.font.SysFont("arial", 28)
            self.font_large = pygame.font.SysFont("arial", 45)
            self.font_icon = pygame.font.SysFont("segoeuiemoji", 20)
        except:
            self.font_small = pygame.font.Font(None, 18)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_large = pygame.font.Font(None, 45)
            self.font_icon = pygame.font.Font(None, 20)
        
        # 游戏管理器
        self.data_manager = GameDataManager()
        self.sound_manager = SoundManager()
        
        # 游戏模式和主题
        self.game_mode = 'classic'
        self.current_theme = 'classic'
        
        # 游戏特效和通知
        self.game_effect = AdvancedGameEffect(self.current_theme)
        self.game_notification = GameNotification()
        
        # 菜单系统
        self.menu_system = MenuSystem(self)
        
        # 游戏状态
        self.game_over = False
        self.game_close = False
        self.paused = False
        self.in_menu = True
        self.show_leaderboard = False
        
        # 游戏参数
        self.difficulty = 'medium'
        self.score = 0
        self.level = 1
        self.game_start_time = 0
        self.pause_start_time = 0
        self.total_pause_time = 0
        self.foods_eaten = 0
        self.obstacles_hit = 0
        
        # 限时模式
        self.time_limit = 120  # 2分钟
        self.time_remaining = self.time_limit
        
        # 游戏对象
        self.snake = None
        self.food = None
        self.powerup = None
        self.obstacles = None
        
        # 剧情模式
        self.story_level = 1
        self.story_goal = 100
        
        # 成就通知队列
        self.achievement_queue = deque()
    
    def show_message(self, msg, color, y_displace=0, size='medium'):
        """显示消息"""
        if size == 'small':
            font = self.font_small
        elif size == 'large':
            font = self.font_large
        else:
            font = self.font_medium
        
        mesg = font.render(msg, True, color)
        text_rect = mesg.get_rect(center=(self.custom_width / 2, self.custom_height / 2 + y_displace))
        self.screen.blit(mesg, text_rect)
    
    def draw_score_board(self):
        """绘制计分板"""
        theme_settings = THEMES[self.current_theme]
        
        # 绘制背景
        pygame.draw.rect(self.screen, theme_settings['scoreboard'], 
                        [0, 0, WIDTH, SCORE_BOARD_HEIGHT])
        pygame.draw.line(self.screen, LIGHT_GRAY, 
                        (0, SCORE_BOARD_HEIGHT), (WIDTH, SCORE_BOARD_HEIGHT), 2)
        
        # 计算游戏时间
        if not self.in_menu and not self.show_leaderboard:
            if self.paused:
                current_time = self.pause_start_time
            else:
                current_time = time.time()
            
            game_duration = current_time - self.game_start_time - self.total_pause_time
            minutes = int(game_duration // 60)
            seconds = int(game_duration % 60)
            time_str = f"{minutes:02d}:{seconds:02d}"
            
            # 限时模式显示剩余时间
            if self.game_mode == 'timed':
                self.time_remaining = max(0, self.time_limit - int(game_duration))
                time_min = self.time_remaining // 60
                time_sec = self.time_remaining % 60
                time_str = f"剩余: {time_min:02d}:{time_sec:02d}"
        else:
            time_str = "00:00"
        
        # 绘制各项信息
        # 分数
        score_text = self.font_small.render(f"分数: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 15))
        
        # 关卡
        if self.game_mode == 'story':
            level_text = self.font_small.render(f"剧情关卡: {self.story_level} (目标: {self.story_goal})", True, ORANGE)
        else:
            level_text = self.font_small.render(f"关卡: {self.level} ({LEVEL_SETTINGS[self.level]['name']})", True, ORANGE)
        self.screen.blit(level_text, (150, 15))
        
        # 模式
        mode_text = self.font_small.render(f"模式: {GAME_MODES[self.game_mode]['name']}", True, PURPLE)
        self.screen.blit(mode_text, (320, 15))
        
        # 分数倍率
        multiplier = DIFFICULTY_SETTINGS[self.difficulty]['score_multiplier'] + LEVEL_SETTINGS[self.level]['score_multiplier_bonus']
        if self.snake and self.snake.has_powerup('double'):
            multiplier *= 2
        multi_text = self.font_small.render(f"倍率: x{multiplier:.1f}", True, GREEN)
        self.screen.blit(multi_text, (470, 15))
        
        # 时间
        time_color = RED if self.game_mode == 'timed' and self.time_remaining < 30 else YELLOW
        time_text = self.font_small.render(f"时间: {time_str}", True, time_color)
        self.screen.blit(time_text, (600, 15))
        
        # 最高分
        player = self.data_manager.get_current_player()
        high_text = self.font_small.render(f"最高分: {player.high_score}", True, PINK)
        self.screen.blit(high_text, (700, 15))
        
        # 显示活动道具
        if self.snake:
            active_powerups = []
            for powerup_type in self.snake.active_powerups:
                remaining = self.snake.get_remaining_time(powerup_type) // 1000
                if remaining > 0:
                    active_powerups.append(f"{POWERUPS[powerup_type]['symbol']}{remaining}s")
            
            if self.snake.has_shield:
                active_powerups.append("💎护盾")
            
            if active_powerups:
                powerup_text = self.font_small.render(" ".join(active_powerups), True, CYAN)
                self.screen.blit(powerup_text, (20, 38))
    
    def draw_leaderboard(self):
        """绘制排行榜"""
        self.screen.fill(BLACK)
        
        title = self.font_large.render("🏆 全球排行榜 🏆", True, GOLD)
        title_rect = title.get_rect(center=(WIDTH//2, 80))
        self.screen.blit(title, title_rect)
        
        # 显示排行榜
        if self.data_manager.global_high_scores:
            start_y = 140
            for i, entry in enumerate(self.data_manager.global_high_scores[:10]):
                # 前三名特殊颜色
                if i == 0:
                    color = GOLD
                elif i == 1:
                    color = (192, 192, 192)  # 银色
                elif i == 2:
                    color = (205, 127, 50)  # 铜色
                else:
                    color = WHITE
                
                rank_text = self.font_medium.render(f"{i+1}.", True, color)
                rank_rect = rank_text.get_rect(x=100, y=start_y + i * 35)
                self.screen.blit(rank_text, rank_rect)
                
                name_text = self.font_small.render(f"{entry['player']}", True, color)
                name_rect = name_text.get_rect(x=180, y=start_y + i * 35)
                self.screen.blit(name_text, name_rect)
                
                score_text = self.font_small.render(f"分数: {entry['score']}", True, color)
                score_rect = score_text.get_rect(x=350, y=start_y + i * 35)
                self.screen.blit(score_text, score_rect)
                
                info_text = self.font_small.render(
                    f"关卡:{entry['level']} 模式:{entry['mode']} 难度:{entry['difficulty']}",
                    True, GRAY
                )
                info_rect = info_text.get_rect(x=500, y=start_y + i * 35)
                self.screen.blit(info_text, info_rect)
        else:
            no_data_text = self.font_medium.render("暂无排行数据", True, GRAY)
            no_data_rect = no_data_text.get_rect(center=(WIDTH//2, HEIGHT//2))
            self.screen.blit(no_data_text, no_data_rect)
        
        # 返回提示
        hint = self.font_small.render("按 ESC 键返回菜单", True, GREEN)
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT - 50))
        self.screen.blit(hint, hint_rect)
    
    def draw_game_over_screen(self):
        """绘制游戏结束界面"""
        self.game_effect.draw_background(self.screen)
        self.draw_score_board()
        
        # 半透明遮罩
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        self.show_message("游戏结束!", RED, -80, 'large')
        self.show_message(f"最终分数: {self.score}", WHITE, -20)
        self.show_message(f"到达关卡: {self.level}", WHITE, 10)
        
        # 显示获得的成就
        if self.achievement_queue:
            achievement = self.achievement_queue[0]
            self.show_message(
                f"解锁成就: {achievement['icon']} {achievement['name']}",
                GOLD, 40
            )
        
        if self.score >= self.data_manager.get_current_player().high_score:
            self.show_message("🎉 新纪录! 🎉", GREEN, 70)
        
        # 显示模式特定信息
        if self.game_mode == 'timed':
            self.show_message(f"限时模式结束", YELLOW, 100)
        elif self.game_mode == 'story':
            if self.score >= self.story_goal:
                self.show_message(f"恭喜通过剧情关卡 {self.story_level}!", GREEN, 100)
            else:
                self.show_message(f"未达成目标: {self.story_goal}分", RED, 100)
        
        self.show_message("C: 重新开始  M: 返回菜单  Q: 退出", WHITE, 140)
    
    def draw_pause_screen(self):
        """绘制暂停界面"""
        self.game_effect.draw_background(self.screen)
        self.draw_score_board()
        
        if self.snake:
            self.snake.draw(self.screen)
        if self.food:
            self.food.draw(self.screen)
        if self.powerup:
            self.powerup.draw(self.screen, self.font_icon)
        if self.obstacles:
            self.obstacles.draw(self.screen)
        
        # 半透明遮罩
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        
        self.show_message("游戏暂停", YELLOW, -50, 'large')
        self.show_message("P: 继续游戏  M: 返回菜单", WHITE, 10)
    
    def check_level_up(self):
        """检查是否升级"""
        if self.game_mode == 'story':
            # 剧情模式检查目标
            if self.score >= self.story_goal and self.story_level < 7:
                self.story_level += 1
                self.story_goal = LEVEL_SETTINGS[self.story_level]['goal']
                self.game_notification.add_notification(
                    f"剧情关卡 {self.story_level - 1} 完成! 进入关卡 {self.story_level}",
                    'success', 3000
                )
        else:
            # 普通模式升级
            new_level = min(self.score // 100 + 1, 7)
            
            if new_level > self.level:
                self.level = new_level
                self.game_notification.add_notification(
                    f"恭喜! 升级到 {LEVEL_SETTINGS[self.level]['name']} 关卡!",
                    'success', 3000
                )
                
                # 障碍模式：升级时增加障碍物
                if self.game_mode == 'obstacle' and self.obstacles:
                    additional_count = min(3, self.level)
                    self.obstacles.generate(self.snake.body, additional_count)
                    self.game_notification.add_notification(
                        f"新增 {additional_count} 个障碍物!",
                        'warning'
                    )
    
    def get_game_speed(self):
        """获取当前游戏速度"""
        if self.game_mode == 'endless':
            # 无尽模式：速度随时间增加
            base_speed = self.custom_speed
            time_bonus = min(10, int((time.time() - self.game_start_time) // 60))
            return base_speed + time_bonus
        else:
            base_speed = DIFFICULTY_SETTINGS[self.difficulty]['speed']
            level_bonus = LEVEL_SETTINGS[self.level]['speed_increase']
            return base_speed + level_bonus
    
    def get_score_multiplier(self):
        """获取分数倍率"""
        base_multiplier = DIFFICULTY_SETTINGS[self.difficulty]['score_multiplier']
        level_bonus = LEVEL_SETTINGS[self.level]['score_multiplier_bonus']
        total = base_multiplier + level_bonus
        
        # 双倍分数道具
        if self.snake and self.snake.has_powerup('double'):
            total *= 2
        
        return total
    
    def spawn_powerup(self):
        """生成道具"""
        if self.powerup is None and self.foods_eaten >= self.food_spawn_rate:
            obstacle_list = self.obstacles.obstacles if self.obstacles else []
            self.powerup = PowerUp(self.snake.body, obstacle_list)
            self.foods_eaten = 0
            self.game_notification.add_notification("新道具出现!", 'info')
    
    def check_achievements(self):
        """检查成就"""
        player = self.data_manager.get_current_player()
        play_time = time.time() - self.game_start_time - self.total_pause_time
        
        unlocked = self.data_manager.check_achievements(
            self.score,
            self.level,
            len(self.snake.body) if self.snake else 3,
            play_time,
            self.snake.powerups_used if self.snake else 0,
            self.game_mode,
            self.current_theme,
            self.obstacles_hit
        )
        
        for achievement in unlocked:
            self.achievement_queue.append(achievement)
            self.game_notification.add_notification(
                f"🏆 成就解锁: {achievement['icon']} {achievement['name']}",
                'success', 4000
            )
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_close = True
            
            elif event.type == pygame.KEYDOWN:
                # 排行榜处理
                if self.show_leaderboard:
                    if event.key == pygame.K_ESCAPE:
                        self.show_leaderboard = False
                    continue
                
                # 菜单处理
                if self.in_menu:
                    self.menu_system.handle_menu_input(event)
                    continue
                
                # 游戏结束处理
                if self.game_over:
                    if event.key == pygame.K_c:
                        self.start_game()
                    elif event.key == pygame.K_m:
                        self.in_menu = True
                        self.menu_system.current_menu = 'main'
                        self.menu_system.selected_index = 0
                    elif event.key == pygame.K_q:
                        self.game_close = True
                    continue
                
                # 暂停处理
                if self.paused:
                    if event.key == pygame.K_p:
                        self.paused = False
                        self.total_pause_time += time.time() - self.pause_start_time
                        self.game_notification.add_notification("游戏继续", 'info')
                    elif event.key == pygame.K_m:
                        self.in_menu = True
                        self.menu_system.current_menu = 'main'
                        self.menu_system.selected_index = 0
                    continue
                
                # 游戏中处理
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
                elif event.key == pygame.K_ESCAPE:
                    # 按ESC返回菜单
                    self.in_menu = True
                    self.menu_system.current_menu = 'main'
                    self.menu_system.selected_index = 0
    
    def start_game(self):
        """开始游戏"""
        self.in_menu = False
        self.game_over = False
        self.paused = False
        self.show_leaderboard = False
        
        # 获取主题设置
        theme_settings = THEMES[self.current_theme]
        
        # 创建蛇
        self.snake = AdvancedSnake(
            color=theme_settings['snake_body'],
            head_color=theme_settings['snake_head'],
            theme=self.current_theme
        )
        
        # 调整初始蛇身长度
        while len(self.snake.body) < self.initial_snake_length:
            self.snake.grow()
        
        # 创建障碍物（障碍模式）
        obstacle_list = []
        if self.game_mode == 'obstacle':
            obstacle_count = 5 + self.level * 2
            self.obstacles = Obstacle(self.snake.body, obstacle_count)
            obstacle_list = self.obstacles.obstacles
        else:
            self.obstacles = None
        
        # 创建食物
        self.food = AdvancedFood(
            self.snake.body, 
            obstacle_list,
            color=theme_settings['food']
        )
        
        # 重置道具
        self.powerup = None
        
        # 重置游戏参数
        self.score = 0
        self.level = 1
        self.game_start_time = time.time()
        self.total_pause_time = 0
        self.foods_eaten = 0
        self.obstacles_hit = 0
        self.achievement_queue = deque()
        
        # 限时模式
        if self.game_mode == 'timed':
            self.time_remaining = self.time_limit
        
        # 剧情模式
        if self.game_mode == 'story':
            self.story_level = 1
            self.story_goal = LEVEL_SETTINGS[1]['goal']
        
        self.game_notification.add_notification(
            f"游戏开始! 模式: {GAME_MODES[self.game_mode]['name']}", 
            'info', 2000
        )
    
    def end_game(self):
        """结束游戏"""
        self.game_over = True
        
        # 计算游戏时长
        game_duration = time.time() - self.game_start_time - self.total_pause_time
        
        # 更新最高分和排行榜
        self.data_manager.update_high_score(
            self.score,
            self.level,
            game_duration,
            self.game_mode,
            self.difficulty
        )
        
        # 检查成就
        self.check_achievements()
        
        # 添加死亡特效
        if self.snake:
            self.game_effect.add_death_effect(self.snake.body, self.current_theme)
        
        self.game_notification.add_notification("游戏结束! 按 C 重新开始", 'danger', 5000)
    
    def game_loop(self):
        """游戏主循环"""
        clock = pygame.time.Clock()
        
        while not self.game_close:
            self.handle_events()
            
            if self.show_leaderboard:
                self.draw_leaderboard()
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.in_menu:
                self.menu_system.draw_menu(self.screen)
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.game_over:
                self.draw_game_over_screen()
                self.game_effect.update_particles()
                self.game_effect.draw_particles(self.screen)
                pygame.display.update()
                clock.tick(15)
                continue
            
            if self.paused:
                self.draw_pause_screen()
                pygame.display.update()
                clock.tick(15)
                continue
            
            # 检查限时模式
            if self.game_mode == 'timed':
                game_duration = time.time() - self.game_start_time - self.total_pause_time
                if game_duration >= self.time_limit:
                    self.end_game()
                    continue
            
            # 更新蛇的道具效果
            expired_powerups = self.snake.update_powerups()
            for powerup_type in expired_powerups:
                self.game_notification.add_notification(
                    f"{POWERUPS[powerup_type]['name']} 效果结束",
                    'warning'
                )
            
            # 移动蛇
            magnet_active = self.snake.has_powerup('magnet')
            food_pos = (self.food.x, self.food.y) if self.food else None
            self.snake.move(magnet_active, food_pos)
            
            # 检查碰撞
            obstacle_list = self.obstacles.obstacles if self.obstacles else []
            if self.snake.check_collision(obstacle_list):
                self.end_game()
                continue
            
            # 检查是否吃到食物
            if self.food and self.snake.x == self.food.x and self.snake.y == self.food.y:
                # 蛇身增长
                self.snake.grow()
                self.foods_eaten += 1
                
                # 计算得分
                points = 10
                if self.food.is_special:
                    points = 50
                
                score_multiplier = self.get_score_multiplier()
                earned_score = int(points * score_multiplier)
                self.score += earned_score
                
                # 添加粒子效果
                theme_settings = THEMES[self.current_theme]
                self.game_effect.add_particle(
                    self.food.x + DEFAULT_BLOCK_SIZE//2, 
                    self.food.y + DEFAULT_BLOCK_SIZE//2, 
                    GOLD if self.food.is_special else theme_settings['food']
                )
                
                # 显示得分提示
                if self.food.is_special:
                    self.game_notification.add_notification(
                        f"吃到特殊食物! +{earned_score}分", 
                        'success'
                    )
                
                # 检查升级
                self.check_level_up()
                
                # 生成新食物
                obstacle_list = self.obstacles.obstacles if self.obstacles else []
                self.food = AdvancedFood(
                    self.snake.body, 
                    obstacle_list,
                    color=theme_settings['food']
                )
                
                # 检查是否生成道具
                self.spawn_powerup()
            
            # 检查是否吃到道具
            if self.powerup and self.snake.x == self.powerup.x and self.snake.y == self.powerup.y:
                # 激活道具效果
                powerup_type = self.powerup.type
                settings = POWERUPS[powerup_type]
                
                # 特殊处理：奖励分数
                if powerup_type == 'bonus':
                    bonus_score = int(30 * self.get_score_multiplier())
                    self.score += bonus_score
                    self.game_notification.add_notification(
                        f"获得奖励分数! +{bonus_score}分",
                        'success'
                    )
                else:
                    self.snake.activate_powerup(powerup_type, settings['duration'])
                    self.game_notification.add_notification(
                        f"获得道具: {settings['symbol']} {settings['name']}",
                        'success'
                    )
                
                # 更新玩家统计
                player = self.data_manager.get_current_player()
                player.powerups_collected += 1
                self.data_manager.save_data()
                
                # 添加粒子效果
                self.game_effect.add_particle(
                    self.powerup.x + DEFAULT_BLOCK_SIZE//2,
                    self.powerup.y + DEFAULT_BLOCK_SIZE//2,
                    settings['color'],
                    count=12
                )
                
                self.powerup = None
            
            # 更新特效
            self.game_effect.update_background(self.score, self.level)
            self.game_effect.update_particles()
            
            # 更新提示
            self.game_notification.update()
            
            # 绘制
            self.game_effect.draw_background(self.screen)
            self.draw_score_board()
            
            if self.obstacles:
                self.obstacles.draw(self.screen)
            
            self.snake.draw(self.screen)
            
            if self.food:
                self.food.draw(self.screen)
            
            if self.powerup:
                self.powerup.draw(self.screen, self.font_icon)
            
            self.game_effect.draw_particles(self.screen)
            self.game_notification.draw(self.screen, self.font_small)
            
            pygame.display.update()
            
            # 控制游戏速度
            clock.tick(self.get_game_speed())
        
        pygame.quit()
        quit()


def main():
    """主函数"""
    game = AdvancedSnakeGame()
    game.game_loop()


if __name__ == "__main__":
    main()
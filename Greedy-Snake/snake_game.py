"""
贪吃蛇桌面游戏（Python + Pygame）

核心特性：
- 窗口大小：800x600 像素
- 网格单位：20 像素
- 初始移动方向：向右
- 方向键控制：↑ ↓ ← →
- 食物为红色方块，每吃一个增长 1 节，+10 分
- 撞墙或撞到自身游戏结束
- 包含开始界面与结束界面
- 随得分增加蛇速度逐渐加快
- 视觉风格简洁明快

运行：
  python snake_game.py
"""

import sys
import random
import pygame
import os
import json


# ---------------------- 配置与常量 ----------------------
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 20

# 基于窗口与单元大小计算网格尺寸（列与行）
GRID_COLS = WINDOW_WIDTH // CELL_SIZE
GRID_ROWS = WINDOW_HEIGHT // CELL_SIZE

# 颜色定义（简洁明快）
WHITE = (245, 245, 245)
BLACK = (25, 25, 25)
GRAY = (220, 220, 220)
GREEN = (56, 181, 66)
RED = (230, 57, 70)
BLUE = (63, 114, 175)
BLUE_DARK = (44, 92, 153)

# 初始速度（帧率）。将随得分增加逐步提高。
BASE_SPEED = 10  # 初始帧率（每秒移动步数）
MAX_SPEED = 30   # 最大帧率上限，防止过快


# ---------------------- 工具函数 ----------------------
def grid_to_pixel(pos):
    """将网格坐标转换为像素坐标（左上角）。"""
    x, y = pos
    return x * CELL_SIZE, y * CELL_SIZE


def draw_rect_cell(surface, color, pos):
    """绘制一个单元格大小的矩形。pos 为网格坐标。"""
    px, py = grid_to_pixel(pos)
    pygame.draw.rect(surface, color, (px, py, CELL_SIZE, CELL_SIZE))


def random_food_position(snake_positions):
    """生成一个不与蛇重叠的随机食物网格坐标。"""
    while True:
        pos = (random.randint(0, GRID_COLS - 1), random.randint(0, GRID_ROWS - 1))
        if pos not in snake_positions:
            return pos


def draw_grid(surface):
    """绘制淡灰色网格线，提升视觉层次。"""
    for x in range(0, WINDOW_WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (x, 0), (x, WINDOW_HEIGHT), 1)
    for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRAY, (0, y), (WINDOW_WIDTH, y), 1)


def draw_text_center(surface, text, font, color, y_offset=0):
    """在屏幕水平居中位置绘制文字，可设置垂直偏移。"""
    render = font.render(text, True, color)
    rect = render.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + y_offset))
    surface.blit(render, rect)


def draw_score(surface, font, score):
    """在左上角绘制当前分数。"""
    txt = font.render(f"Score: {score}", True, BLACK)
    surface.blit(txt, (10, 8))


def compute_speed(score):
    """根据当前得分计算速度（帧率），逐步加快但设置上限。每 10 分（吃 1 个食物）提升约 1 FPS。"""
    boosted = BASE_SPEED + score // 10
    return min(MAX_SPEED, boosted)


# ---------------------- 游戏主循环 ----------------------
def main():
    pygame.init()

    # 创建窗口与时钟
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Greedy Snake")
    clock = pygame.time.Clock()

    # 字体：标题、副文与常规文本
    title_font = pygame.font.SysFont(None, 72)
    large_font = pygame.font.SysFont(None, 36)
    small_font = pygame.font.SysFont(None, 28)

    # 游戏状态：START -> RUNNING -> GAME_OVER
    state = "START"

    # 开始按钮矩形（居中偏下）
    btn_w, btn_h = 240, 64
    start_button_rect = pygame.Rect(
        (WINDOW_WIDTH - btn_w) // 2,
        (WINDOW_HEIGHT // 2) + 90,
        btn_w,
        btn_h,
    )

    # 结束界面重开按钮（与开始按钮位置与尺寸一致）
    restart_button_rect = pygame.Rect(
        (WINDOW_WIDTH - btn_w) // 2,
        (WINDOW_HEIGHT // 2) + 90,
        btn_w,
        btn_h,
    )

    # 蛇初始位置：居中，长度为 3，初始方向向右
    def init_game_state():
        start_x = GRID_COLS // 2
        start_y = GRID_ROWS // 2
        snake = [(start_x - 2, start_y), (start_x - 1, start_y), (start_x, start_y)]
        direction = (1, 0)  # 向右
        score = 0
        food = random_food_position(snake)
        return snake, direction, score, food

    snake, direction, score, food = init_game_state()
    # 记录下一步方向，使方向键在下一次移动步立即生效
    next_direction = direction
    # 记录最后一次移动时间，用于解耦渲染帧率与移动速度
    last_move_time = pygame.time.get_ticks()
    # 游戏结束时只记录一次分数
    game_over_recorded = False
    # 加载积分榜
    # ---------------------- 排行榜函数 ----------------------
    def _scores_path():
        return os.path.join(os.path.dirname(__file__), "scores.json")
    
    
    def load_scores():
        try:
            with open(_scores_path(), "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [int(x) for x in data]
        except Exception:
            return []
        return []
    
    
    def save_scores(scores):
        try:
            with open(_scores_path(), "w", encoding="utf-8") as f:
                json.dump(scores, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    
    def update_scores(new_score):
        scores = load_scores()
        scores.append(int(new_score))
        scores = sorted(scores, reverse=True)[:10]
        save_scores(scores)
        return scores
    
    
    def draw_leaderboard(surface, font, scores, title="Top 10"):
        x = WINDOW_WIDTH - 280
        y = 80
        header = font.render(title, True, BLACK)
        surface.blit(header, (x, y))
        y += 28
        for idx, s in enumerate(scores[:10], start=1):
            line = font.render(f"{idx:2d}. {s}", True, BLACK)
            surface.blit(line, (x, y))
            y += 24
    
    scores_list = load_scores()

    # 方向变更时避免 180° 反向（例如右->左），以保持玩法合理
    def can_change_dir(current, new):
        cx, cy = current
        nx, ny = new
        return (cx + nx, cy + ny) != (0, 0)

    while True:
        # 事件处理（所有状态通用的退出处理）
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

                if state == "START":
                    # 任意方向键或回车开始
                    if event.key in (pygame.K_RETURN, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT):
                        state = "RUNNING"
                        last_move_time = pygame.time.get_ticks()
                        game_over_recorded = False
                
                elif state == "GAME_OVER":
                    # 支持 Enter/Space/R 重开
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                        snake, direction, score, food = init_game_state()
                        next_direction = direction
                        last_move_time = pygame.time.get_ticks()
                        game_over_recorded = False
                        state = "RUNNING"

                elif state == "RUNNING":
                    # 方向键控制（使用下一步方向缓冲），移动逻辑在事件循环后执行
                    if event.key == pygame.K_UP:
                        new_dir = (0, -1)
                        if can_change_dir(direction, new_dir):
                            next_direction = new_dir
                    elif event.key == pygame.K_DOWN:
                        new_dir = (0, 1)
                        if can_change_dir(direction, new_dir):
                            next_direction = new_dir
                    elif event.key == pygame.K_LEFT:
                        new_dir = (-1, 0)
                        if can_change_dir(direction, new_dir):
                            next_direction = new_dir
                    elif event.key == pygame.K_RIGHT:
                        new_dir = (1, 0)
                        if can_change_dir(direction, new_dir):
                            next_direction = new_dir

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "START" and start_button_rect.collidepoint(event.pos):
                    state = "RUNNING"
                    last_move_time = pygame.time.get_ticks()
                    game_over_recorded = False
                elif state == "GAME_OVER" and restart_button_rect.collidepoint(event.pos):
                    snake, direction, score, food = init_game_state()
                    next_direction = direction
                    last_move_time = pygame.time.get_ticks()
                    game_over_recorded = False
                    state = "RUNNING"

        # 事件处理结束后，按状态驱动移动与绘制
        screen.fill(WHITE)
        draw_grid(screen)

        if state == "START":
            # 标题与提示文本位置下移，避免与按钮重叠
            draw_text_center(screen, "Greedy Snake", title_font, BLACK, y_offset=-120)
            draw_text_center(screen, "Click Start or Press Enter/Arrows", large_font, BLACK, y_offset=-50)
            draw_text_center(screen, "Esc to Quit", small_font, BLACK, y_offset=-10)

            # 可点击的开始按钮（鼠标悬停高亮）
            mouse_pos = pygame.mouse.get_pos()
            is_hover = start_button_rect.collidepoint(mouse_pos)
            btn_color = BLUE_DARK if is_hover else BLUE
            pygame.draw.rect(screen, btn_color, start_button_rect, border_radius=8)
            btn_text = large_font.render("Start", True, WHITE)
            text_rect = btn_text.get_rect(center=start_button_rect.center)
            screen.blit(btn_text, text_rect)

            # 排行榜
            draw_leaderboard(screen, small_font, scores_list, title="Top Scores")

        elif state == "GAME_OVER":
            draw_text_center(screen, "Game Over", title_font, RED, y_offset=-120)
            draw_text_center(screen, f"Score: {score}", large_font, BLACK, y_offset=-50)
            draw_text_center(screen, "Click Restart or Press Enter/Space/R", small_font, BLACK, y_offset=-10)

            # 可点击的重开按钮（鼠标悬停高亮）
            mouse_pos = pygame.mouse.get_pos()
            is_hover = restart_button_rect.collidepoint(mouse_pos)
            btn_color = BLUE_DARK if is_hover else BLUE
            pygame.draw.rect(screen, btn_color, restart_button_rect, border_radius=8)
            btn_text = large_font.render("Restart", True, WHITE)
            text_rect = btn_text.get_rect(center=restart_button_rect.center)
            screen.blit(btn_text, text_rect)

            # 排行榜
            draw_leaderboard(screen, small_font, scores_list, title="Top Scores")

        elif state == "RUNNING":
            # 计算速度并限制最大值（用于移动计时器）
            snake_speed = compute_speed(score)
            move_interval = max(16, int(1000 / snake_speed))
            now = pygame.time.get_ticks()
            if now - last_move_time >= move_interval:
                # 在每一步移动前应用最新的下一步方向，保证响应迅速
                direction = next_direction
                hx, hy = snake[-1]
                dx, dy = direction
                new_head = (hx + dx, hy + dy)
                # 撞墙判定
                out_of_bounds = (
                    new_head[0] < 0 or new_head[0] >= GRID_COLS or
                    new_head[1] < 0 or new_head[1] >= GRID_ROWS
                )
                if out_of_bounds:
                    state = "GAME_OVER"
                    if not game_over_recorded:
                        scores_list = update_scores(score)
                        game_over_recorded = True
                else:
                    # 撞自身判定（新头与身体重叠）。
                    if new_head in snake:
                        state = "GAME_OVER"
                        if not game_over_recorded:
                            scores_list = update_scores(score)
                            game_over_recorded = True
                    else:
                        # 先添加头部
                        snake.append(new_head)
                        # 是否吃到食物
                        if new_head == food:
                            score += 10
                            food = random_food_position(snake)
                            # 不移除尾部，实现增长一节
                        else:
                            # 正常移动：移除尾部
                            snake.pop(0)
                last_move_time = now

            # 绘制食物与蛇
            draw_rect_cell(screen, RED, food)
            for segment in snake:
                draw_rect_cell(screen, GREEN, segment)

            # 绘制分数
            draw_score(screen, small_font, score)

        # 固定渲染为 60FPS，提高输入采样与响应
        clock.tick(60)

        # 刷新屏幕
        pygame.display.flip()


if __name__ == "__main__":
    main()
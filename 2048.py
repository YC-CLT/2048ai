import pygame, random, math, time, pickle
from pygame.locals import *
from copy import deepcopy

gameMap = [[0 for _ in range(4)] for _ in range(4)]  # 游戏地图
SIDE = 90  # 方块边长(像素)
score = 0  # 计分
step = 0  # 有效操作步数
high_score = 0  # 最高分记录
auto_play = False  # AI自动玩模式

pygame.init()
screen = pygame.display.set_mode((410, 550))
pygame.display.set_caption("2048游戏 - 增强版")
bg_color = (187, 173, 160)
isGameOver = False
isWin = False

# 加载字体
pygame.font.init()
try:
    title_font = pygame.font.SysFont("Microsoft YaHei", 36, True)
    score_font = pygame.font.SysFont("Microsoft YaHei", 24, True)
    info_font = pygame.font.SysFont("Microsoft YaHei", 18)
except:
    title_font = pygame.font.Font(None, 36)
    score_font = pygame.font.Font(None, 24)
    info_font = pygame.font.Font(None, 18)


def getBlockColor(num):  # 获取每个数值对应的块的颜色
    colors = {
        2: (238, 228, 218),
        4: (237, 224, 200),
        8: (242, 177, 121),
        16: (245, 149, 99),
        32: (246, 124, 95),
        64: (247, 96, 63),
        128: (237, 209, 124),
        256: (237, 206, 109),
        512: (237, 203, 93),
        1024: (237, 201, 79),
        2048: (237, 197, 62),
        4096: (249, 139, 73),
        8192: (251, 132, 57),
        16384: (252, 118, 38),
        32768: (252, 118, 38),
        65536: (252, 118, 38),
        131072: (252, 118, 38)
    }
    return colors.get(num, (36, 36, 36))


def show():  # 窗口内容的显示
    screen.fill(bg_color)  # 清空画面
    
    # 绘制标题和分数区域
    pygame.draw.rect(screen, (205, 193, 180), (10, 10, 390, 70), border_radius=8)
    
    # 显示游戏标题
    title_text = title_font.render("2048增强版", True, (124, 115, 106))
    screen.blit(title_text, (20, 20))
    
    # 显示当前分数
    score_text = score_font.render(f"分数: {score}", True, (124, 115, 106))
    screen.blit(score_text, (230, 20))
    
    # 显示最高分
    high_score_text = score_font.render(f"最高分: {high_score}", True, (124, 115, 106))
    screen.blit(high_score_text, (230, 45))
    
    # 绘制游戏区域
    spacing = 10  # 方块间距
    game_area_top = 90  # 游戏区域顶部位置
    
    # 绘制gameMap
    for i in range(len(gameMap)):  # 遍历每一行
        for j in range(len(gameMap[0])):
            leftPos = j * (SIDE + spacing) + 10  # 方块左侧位置
            topPos = i * (SIDE + spacing) + game_area_top  # 方块顶部位置
            
            # 绘制方块背景
            pygame.draw.rect(screen, (205, 193, 180), (leftPos, topPos, SIDE, SIDE), border_radius=8)
            
            if gameMap[i][j] != 0:
                # 绘制方块主体
                pygame.draw.rect(screen, getBlockColor(gameMap[i][j]), (leftPos, topPos, SIDE, SIDE), border_radius=8)
                
                # 优化字体大小计算
                num_str = str(gameMap[i][j])
                # 根据数字位数动态调整字体大小
                if len(num_str) <= 2:
                    font_size = 48
                elif len(num_str) == 3:
                    font_size = 36
                elif len(num_str) == 4:
                    font_size = 28
                else:
                    font_size = 24
                
                font_block = pygame.font.SysFont("Microsoft YaHei", font_size, True)
                
                # 字体颜色：浅色方块用深色，深色方块用浅色
                if gameMap[i][j] <= 4:
                    fontColor = (124, 115, 106)
                else:
                    fontColor = (249, 246, 242)
                
                # 设置文字
                text_blockNum = font_block.render(num_str, True, fontColor)
                
                # 精确计算居中位置
                text_rect = text_blockNum.get_rect(center=(leftPos + SIDE/2, topPos + SIDE/2))
                
                # 显示文字
                screen.blit(text_blockNum, text_rect)
    
    # 显示游戏状态信息
    game_status = referee()
    
    # 显示操作提示
    tips_text = info_font.render("使用WASD或方向键移动方块", True, (124, 115, 106))
    screen.blit(tips_text, (10, game_area_top + 4*(SIDE + spacing) - 5))
    
    restart_text = info_font.render("按R键重新开始游戏, 按空格键切换AI模式", True, (124, 115, 106))
    screen.blit(restart_text, (10, game_area_top + 4*(SIDE + spacing) + 15))
    
    # 显示AI自动玩状态
    auto_text = info_font.render(f"AI自动玩: {'开启' if auto_play else '关闭'}", True, (237, 197, 128) if auto_play else (124, 115, 128))
    screen.blit(auto_text, (10, game_area_top + 4*(SIDE + spacing) + 35))

    # 判断游戏状态
    if game_status == 1:  # 胜利
        global isWin
        isWin = True
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 128))
        screen.blit(overlay, (0, 0))
        
        win_text = title_font.render("恭喜胜利！", True, (237, 197, 62))
        win_rect = win_text.get_rect(center=(screen.get_width()/2, screen.get_height()/2 - 20))
        screen.blit(win_text, win_rect)
        
        continue_text = info_font.render("按任意键继续游戏", True, (124, 115, 106))
        continue_rect = continue_text.get_rect(center=(screen.get_width()/2, screen.get_height()/2 + 20))
        screen.blit(continue_text, continue_rect)
        
    elif game_status == 2:  # 游戏结束
        global isGameOver
        isGameOver = True
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        screen.blit(overlay, (0, 0))
        
        game_over_text = title_font.render("游戏结束！", True, (255, 255, 255))
        game_over_rect = game_over_text.get_rect(center=(screen.get_width()/2, screen.get_height()/2 - 20))
        screen.blit(game_over_text, game_over_rect)
        
        restart_text = info_font.render("按R键重新开始", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(screen.get_width()/2, screen.get_height()/2 + 20))
        screen.blit(restart_text, restart_rect)

    # 更新画面，让所有绘制显示出来
    pygame.display.flip()


def getRandomPos():  # 获取随机位置，而且该位置的数值必须为0
    randomX = random.randint(0, len(gameMap) - 1)
    randomY = random.randint(0, len(gameMap[0]) - 1)
    if gameMap[randomX][randomY] != 0:
        return getRandomPos()
    else:
        return [randomX, randomY]


def referee():  # 判断游戏输赢 (可继续游戏0, 赢1, 输2)
    # 检查是否达到2048（胜利）
    for row in gameMap:
        if 2048 in row:
            return 1
    
    # 检查是否有空格
    for row in gameMap:
        if 0 in row:
            return 0
    
    # 检查是否有相邻的相同数字
    for i in range(len(gameMap)):
        for j in range(len(gameMap[0])):
            # 检查右侧
            if j < len(gameMap[0]) - 1 and gameMap[i][j] == gameMap[i][j + 1]:
                return 0
            # 检查下方
            if i < len(gameMap) - 1 and gameMap[i][j] == gameMap[i + 1][j]:
                return 0
    
    return 2  # 游戏结束


def resetGame():  # 重置游戏
    global gameMap, score, step, isGameOver, isWin, high_score
    gameMap = [[0 for _ in range(4)] for _ in range(4)]
    if score > high_score:
        high_score = score
    score = 0
    step = 0
    isGameOver = False
    isWin = False
    makeMap()

def makeMap():  # 游戏开始时，生成两个方块
    block1 = getRandomPos()
    block2 = getRandomPos()
    if random.randint(0, 9) == 0:
        gameMap[block1[0]][block1[1]] = 4
    else:
        gameMap[block1[0]][block1[1]] = 2
    gameMap[block2[0]][block2[1]] = 2

def move_row_left(row):
    """将一行向左移动并合并"""
    # 移除所有0
    new_row = [i for i in row if i != 0]
    
    # 合并相邻的相同数字
    for i in range(len(new_row) - 1):
        if new_row[i] == new_row[i + 1]:
            new_row[i] *= 2
            new_row[i + 1] = 0
    
    # 再次移除0
    new_row = [i for i in new_row if i != 0]
    
    # 填充0到原长度
    new_row.extend([0] * (len(row) - len(new_row)))
    return new_row

def move_left(grid):
    """整个网格向左移动"""
    new_grid = []
    for row in grid:
        new_grid.append(move_row_left(row))
    return new_grid

def move_right(grid):
    """整个网格向右移动"""
    new_grid = []
    for row in grid:
        reversed_row = row[::-1]
        moved_row = move_row_left(reversed_row)
        new_grid.append(moved_row[::-1])
    return new_grid

def move_up(grid):
    """整个网格向上移动"""
    # 转置网格
    transposed = list(map(list, zip(*grid)))
    # 向左移动（相当于向上）
    moved = move_left(transposed)
    # 转置回来
    return list(map(list, zip(*moved)))

def move_down(grid):
    """整个网格向下移动"""
    # 转置网格
    transposed = list(map(list, zip(*grid)))
    # 向右移动（相当于向下）
    moved = move_right(transposed)
    # 转置回来
    return list(map(list, zip(*moved)))


def evaluate_board(board):
    """优化后的棋盘状态评估函数"""
    empty_cells = 0
    max_tile = 0
    smoothness = 0
    monotonicity = 0
    corner_bonus = 0
    potential_merges = 0
    
    # 计算空格数量和最大方块
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == 0:
                empty_cells += 1
            else:
                max_tile = max(max_tile, board[i][j])
                
                # 角落奖励：大数字在角落有额外奖励
                if (i == 0 or i == len(board)-1) and (j == 0 or j == len(board[0])-1):
                    corner_bonus += board[i][j] * 0.5
                
                # 平滑度：相邻方块值差越小越好
                if i < len(board) - 1 and board[i+1][j] != 0:
                    smoothness -= abs(board[i][j] - board[i+1][j])
                if j < len(board[0]) - 1 and board[i][j+1] != 0:
                    smoothness -= abs(board[i][j] - board[i][j+1])
                
                # 潜在合并机会
                if i < len(board) - 1 and board[i][j] == board[i+1][j]:
                    potential_merges += board[i][j]
                if j < len(board[0]) - 1 and board[i][j] == board[i][j+1]:
                    potential_merges += board[i][j]
    
    # 单调性：检查行列是否有序（蛇形模式）
    for i in range(len(board)):
        for j in range(len(board[0]) - 1):
            if (i % 2 == 0 and board[i][j] > board[i][j+1]) or \
               (i % 2 == 1 and board[i][j] < board[i][j+1]):
                monotonicity += board[i][j] * 0.1
    
    for j in range(len(board[0])):
        for i in range(len(board) - 1):
            if (j % 2 == 0 and board[i][j] > board[i+1][j]) or \
               (j % 2 == 1 and board[i][j] < board[i+1][j]):
                monotonicity += board[i][j] * 0.1
    
    # 综合评分（优化权重）
    final_score = (
        empty_cells * 200 +           # 空格最重要
        max_tile * 20 +               # 最大方块权重
        smoothness * 0.2 +            # 平滑度
        monotonicity +                # 单调性
        corner_bonus +                # 角落奖励
        potential_merges * 5 +        # 潜在合并机会
        math.log(max_tile) * 50 if max_tile > 0 else 0  # 对数增长奖励
    )
    
    return final_score

def getBestKeyDP(depth=3, adaptive_depth=True):
    """优化后的动态规划AI算法
    
    Args:
        depth: 基础搜索深度
        adaptive_depth: 是否启用自适应深度（根据空格数量调整）
    """
    wasdKey = ["w", "a", "s", "d"]
    
    # 缓存机制：存储已评估的状态
    cache = {}
    
    def board_to_key(board):
        """将棋盘转换为缓存键"""
        return tuple(tuple(row) for row in board)
    
    def dp_search(board, current_depth, alpha, beta, is_maximizing, max_depth):
        """优化的递归DP搜索函数"""
        
        # 缓存检查
        board_key = (board_to_key(board), current_depth, is_maximizing)
        if board_key in cache:
            return cache[board_key]
        
        # 终止条件：达到最大深度
        if current_depth == 0:
            result = evaluate_board(board), None
            cache[board_key] = result
            return result
        
        # 快速游戏结束检查
        empty_count = sum(row.count(0) for row in board)
        if empty_count == 0:
            # 检查是否真的游戏结束
            can_move = False
            for i in range(len(board)):
                for j in range(len(board[0])):
                    if (i < len(board) - 1 and board[i][j] == board[i+1][j]) or \
                       (j < len(board[0]) - 1 and board[i][j] == board[i][j+1]):
                        can_move = True
                        break
                if can_move:
                    break
            if not can_move:
                result = evaluate_board(board), None
                cache[board_key] = result
                return result
        
        if is_maximizing:
            # 玩家回合：选择最佳移动方向
            best_score = float('-inf')
            best_move = None
            
            # 预评估移动方向，按预期收益排序
            move_evaluations = []
            for move in wasdKey:
                test_board = deepcopy(board)
                
                # 执行移动
                if move == "w":
                    new_board = move_up(test_board)
                elif move == "s":
                    new_board = move_down(test_board)
                elif move == "a":
                    new_board = move_left(test_board)
                elif move == "d":
                    new_board = move_right(test_board)
                
                # 跳过无效移动
                if new_board == test_board:
                    continue
                
                # 快速评估当前移动的收益
                quick_score = evaluate_board(new_board)
                move_evaluations.append((quick_score, move, new_board))
            
            # 按预期收益排序，优先搜索有希望的移动
            move_evaluations.sort(reverse=True, key=lambda x: x[0])
            
            if not move_evaluations:
                result = evaluate_board(board), None
                cache[board_key] = result
                return result
            
            # 搜索最有希望的移动
            for quick_score, move, new_board in move_evaluations:
                # 自适应深度：空格多时搜索更深
                actual_depth = min(current_depth, max_depth)
                if empty_count > 6 and adaptive_depth:
                    actual_depth = min(current_depth + 1, max_depth + 1)
                
                score, _ = dp_search(new_board, actual_depth - 1, alpha, beta, False, max_depth)
                
                # Alpha-Beta剪枝
                if score > best_score:
                    best_score = score
                    best_move = move
                alpha = max(alpha, best_score)
                
                # 激进剪枝：如果当前移动明显优于其他，提前终止
                if best_score > alpha + 1000 and len(move_evaluations) > 1:
                    break
                
                if beta <= alpha:
                    break
            
            result = best_score, best_move
            cache[board_key] = result
            return result
        
        else:
            # 电脑回合：模拟最坏情况的新方块生成
            min_score = float('inf')
            
            # 获取所有空格位置
            empty_positions = []
            for i in range(len(board)):
                for j in range(len(board[0])):
                    if board[i][j] == 0:
                        empty_positions.append((i, j))
            
            if not empty_positions:
                result = evaluate_board(board), None
                cache[board_key] = result
                return result
            
            # 智能选择最危险的放置位置
            dangerous_positions = []
            for pos in empty_positions:
                danger_score = 0
                i, j = pos
                
                # 评估位置的危险程度
                if (i == 0 or i == len(board)-1) and (j == 0 or j == len(board[0])-1):
                    danger_score -= 50  # 角落相对安全
                elif i == 0 or i == len(board)-1 or j == 0 or j == len(board[0])-1:
                    danger_score -= 20  # 边缘相对安全
                else:
                    danger_score += 30  # 中间位置危险
                
                # 检查周围是否有大数字
                for di, dj in [(0,1),(1,0),(0,-1),(-1,0)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < len(board) and 0 <= nj < len(board[0]):
                        if board[ni][nj] > 0:
                            danger_score += board[ni][nj] * 0.1
                
                dangerous_positions.append((danger_score, pos))
            
            # 选择最危险的3个位置进行测试
            dangerous_positions.sort(reverse=True, key=lambda x: x[0])
            test_positions = [pos for _, pos in dangerous_positions[:min(3, len(dangerous_positions))]]
            
            # 测试放置2和4
            for value in [2, 4]:
                for pos in test_positions:
                    test_board = deepcopy(board)
                    test_board[pos[0]][pos[1]] = value
                    
                    score, _ = dp_search(test_board, current_depth - 1, alpha, beta, True, max_depth)
                    min_score = min(min_score, score)
                    
                    # Alpha-Beta剪枝
                    beta = min(beta, min_score)
                    if beta <= alpha:
                        break
                if beta <= alpha:
                    break
            
            result = min_score, None
            cache[board_key] = result
            return result
    
    # 自适应深度调整
    empty_count = sum(row.count(0) for row in gameMap)
    actual_depth = depth
    if adaptive_depth:
        if empty_count > 8:
            actual_depth = min(depth + 2, 5)  # 空格多时搜索更深
        elif empty_count < 4:
            actual_depth = max(depth - 1, 2)  # 空格少时搜索较浅
    
    # 开始DP搜索
    alpha = float('-inf')
    beta = float('inf')
    
    best_score, best_move = dp_search(gameMap, actual_depth, alpha, beta, True, actual_depth)
    
    # 如果没有找到有效移动，使用简单策略作为备选
    if best_move is None:
        return getBestKeySimple()
    
    return best_move

def getBestKeySimple():  # 保留原简单算法作为备选
    """计算上下左右所得分数，返回加分最高的方向，没有最高的则返回随机方向"""
    wasdKey = ["w", "a", "s", "d"]
    keyScores = [0, 0, 0, 0]
    
    # 测试每个方向的移动效果
    for idx, key in enumerate(wasdKey):
        testMap = deepcopy(gameMap)
        
        # 根据方向移动
        if key == "w":
            newMap = move_up(testMap)
        elif key == "s":
            newMap = move_down(testMap)
        elif key == "a":
            newMap = move_left(testMap)
        elif key == "d":
            newMap = move_right(testMap)
        
        # 如果移动无效，给低分
        if newMap == testMap:
            keyScores[idx] = -1000
            continue
        
        # 计算分数：合并得分 + 空格数量 + 大数字位置权重
        score = 0
        empty_cells = 0
        
        for i in range(len(newMap)):
            for j in range(len(newMap[0])):
                if newMap[i][j] == 0:
                    empty_cells += 1
                else:
                    # 大数字放在角落和边缘有额外权重
                    position_weight = 0
                    if (i == 0 or i == len(newMap)-1) and (j == 0 or j == len(newMap[0])-1):
                        position_weight = 3  # 角落最高权重
                    elif i == 0 or i == len(newMap)-1 or j == 0 or j == len(newMap[0])-1:
                        position_weight = 2  # 边缘中等权重
                    
                    score += newMap[i][j] * (1 + position_weight * 0.1)
        
        # 优先选择空格多的方向
        keyScores[idx] = score + empty_cells * 10
    
    # 选择最高分的方向
    max_score = max(keyScores)
    if max_score <= 0:  # 所有方向都无效
        return random.choice(wasdKey)
    
    best_directions = [wasdKey[i] for i, score in enumerate(keyScores) if score == max_score]
    return random.choice(best_directions)  # 如果多个方向分数相同，随机选择一个


def getBestKeyML():
    """使用训练好的机器学习模型选择最佳移动方向
    
    Returns:
        str: 最佳移动方向 ('w', 'a', 's', 'd')
    """
    wasdKey = ["w", "a", "s", "d"]
    
    try:
        # 加载训练好的模型
        model_path = "./tmp/nTupleNewrok_17028games.pkl"
        with open(model_path, 'rb') as f:
            data = pickle.load(f)
        # 模型文件包含 (n_games, agent) 元组
        if isinstance(data, tuple) and len(data) == 2:
            n_games, agent = data
        else:
            agent = data
        
        # 转换当前游戏状态为模型期望的格式
        # 将游戏地图中的值转换为2的幂次的指数
        # 例如：2 -> 1, 4 -> 2, 8 -> 3, 16 -> 4, 0 -> 0
        board_state = []
        for row in gameMap:
            for cell in row:
                if cell == 0:
                    board_state.append(0)
                else:
                    # 计算log2值
                    board_state.append(int(math.log2(cell)))
        
        # 调用模型的best_action方法获取最佳动作
        action = agent.best_action(board_state)
        
        # 转换模型返回的动作索引为游戏控制键
        # 模型返回: 0=UP, 1=RIGHT, 2=DOWN, 3=LEFT
        # 游戏控制: 'w'=UP, 'd'=RIGHT, 's'=DOWN, 'a'=LEFT
        action_map = {0: 'w', 1: 'd', 2: 's', 3: 'a'}
        best_key = action_map.get(action, 'w')
        
        # 验证移动是否有效
        test_map = deepcopy(gameMap)
        if best_key == "w":
            new_map = move_up(test_map)
        elif best_key == "s":
            new_map = move_down(test_map)
        elif best_key == "a":
            new_map = move_left(test_map)
        elif best_key == "d":
            new_map = move_right(test_map)
        
        # 如果移动无效，使用DP算法作为备选
        if new_map == test_map:
            return getBestKeyDP(depth=2)
        
        return best_key
    except Exception as e:
        # 如果模型加载或预测失败，使用DP算法作为备选
        print(f"ML model error: {e}")
        return getBestKeyDP(depth=2)


if __name__ == "__main__":
    # pygame init
    clock = pygame.time.Clock()
    run = True

    makeMap()
    show()  # 展示初始地图
    
    while run:
        clock.tick(60)
        key = ""
        
        # 监听事件
        for event in pygame.event.get():
            if event.type == QUIT:  # 按下窗口右上角关闭键
                run = False
                break
            
            if event.type == KEYDOWN:  # 键盘按键事件
                # 重新开始游戏
                if event.key == K_r:
                    resetGame()
                    show()
                    continue
                
                # 如果游戏结束，按任意键继续
                if isGameOver and event.key != K_r:
                    resetGame()
                    show()
                    continue
                
                # 如果游戏胜利，按任意键继续
                if isWin and event.key != K_r:
                    isWin = False  # 继续游戏
                    show()
                    continue
                
                # 游戏操作按键
                if event.key == K_w or event.key == K_UP:
                    key = "w"
                elif event.key == K_a or event.key == K_LEFT:
                    key = "a"
                elif event.key == K_s or event.key == K_DOWN:
                    key = "s"
                elif event.key == K_d or event.key == K_RIGHT:
                    key = "d"
                elif event.key == K_SPACE:  # 空格键切换AI自动玩模式
                    auto_play = not auto_play

        # 处理游戏操作
        if not isGameOver and not isWin:
            # AI自动玩模式
            if auto_play:
                key = getBestKeyML()
                # 添加小延迟，让AI移动可见
                pygame.time.delay(10)
            
            if key:
                hasMoved = False
                
                # 保存移动前的游戏地图
                oldMap = deepcopy(gameMap)
                
                # 根据按键方向移动网格
                if key == "w":
                    gameMap = move_up(gameMap)
                elif key == "s":
                    gameMap = move_down(gameMap)
                elif key == "a":
                    gameMap = move_left(gameMap)
                elif key == "d":
                    gameMap = move_right(gameMap)
                
                # 检查是否有移动发生
                if gameMap != oldMap:
                    hasMoved = True
                    # 计算移动后的分数变化
                    # 遍历新地图，找出合并的方块
                    for i in range(len(gameMap)):
                        for j in range(len(gameMap[0])):
                            # 查找可能的合并来源
                            if gameMap[i][j] > oldMap[i][j]:
                                # 检查上下左右四个方向是否有相同值的方块
                                for di, dj in [(-1,0),(1,0),(0,-1),(0,1)]:
                                    ni, nj = i + di, j + dj
                                    if 0 <= ni < len(oldMap) and 0 <= nj < len(oldMap[0]):
                                        if oldMap[ni][nj] == gameMap[i][j] // 2:
                                            score += gameMap[i][j]
                                            break
                    
                    # 如果有移动，生成新方块
                    if hasMoved:
                        step += 1  # 移动次数加一
                        randomPos = getRandomPos()
                        if random.randint(0, 9) == 0:
                            gameMap[randomPos[0]][randomPos[1]] = 4
                        else:
                            gameMap[randomPos[0]][randomPos[1]] = 2
        
        # 更新显示
        show()
    
    pygame.quit()
    exit(0)  # 0代表正常退出
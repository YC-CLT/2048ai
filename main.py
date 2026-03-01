import numpy as np
from game import Board
from game import IllegalAction, GameOver
from agent import nTupleNewrok
import pickle
import multiprocessing

from collections import namedtuple

"""
词汇表
--------------

Transition（转换）: 转换表示棋盘从一个状态转换到下一个状态的过程。它包含棋盘状态(s)、执行的动作(a)、
执行动作获得的奖励(r)、应用动作后的棋盘"后置状态"(s_after)，以及在"后置状态"中添加随机方块后的棋盘"下一状态"(s_next)。

Gameplay（游戏过程）: 棋盘上的一系列转换序列(transition_history)。还报告游戏的总奖励(game_reward)和达到的最大方块值(max_tile)。
"""
Transition = namedtuple("Transition", "s, a, r, s_after, s_next")
Gameplay = namedtuple("Gameplay", "transition_history game_reward max_tile")


def play(agent, board, spawn_random_tile=False):
    "返回给定棋盘的完整游戏过程，直到达到终止状态。"
    b = Board(board)
    r_game = 0
    a_cnt = 0
    transition_history = []
    while True:
        a_best = agent.best_action(b.board)
        s = b.copyboard()
        try:
            r = b.act(a_best)
            r_game += r
            s_after = b.copyboard()
            b.spawn_tile(random_tile=spawn_random_tile)
            s_next = b.copyboard()
        except (IllegalAction, GameOver) as e:
            # 当智能体执行非法动作或棋盘已满时游戏结束
            r = None
            s_after = None
            s_next = None
            break
        finally:
            a_cnt += 1
            transition_history.append(
                Transition(s=s, a=a_best, r=r, s_after=s_after, s_next=s_next)
            )
    gp = Gameplay(
        transition_history=transition_history,
        game_reward=r_game,
        max_tile=2 ** max(b.board),
    )
    learn_from_gameplay(agent, gp)
    return gp


def learn_from_gameplay(agent, gp, alpha=0.1):
    "按逆序学习转换过程，不包括终止转换"
    for tr in gp.transition_history[:-1][::-1]:
        agent.learn(tr.s, tr.a, tr.r, tr.s_after, tr.s_next, alpha=alpha)


def load_agent(path):
    return pickle.load(path.open("rb"))


def play_worker(agent, n_games):
    """在子进程中执行游戏并返回游戏结果"""
    gameplays = []
    for _ in range(n_games):
        # 注意：这里不调用learn_from_gameplay，只返回游戏结果
        b = Board(None)
        r_game = 0
        transition_history = []
        while True:
            a_best = agent.best_action(b.board)
            s = b.copyboard()
            try:
                r = b.act(a_best)
                r_game += r
                s_after = b.copyboard()
                b.spawn_tile(random_tile=True)
                s_next = b.copyboard()
            except (IllegalAction, GameOver) as e:
                r = None
                s_after = None
                s_next = None
                break
            finally:
                transition_history.append(
                    Transition(s=s, a=a_best, r=r, s_after=s_after, s_next=s_next)
                )
        gp = Gameplay(
            transition_history=transition_history,
            game_reward=r_game,
            max_tile=2 ** max(b.board),
        )
        gameplays.append(gp)
    return gameplays


# 将棋盘状态映射到查找表(LUT)
TUPLES = [
    # 水平4元组
    [0, 1, 2, 3],
    [4, 5, 6, 7],
    [8, 9, 10, 11],
    [12, 13, 14, 15],
    # 垂直4元组
    [0, 4, 8, 12],
    [1, 5, 9, 13],
    [2, 6, 10, 14],
    [3, 7, 11, 15],
    # 所有4方块正方形
    [0, 1, 4, 5],
    [4, 5, 8, 9],
    [8, 9, 12, 13],
    [1, 2, 5, 6],
    [5, 6, 9, 10],
    [9, 10, 13, 14],
    [2, 3, 6, 7],
    [6, 7, 10, 11],
    [10, 11, 14, 15],
]

if __name__ == "__main__":
    import numpy as np

    agent = None
    # prompt to load saved agents
    from pathlib import Path

    path = Path("tmp")
    saves = list(path.glob("*.pkl"))
    if len(saves) > 0:
        print("找到 %d 个已保存的智能体:" % len(saves))
        for i, f in enumerate(saves):
            print("{:2d} - {}".format(i, str(f)))
        k = input(
            "输入ID加载智能体，直接回车创建新智能体:"
        )
        if k.strip() != "":
            k = int(k)
            n_games, agent = load_agent(saves[k])
            print("加载智能体 {}，已玩 {} 局游戏".format(saves[k].stem, n_games))
    if agent is None:
        print("初始化智能体")
        n_games = 0
        agent = nTupleNewrok(TUPLES)

    n_session = 5000
    n_episode = 100
    n_processes = 24
    print("开始训练")
    try:
        for i_se in range(n_session):
            gameplays = []
            
            # 使用多进程并行执行游戏
            if n_processes > 1:
                pool = multiprocessing.Pool(n_processes)
                results = []
                episodes_per_process = n_episode // n_processes
                
                # 为每个进程创建智能体副本
                def create_agent():
                    new_agent = nTupleNewrok(TUPLES)
                    # 复制当前智能体的LUTS
                    for i, lut in enumerate(agent.LUTS):
                        new_agent.LUTS[i] = lut.copy()
                    return new_agent
                
                # 提交任务
                for _ in range(n_processes):
                    results.append(pool.apply_async(play_worker, (create_agent(), episodes_per_process)))
                
                # 收集结果
                pool.close()
                pool.join()
                
                for res in results:
                    gameplays.extend(res.get())
            else:
                # 单进程模式（备用）
                for i_ep in range(n_episode):
                    gp = play(agent, None, spawn_random_tile=True)
                    gameplays.append(gp)
            
            # 在主进程中统一学习
            for gp in gameplays:
                learn_from_gameplay(agent, gp)
                n_games += 1
            
            n2048 = sum([1 for gp in gameplays if gp.max_tile == 2048])
            mean_maxtile = np.mean([gp.max_tile for gp in gameplays])
            maxtile = max([gp.max_tile for gp in gameplays])
            mean_gamerewards = np.mean([gp.game_reward for gp in gameplays])
            print(
                "游戏# %d, 总计 %dk 局, " % (n_games, n_games / 1000)
                + "平均奖励 {:.0f}, 平均最大方块 {:.0f}, 2048达成率 {:.0%}, 最大方块 {}".format(
                    mean_gamerewards, mean_maxtile, n2048 / len(gameplays), maxtile
                ),
            )
    except KeyboardInterrupt:
        print("训练被中断")
        print("智能体已玩 {} 局游戏".format(n_games))
        if input("保存智能体? (y/n)") == "y":
            fout = "tmp/{}_{}games.pkl".format(agent.__class__.__name__, n_games)
            pickle.dump((n_games, agent), open(fout, "wb"))
            print("智能体已保存到", fout)
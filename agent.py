import numpy as np
from game import Board, UP, RIGHT, DOWN, LEFT, action_name
from game import IllegalAction, GameOver


class nTupleNewrok:
    def __init__(self, tuples):
        self.TUPLES = tuples
        self.TARGET_PO2 = 15
        self.LUTS = self.initialize_LUTS(self.TUPLES)

    def initialize_LUTS(self, tuples):
        LUTS = []
        for tp in tuples:
            LUTS.append(np.zeros((self.TARGET_PO2 + 1) ** len(tp)))
        return LUTS

    def tuple_id(self, values):
        values = values[::-1]
        k = 1
        n = 0
        for v in values:
            if v >= self.TARGET_PO2:
                raise ValueError(
                    "数字 %d 应该小于基数 %d" % (v, self.TARGET_PO2)
                )
            n += v * k
            k *= self.TARGET_PO2
        return n

    def V(self, board, delta=None, debug=False):
        """返回棋盘的期望总未来奖励。
        如果给定delta值，则更新LUT并返回更新后的值。
        """
        if debug:
            print(f"V({board})")
        vals = []
        for i, (tp, LUT) in enumerate(zip(self.TUPLES, self.LUTS)):
            tiles = [board[i] for i in tp]
            tpid = self.tuple_id(tiles)
            if delta is not None:
                LUT[tpid] += delta
            v = LUT[tpid]
            if debug:
                print(f"LUTS[{i}][{tiles}]={v}")
            vals.append(v)
        return np.mean(vals)

    def evaluate(self, s, a):
        "返回在给定棋盘状态(s)上执行动作(a)的期望总奖励"
        b = Board(s)
        try:
            r = b.act(a)
            s_after = b.copyboard()
        except IllegalAction:
            return 0
        return r + self.V(s_after)

    def best_action(self, s):
        "返回在状态(s)上具有最高期望总奖励的动作"
        a_best = None
        r_best = -1
        for a in [UP, RIGHT, DOWN, LEFT]:
            r = self.evaluate(s, a)
            if r > r_best:
                r_best = r
                a_best = a
        return a_best

    def learn(self, s, a, r, s_after, s_next, alpha=0.01, debug=False):
        """通过更新对后置状态(s_after)的信念来学习转换经验，
        使其趋近于下一转换奖励(r_next)与下一后置状态(s_after_next)信念的总和。

        """
        a_next = self.best_action(s_next)
        b = Board(s_next)
        try:
            r_next = b.act(a_next)
            s_after_next = b.copyboard()
            v_after_next = self.V(s_after_next)
        except IllegalAction:
            r_next = 0
            v_after_next = 0

        delta = r_next + v_after_next - self.V(s_after)

        if debug:
            print("下一状态")
            Board(s_next).display()
            print("下一动作", action_name(a_next), "下一奖励", r_next)
            print("下一后置状态")
            Board(s_after_next).display()
            self.V(s_after_next, debug=True)
            print(
                f"delta ({delta:.2f}) = 下一奖励 ({r_next:.2f}) + 下一后置状态值 ({v_after_next:.2f}) - 后置状态值 ({self.V(s_after):.2f})"
            )
            print(
                f"后置状态值 <- 后置状态值 ({self.V(s_after):.2f}) + 学习率 * delta ({alpha} * {delta:.1f})"
            )
        self.V(s_after, alpha * delta)
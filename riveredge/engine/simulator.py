"""
蒙特卡洛模拟模块

负责随机采样对局，统计胜/平/负次数。
当公共牌足够少时（河牌圈/转牌圈），自动切换为精确枚举。
"""

import random
from itertools import combinations

from treys import Deck

from .evaluator import evaluate


def _remaining_deck(known_cards: list[int]) -> list[int]:
    """返回去除已知牌后的剩余牌堆。"""
    deck = Deck()
    deck.shuffle()
    return [c for c in deck.cards if c not in known_cards]


def _deal_board(remaining: list[int], board: list[int]) -> list[int]:
    """从剩余牌堆补全公共牌至 5 张。"""
    needed = 5 - len(board)
    extra = random.sample(remaining, needed)
    return board + extra


def _compare_hands(
    my_hole: list[int],
    opponents_hole: list[list[int]],
    full_board: list[int],
) -> tuple[int, int, int]:
    """
    评估一局对局结果。

    Returns:
        (win, tie, loss)，三者之一为 1，其余为 0
    """
    my_score = evaluate(my_hole, full_board)
    opp_scores = [evaluate(opp, full_board) for opp in opponents_hole]
    best_opp = min(opp_scores)  # treys 中数值越小越强

    if my_score < best_opp:
        return 1, 0, 0
    elif my_score == best_opp:
        return 0, 1, 0
    else:
        return 0, 0, 1


# ── 精确枚举 ────────────────────────────────────────────────────────────────

def _enumerate_exact(
    my_hole: list[int],
    board: list[int],
    num_opponents: int,
    remaining: list[int],
) -> tuple[float, float, float]:
    """
    精确枚举所有可能结果（适用于转牌圈：剩 1 张公共牌）。

    注意：此处对手手牌仍采用随机采样平均，因枚举对手所有组合
    在多人桌下组合数过大（C(44,2)^n），不适合 Phase 1。
    """
    wins = ties = losses = 0
    needed_board = 5 - len(board)

    for extra_cards in combinations(remaining, needed_board):
        full_board = board + list(extra_cards)
        used = set(my_hole + full_board)
        opp_pool = [c for c in remaining if c not in extra_cards]

        # 对手手牌随机采样 200 次取平均
        samples = 200
        w = t = l = 0
        for _ in range(samples):
            opp_hands = []
            available = opp_pool[:]
            valid = True
            for _ in range(num_opponents):
                if len(available) < 2:
                    valid = False
                    break
                hand = random.sample(available, 2)
                opp_hands.append(hand)
                for c in hand:
                    available.remove(c)
            if not valid:
                continue
            dw, dt, dl = _compare_hands(my_hole, opp_hands, full_board)
            w += dw; t += dt; l += dl

        wins += w / samples
        ties += t / samples
        losses += l / samples

    total = wins + ties + losses
    if total == 0:
        return 0.0, 0.0, 0.0
    return wins / total, ties / total, losses / total


# ── 蒙特卡洛 ────────────────────────────────────────────────────────────────

def _monte_carlo(
    my_hole: list[int],
    board: list[int],
    num_opponents: int,
    remaining: list[int],
    simulations: int,
) -> tuple[float, float, float]:
    """蒙特卡洛随机采样估算胜率。"""
    wins = ties = losses = 0

    for _ in range(simulations):
        sample_pool = remaining[:]
        random.shuffle(sample_pool)

        # 补全公共牌
        needed_board = 5 - len(board)
        full_board = board + sample_pool[:needed_board]
        sample_pool = sample_pool[needed_board:]

        # 分配对手手牌
        opp_hands = []
        valid = True
        for _ in range(num_opponents):
            if len(sample_pool) < 2:
                valid = False
                break
            opp_hands.append(sample_pool[:2])
            sample_pool = sample_pool[2:]
        if not valid:
            continue

        w, t, l = _compare_hands(my_hole, opp_hands, full_board)
        wins += w; ties += t; losses += l

    total = wins + ties + losses
    if total == 0:
        return 0.0, 0.0, 0.0
    return wins / total, ties / total, losses / total


# ── 公共接口 ────────────────────────────────────────────────────────────────

def simulate(
    my_hole: list[int],
    board: list[int],
    num_opponents: int,
    simulations: int = 10_000,
) -> tuple[float, float, float]:
    """
    计算手牌胜率。

    自动选择算法：
    - 河牌圈（5 张公共牌）：直接精确评估
    - 转牌圈（4 张公共牌）：精确枚举（45 种公共牌组合）
    - 其他：蒙特卡洛

    Args:
        my_hole:       我的 2 张手牌
        board:         已知公共牌（0-5 张）
        num_opponents: 对手人数
        simulations:   蒙特卡洛采样次数（精确枚举时忽略）

    Returns:
        (win_rate, tie_rate, loss_rate)，三者之和 ≈ 1.0
    """
    known = my_hole + board
    remaining = _remaining_deck(known)
    cards_to_come = 5 - len(board)

    if cards_to_come == 0:
        # 河牌圈：直接评估（无对手手牌时胜率无意义，至少需要 1 名对手）
        # 简化处理：蒙特卡洛 1 次采样对手手牌
        return _monte_carlo(my_hole, board, num_opponents, remaining, simulations=5_000)

    if cards_to_come == 1:
        return _enumerate_exact(my_hole, board, num_opponents, remaining)

    return _monte_carlo(my_hole, board, num_opponents, remaining, simulations)

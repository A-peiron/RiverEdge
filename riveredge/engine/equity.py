"""
胜率计算对外接口

统一暴露 calculate_equity()，调用方无需关心内部算法选择。
"""

from .evaluator import cards_from_str
from .simulator import simulate


def calculate_equity(
    hole: list[str],
    board: list[str],
    num_opponents: int,
    simulations: int = 10_000,
) -> dict:
    """
    计算手牌胜率。

    Args:
        hole:          手牌字符串列表，如 ["Ah", "Kd"]
        board:         公共牌字符串列表，如 ["7s", "8c", "9d"]，可为空
        num_opponents: 对手人数（1-8）
        simulations:   蒙特卡洛采样次数

    Returns:
        {
            "win":  0.543,   # 胜率
            "tie":  0.012,   # 平局率
            "loss": 0.445,   # 负率
        }
    """
    hole_cards = cards_from_str(hole)
    board_cards = cards_from_str(board) if board else []

    win, tie, loss = simulate(hole_cards, board_cards, num_opponents, simulations)

    return {
        "win":  round(win, 4),
        "tie":  round(tie, 4),
        "loss": round(loss, 4),
    }

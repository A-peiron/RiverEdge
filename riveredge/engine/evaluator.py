"""
手牌评估模块

封装 treys 库，提供：
- 字符串到 treys Card 的转换（如 "Ah" -> Card）
- 多张牌的手牌强度评估

牌面表示规范（与 treys 一致）：
  点数：2 3 4 5 6 7 8 9 T J Q K A
  花色：s(黑桃) h(红心) d(方块) c(梅花)
  示例："Ah"（红心A）、"Td"（方块10）、"2s"（黑桃2）
"""

from treys import Card, Evaluator

_evaluator = Evaluator()


def card_from_str(s: str) -> int:
    """将字符串转换为 treys 整数牌面表示。"""
    return Card.new(s)


def cards_from_str(cards_str: list[str]) -> list[int]:
    """批量转换牌面字符串列表。"""
    return [card_from_str(c) for c in cards_str]


def evaluate(hole_cards: list[int], board: list[int]) -> int:
    """
    评估手牌强度。

    Args:
        hole_cards: 2 张手牌（treys int 格式）
        board:      3-5 张公共牌（treys int 格式）

    Returns:
        手牌强度整数，范围 1-7462，越小越强（1 = 皇家同花顺）
    """
    return _evaluator.evaluate(board, hole_cards)


def hand_rank_class(score: int) -> str:
    """将强度整数转换为可读牌型名称（如 "Flush"、"Two Pair"）。"""
    rank_class = _evaluator.get_rank_class(score)
    return _evaluator.class_to_string(rank_class)

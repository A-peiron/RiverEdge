"""
RiverEdge CLI 入口

用法示例：
  python -m riveredge --hole Ah Kd --players 2
  python -m riveredge --hole Ah Kd --board 7s 8c 9d --players 3
  python -m riveredge --hole Ah Kd --board 7s 8c 9d --players 3 --sims 20000
"""

import argparse
import sys

from .engine.equity import calculate_equity
from .engine.evaluator import cards_from_str, hand_rank_class, card_from_str


SUIT_SYMBOLS = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
RANK_MAP = {"T": "10", "J": "J", "Q": "Q", "K": "K", "A": "A"}


def pretty_card(c: str) -> str:
    """将 'Ah' 转换为 'A♥'。"""
    rank = c[0] if c[0] not in RANK_MAP else RANK_MAP.get(c[0], c[0])
    suit = SUIT_SYMBOLS.get(c[1], c[1])
    return f"{rank}{suit}"


def pretty_cards(cards: list[str]) -> str:
    return "  ".join(pretty_card(c) for c in cards)


def print_result(
    hole: list[str],
    board: list[str],
    num_opponents: int,
    result: dict,
    simulations: int,
) -> None:
    win  = result["win"]
    tie  = result["tie"]
    loss = result["loss"]

    # 当前手牌类型（仅在公共牌 >= 3 时有意义）
    hand_class = ""
    if len(board) >= 3:
        hole_int  = cards_from_str(hole)
        board_int = cards_from_str(board)
        from .engine.evaluator import evaluate
        score = evaluate(hole_int, board_int)
        hand_class = f"  当前牌型：{hand_rank_class(score)}"

    bar_len = 30
    win_bar  = int(win  * bar_len)
    tie_bar  = int(tie  * bar_len)
    loss_bar = bar_len - win_bar - tie_bar

    bar = "█" * win_bar + "░" * tie_bar + "▒" * loss_bar

    print()
    print("═" * 46)
    print("  RiverEdge · 胜率分析")
    print("═" * 46)
    print(f"  手  牌：{pretty_cards(hole)}")
    if board:
        print(f"  公共牌：{pretty_cards(board)}")
    else:
        print(f"  公共牌：（翻牌前）")
    print(f"  对  手：{num_opponents} 人")
    if hand_class:
        print(hand_class)
    print("─" * 46)
    print(f"  胜率   {win*100:5.1f}%  |  平局 {tie*100:4.1f}%  |  负率 {loss*100:5.1f}%")
    print(f"  [{bar}]")
    print(f"  （{'精确枚举' if len(board) >= 4 else f'蒙特卡洛 {simulations:,} 次'}）")
    print("═" * 46)
    print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m riveredge",
        description="德州扑克手牌胜率计算器",
    )
    parser.add_argument(
        "--hole", "-H",
        nargs=2,
        metavar=("CARD1", "CARD2"),
        required=True,
        help="手牌，如 Ah Kd",
    )
    parser.add_argument(
        "--board", "-b",
        nargs="*",
        default=[],
        metavar="CARD",
        help="公共牌（0-5 张），如 7s 8c 9d",
    )
    parser.add_argument(
        "--players", "-p",
        type=int,
        default=2,
        metavar="N",
        help="总玩家人数（含自己），默认 2",
    )
    parser.add_argument(
        "--sims", "-s",
        type=int,
        default=10_000,
        metavar="N",
        help="蒙特卡洛采样次数，默认 10000",
    )
    return parser.parse_args()


def validate(args: argparse.Namespace) -> None:
    if args.players < 2 or args.players > 9:
        sys.exit("错误：玩家人数需在 2-9 之间")
    if len(args.board) > 5:
        sys.exit("错误：公共牌最多 5 张")
    all_cards = args.hole + args.board
    if len(all_cards) != len(set(all_cards)):
        sys.exit("错误：牌面中有重复")
    # 基本格式校验
    valid_ranks = set("23456789TJQKA")
    valid_suits = set("shdc")
    for c in all_cards:
        if len(c) != 2 or c[0].upper() not in valid_ranks or c[1].lower() not in valid_suits:
            sys.exit(f"错误：无效牌面 '{c}'，格式应为 <点数><花色>，如 Ah、Td、2s")


def main() -> None:
    args = parse_args()
    validate(args)

    hole  = [c[0].upper() + c[1].lower() for c in args.hole]
    board = [c[0].upper() + c[1].lower() for c in args.board]
    num_opponents = args.players - 1

    result = calculate_equity(hole, board, num_opponents, args.sims)
    print_result(hole, board, num_opponents, result, args.sims)


if __name__ == "__main__":
    main()

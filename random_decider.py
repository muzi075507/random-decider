"""Random decider: when you cannot decide, let it pick for you.

Usage:
    python random_decider.py pick [list] [--data FILE]
    python random_decider.py add <list> <option> [--weight N] [--data FILE]
    python random_decider.py remove <list> <option> [--data FILE]
    python random_decider.py lists [--data FILE]
    python random_decider.py show <list> [--data FILE]

Options are stored in a JSON file (default decider.json in the current
directory). A built-in "吃什么" list is included so it works out of the
box; add your own lists and options with `add`.
"""

import argparse
import json
import os
import random
import sys

DEFAULT_DATA = "decider.json"

BUILTIN_LISTS = {
    "吃什么": ["米饭套餐", "面条", "饺子", "炒菜", "火锅", "麻辣烫",
            "黄焖鸡", "汉堡", "粥", "沙县小吃"],
}


def load(data_path):
    """Load lists from the JSON file, falling back to the built-ins."""
    if os.path.exists(data_path):
        with open(data_path, encoding="utf-8") as f:
            data = json.load(f)
        lists = {name: [_norm(o) for o in opts]
                 for name, opts in data.get("lists", {}).items()}
        return lists
    return {name: [{"name": o, "weight": 1} for o in opts]
            for name, opts in BUILTIN_LISTS.items()}


def _norm(option):
    if isinstance(option, str):
        return {"name": option, "weight": 1}
    return {"name": option["name"], "weight": int(option.get("weight", 1))}


def save(lists, data_path):
    with open(data_path, "w", encoding="utf-8") as f:
        json.dump({"lists": lists}, f, ensure_ascii=False, indent=2)


def pick(lists, name, rng=None):
    """Pick one option from a list, honouring weights. Returns the name."""
    if name not in lists:
        raise ValueError(f"没有这个清单：{name}")
    options = lists[name]
    if not options:
        raise ValueError(f"清单“{name}”是空的，先加几个选项")
    rng = rng or random
    names = [o["name"] for o in options]
    weights = [max(o["weight"], 0) for o in options]
    if sum(weights) <= 0:
        weights = None
    return rng.choices(names, weights=weights, k=1)[0]


def add_option(lists, name, option, weight=1):
    if weight < 1:
        raise ValueError("权重至少是 1")
    entry = {"name": option, "weight": weight}
    if name in lists:
        if any(o["name"] == option for o in lists[name]):
            raise ValueError(f"“{option}”已经在清单“{name}”里了")
        lists[name].append(entry)
    else:
        lists[name] = [entry]


def remove_option(lists, name, option):
    if name not in lists:
        raise ValueError(f"没有这个清单：{name}")
    before = len(lists[name])
    lists[name] = [o for o in lists[name] if o["name"] != option]
    if len(lists[name]) == before:
        raise ValueError(f"清单“{name}”里没有“{option}”")


def main(argv=None):
    parser = argparse.ArgumentParser(description="纠结的时候，帮你随机选一个")
    parser.add_argument("--data", default=DEFAULT_DATA,
                        help="数据文件（默认 decider.json）")
    # --data 也能在子命令后面写；写在子命令后时以它为准
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--data", default=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest="command", required=True)

    p_pick = sub.add_parser("pick", parents=[common], help="随机选一个")
    p_pick.add_argument("list", nargs="?", default="吃什么")

    p_add = sub.add_parser("add", parents=[common], help="往清单里加一个选项")
    p_add.add_argument("list")
    p_add.add_argument("option")
    p_add.add_argument("--weight", type=int, default=1,
                       help="权重，数字越大越容易被选中（默认 1）")

    p_remove = sub.add_parser("remove", parents=[common], help="从清单里删一个选项")
    p_remove.add_argument("list")
    p_remove.add_argument("option")

    sub.add_parser("lists", parents=[common], help="列出所有清单")
    p_show = sub.add_parser("show", parents=[common], help="看一个清单里的选项")
    p_show.add_argument("list")

    args = parser.parse_args(argv)
    lists = load(args.data)
    try:
        if args.command == "pick":
            print(pick(lists, args.list))
        elif args.command == "add":
            add_option(lists, args.list, args.option, args.weight)
            save(lists, args.data)
            print(f"已加到“{args.list}”：{args.option}")
        elif args.command == "remove":
            remove_option(lists, args.list, args.option)
            save(lists, args.data)
            print(f"已从“{args.list}”删除：{args.option}")
        elif args.command == "lists":
            for name in sorted(lists):
                print(f"{name}（{len(lists[name])} 个选项）")
        elif args.command == "show":
            if args.list not in lists:
                raise ValueError(f"没有这个清单：{args.list}")
            for o in lists[args.list]:
                print(f"{o['name']}（权重 {o['weight']}）")
    except ValueError as e:
        print(f"出错：{e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

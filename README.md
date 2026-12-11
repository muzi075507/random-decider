# 随机决定器

纠结吃什么、去哪玩的时候，帮你随机选一个。

## 用法

```bash
# 随机选一个吃什么（内置清单，开箱即用）
python random_decider.py pick

# 从自己的清单里选
python random_decider.py pick 去哪玩

# 加选项（权重越大越容易被选中）
python random_decider.py add 去哪玩 公园
python random_decider.py add 去哪玩 电影院 --weight 3

# 删选项、看清单
python random_decider.py remove 去哪玩 公园
python random_decider.py lists
python random_decider.py show 吃什么
```

选项存在 `decider.json` 里（第一次用时自动用内置的“吃什么”清单）。
想用别的数据文件，加 `--data 文件名`。

## 示例数据

`decider.example.json` 是一份示例数据文件。

## 测试

```bash
python -m unittest test_random_decider.py -v
```

## License

MIT

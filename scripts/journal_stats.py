#!/usr/bin/env python3
"""交易日志统计：胜率、期望R、盈亏比、按形态分组、最大连亏。

用法：
  python journal_stats.py trades.csv                 # 只统计 plan_followed=Y
  python journal_stats.py trades.csv --all           # 包含违规样本
CSV 必需列：setup,result_r,plan_followed
可选列：symbol,score
"""
import argparse
import csv
import sys
from collections import defaultdict


def load(path, include_violations):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if not r.get("result_r"):
                continue
            followed = (r.get("plan_followed") or "Y").strip().upper().startswith("Y")
            if not followed and not include_violations:
                continue
            try:
                rr = float(r["result_r"])
            except ValueError:
                continue
            rows.append({
                "setup": (r.get("setup") or "unknown").strip() or "unknown",
                "symbol": (r.get("symbol") or "").strip(),
                "r": rr,
                "followed": followed,
            })
    return rows


def stats(rows):
    n = len(rows)
    if n == 0:
        return None
    rs = [x["r"] for x in rows]
    wins = [x for x in rs if x > 0]
    losses = [x for x in rs if x <= 0]
    avg_w = sum(wins) / len(wins) if wins else 0.0
    avg_l = abs(sum(losses) / len(losses)) if losses else 0.0
    gp = sum(wins)
    gl = abs(sum(losses))
    streak = worst = 0
    for x in rs:
        streak = streak + 1 if x <= 0 else 0
        worst = max(worst, streak)
    return {
        "n": n,
        "win_rate": len(wins) / n * 100,
        "avg_win": avg_w,
        "avg_loss": avg_l,
        "expectancy": sum(rs) / n,
        "total_r": sum(rs),
        "pf": (gp / gl) if gl else float("inf"),
        "max_loss_streak": worst,
    }


def line(name, s):
    if not s:
        return f"{name:<24} 无样本"
    return (f"{name:<24} n={s['n']:<4} 胜率{s['win_rate']:5.1f}%  "
            f"均盈{s['avg_win']:5.2f}R 均亏{s['avg_loss']:5.2f}R  "
            f"期望{s['expectancy']:+.2f}R  总{s['total_r']:+7.2f}R  "
            f"PF{s['pf']:5.2f}  连亏{s['max_loss_streak']}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--all", action="store_true", help="包含 plan_followed=N 的违规样本")
    a = p.parse_args()

    rows = load(a.csv, a.all)
    if not rows:
        sys.exit("没有可用样本（检查 result_r 与 plan_followed 列）")

    print("=" * 100)
    print(line("全部", stats(rows)))
    print("-" * 100)
    by_setup = defaultdict(list)
    for r in rows:
        by_setup[r["setup"]].append(r)
    for k in sorted(by_setup, key=lambda k: -len(by_setup[k])):
        print(line(k, stats(by_setup[k])))
    if any(r["symbol"] for r in rows):
        print("-" * 100)
        by_sym = defaultdict(list)
        for r in rows:
            if r["symbol"]:
                by_sym[r["symbol"]].append(r)
        for k in sorted(by_sym, key=lambda k: -len(by_sym[k]))[:12]:
            print(line(k, stats(by_sym[k])))
    print("=" * 100)
    viol = [r for r in rows if not r["followed"]]
    if viol:
        print(f"违规样本 {len(viol)} 笔，合计 {sum(x['r'] for x in viol):+.2f}R —— 不计入系统期望")
    e = stats(rows)["expectancy"]
    print("结论            " + ("正期望，保持样本继续跑" if e > 0 else "负期望，先改流程再加仓"))


if __name__ == "__main__":
    main()

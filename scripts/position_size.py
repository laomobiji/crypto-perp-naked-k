#!/usr/bin/env python3
"""永续合约仓位 / 杠杆 / 强平缓冲 / 资金费成本计算器。

示例：
  python position_size.py --equity 10000 --risk 1 --entry 63180 --stop 62540 \
      --leverage 5 --mmr 0.005 --funding 0.012 --hours 24 --fee 0.0005 \
      --targets 64400,65600 --side long
"""
import argparse
import sys


def fmt(x, nd=2):
    return f"{x:,.{nd}f}"


def main():
    p = argparse.ArgumentParser(description="永续合约仓位与风险计算")
    p.add_argument("--equity", type=float, required=True, help="账户权益（USDT）")
    p.add_argument("--risk", type=float, default=1.0, help="单笔风险百分比，默认 1")
    p.add_argument("--entry", type=float, required=True)
    p.add_argument("--stop", type=float, required=True)
    p.add_argument("--leverage", type=float, default=None, help="计划杠杆；不填则给出建议上限")
    p.add_argument("--mmr", type=float, default=0.005, help="维持保证金率，默认 0.005（0.5%%）")
    p.add_argument("--funding", type=float, default=0.0, help="单次资金费率%%，默认 0（如 0.012）")
    p.add_argument("--hours", type=float, default=8.0, help="预计持仓小时数，默认 8")
    p.add_argument("--fee", type=float, default=0.0005, help="单边 taker 费率，默认 0.0005（0.05%%）")
    p.add_argument("--targets", type=str, default="", help="目标价，逗号分隔")
    p.add_argument("--side", choices=["long", "short"], default=None, help="方向，不填按价位推断")
    a = p.parse_args()

    if a.entry <= 0 or a.stop <= 0:
        sys.exit("价格必须为正数")
    if abs(a.entry - a.stop) < 1e-12:
        sys.exit("入场价与止损价不能相同")

    side = a.side or ("long" if a.stop < a.entry else "short")
    if (side == "long") != (a.stop < a.entry):
        sys.exit(f"方向 {side} 与止损位置矛盾：long 要求 stop < entry，short 要求 stop > entry")

    stop_frac = abs(a.entry - a.stop) / a.entry
    risk_amt = a.equity * a.risk / 100.0
    qty = risk_amt / abs(a.entry - a.stop)
    notional = qty * a.entry

    max_lev = 1.0 / (a.mmr + 3.0 * stop_frac)
    lev = a.leverage if a.leverage else max_lev
    margin = notional / lev
    liq_frac = max(1.0 / lev - a.mmr, 0.0)
    buffer_x = liq_frac / stop_frac if stop_frac else float("inf")
    liq_price = a.entry * (1 - liq_frac) if side == "long" else a.entry * (1 + liq_frac)

    intervals = a.hours / 8.0
    fund_cost_pct = a.funding / 100.0 * intervals
    fund_cost_usd = notional * fund_cost_pct
    fund_cost_r = fund_cost_usd / risk_amt
    fee_r = 2 * a.fee * notional / risk_amt

    print("=" * 54)
    print(f"方向            {side.upper()}   入场 {fmt(a.entry)}   止损 {fmt(a.stop)}")
    print(f"止损距离        {fmt(abs(a.entry - a.stop))}  ({stop_frac * 100:.2f}%)")
    print(f"单笔风险        {fmt(risk_amt)} USDT  (权益的 {a.risk:.2f}%)")
    print("-" * 54)
    print(f"数量            {qty:,.6f}")
    print(f"名义价值        {fmt(notional)} USDT")
    print(f"使用杠杆        {lev:.2f}x   占用保证金 {fmt(margin)} USDT")
    print(f"缓冲达标杠杆上限 {max_lev:.2f}x  （要求清算距离 >= 3 倍止损距离）")
    print("-" * 54)
    print(f"清算距离        {liq_frac * 100:.2f}%   估算强平价 {fmt(liq_price)}")
    print(f"缓冲倍数        {buffer_x:.2f}x  " + ("OK" if buffer_x >= 3 else "不足 → 降杠杆或减仓位"))
    print("-" * 54)
    print(f"资金费成本      {fund_cost_pct * 100:.4f}% 名义 = {fmt(fund_cost_usd)} USDT "
          f"= {fund_cost_r:.3f}R  （{intervals:.2f} 个结算周期）")
    print(f"开平手续费      {fee_r:.3f}R")

    if a.targets:
        print("-" * 54)
        for t in [x for x in a.targets.split(",") if x.strip()]:
            tp = float(t)
            r = abs(tp - a.entry) / abs(a.entry - a.stop)
            wr = 1.0 / (1.0 + r) if r > 0 else float("nan")
            ok = (tp > a.entry) if side == "long" else (tp < a.entry)
            print(f"目标 {fmt(tp):>12}  R = {r:5.2f}  需胜率 {wr * 100:5.1f}%"
                  + ("" if ok else "  [方向错误]"))

    gate = []
    if buffer_x < 3:
        gate.append("清算缓冲不足")
    if a.risk > 1.0:
        gate.append("单笔风险超过 1%")
    if fund_cost_r + fee_r > 0.25:
        gate.append("持仓成本超过 0.25R")
    print("=" * 54)
    print("结论            " + ("通过" if not gate else "不通过：" + "、".join(gate)))
    if buffer_x >= 3 and a.risk <= 1.0:
        print(f"建议            {'可直接用' if buffer_x >= 4 else '可做但仓位减半'}")


if __name__ == "__main__":
    main()

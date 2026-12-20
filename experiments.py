"""Hedge-band and informed-flow sweeps over many sessions.

Run: python experiments.py      (about a minute)
Every cell uses the same 300 seeds, so differences between rows are paired.
"""
from math import inf, sqrt
from statistics import mean, stdev

from options_market_maker import COMPONENTS, simulate

SEEDS = range(300)


def cell(band, informed=0.20):
    return [simulate(seed, band, verbose=False, informed_share=informed) for seed in SEEDS]


def main():
    print(f"{len(SEEDS)} five-day sessions per row, dollars\n")
    print(f"{'Hedge band':>10} {'Mean P&L':>9} {'SE':>5} {'Std dev':>8} {'Worst':>8} "
          f"{'Drawdown':>9} {'Hedges':>7} {'Costs':>8}")
    for band in (0, 5, 15, 50, 150, inf):
        runs = cell(band)
        pnl = [r['equity'] for r in runs]
        label = 'never' if band == inf else f'{band:g}'
        print(f"{label:>10} {mean(pnl):9.1f} {stdev(pnl) / sqrt(len(pnl)):5.1f} {stdev(pnl):8.1f} "
              f"{min(pnl):8.1f} {mean(r['drawdown'] for r in runs):9.1f} "
              f"{mean(r['hedges'] for r in runs):7.0f} {mean(r['Trading costs'] for r in runs):8.1f}")

    print(f"\nAverage P&L attribution, hedge band 15, by share of informed customers")
    print(f"{'Component':20}" + "".join(f"{x:>9.0%}" for x in (0.0, 0.2, 0.5)))
    tables = {x: cell(15, x) for x in (0.0, 0.2, 0.5)}
    for label in COMPONENTS + ('equity',):
        name = 'Ending P&L' if label == 'equity' else label
        print(f"{name:20}" + "".join(f"{mean(r[label] for r in tables[x]):9.1f}" for x in tables))


if __name__ == "__main__":
    main()

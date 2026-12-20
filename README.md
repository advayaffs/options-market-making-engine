# Options market making: where does the P&L come from?

**Question.** A desk quotes 12 options on one stock and hedges its delta with shares. Which part of its profit comes from the spread, and which from moves in price and volatility? How tightly should it hedge?

**Answer.** In this model the spread earns everything. Over 300 five-day sessions, quote edge averaged +$1,331 and the moves in price, curvature, volatility and time netted to about zero. Hedging whenever net delta passed 15 shares cut the spread of outcomes by 77% compared with not hedging, and lost nothing on average. Hedging less often saved costs but added risk.

## The setup

- **Contracts:** calls and puts at strikes 95, 100 and 105, expiring in 10 or 30 trading days, each on 100 shares.
- **Pricing:** Black–Scholes with zero rates. Volatility depends on strike and time to expiry, and the at-the-money level wanders and falls when the stock rises.
- **Quotes:** a spread of 2.5 cents plus 1.2% of the price, shifted against existing inventory, with a limit of 8 contracts per option.
- **Customers:** one order every five minutes. 20% of them know the direction of the next stock move.
- **Hedging:** when net delta passes the band, buy or sell shares to bring it back to zero. Each option trade costs $0.65 and each share 1 cent.

## Results

**Hedge band, 300 paired sessions**

| Hedge when net delta passes | Mean P&L | Spread of outcomes (std dev) | Worst session | Hedges per session |
|---:|---:|---:|---:|---:|
| 0 shares | $1,086 | $266 | -$264 | 363 |
| 15 shares | $1,089 | $266 | -$293 | 196 |
| 50 shares | $1,057 | $272 | -$271 | 107 |
| 150 shares | $995 | $329 | -$172 | 21 |
| Never | $988 | $1,147 | -$2,796 | 0 |

Standard errors on the mean are about $15 with hedging and $66 without. Hedging inside 15 shares adds trades but no protection. The remaining $266 of spread comes mostly from volatility moves, which share hedges cannot remove.

**Attribution: one session (seed 7)**

| Component | USD |
|---|---:|
| Quote edge | +1,303.48 |
| Delta | -5.43 |
| Gamma | -45.38 |
| Vega | -187.51 |
| Theta | +44.34 |
| Repricing residual | +4.04 |
| Trading costs | -231.76 |
| **Ending P&L** | **+881.79** |

The components add up exactly to cash plus marked positions at every step, and the program stops if they don't. Vega cost $188 in this session, which is the risk that delta hedging leaves behind.

**Informed customers barely hurt here.** Moving from 0% to 50% informed customers cut average P&L by only $30. They know the next stock move, but the desk hedges its delta before that move happens. A real desk hedges with a delay, and its informed customers know more than direction, so this result flatters the desk. Full output is in `results_experiments.txt`.

## Method

- **Attribution:** over each five-minute step, the change in an option's value is split into delta x price move, half gamma x price move squared, vega x volatility change, and theta x time. Whatever full repricing adds beyond these is the residual.
- **Paired sessions:** every hedge band sees the same customers and price paths, so the differences between rows come from the hedging rule alone.

## Run

```bash
python options_market_maker.py --seed 7 --csv session.csv   # one session
python experiments.py                                       # both sweeps, about 30 seconds
pip install pytest && pytest -q
```

The tests check put–call parity, compare every Greek with a finite-difference estimate, check prices at expiry, check the quoting limits, confirm that attribution reconciles with cash, and confirm that hedging reduces risk.

## Limitations

- The volatility surface and customers are synthetic, and the generous spread drives most of the profit. The dollar figures describe this model only.
- Volatility risk is not hedged. Adding a second option as a vega hedge is the natural next step.
- Open positions are marked at model value. The cost of closing them is left out.

# portfolio-stress-lab

An open-source tool for building a portfolio and testing how it holds up in a crisis. Work in progress: the data layer is being built now, and the optimizer, simulation and stress tests come next.

For research and education only. This is not investment advice.

## Where things are

### Code (`src/`)

| File | What it does | Functions |
|---|---|---|
| `universe.py` | Lists the 22 ETFs and what each one represents | `UNIVERSE`: dictionary of tickers and descriptions |
| `data_loader.py` | Downloads ETF prices, turns them into monthly returns and checks them | `load_monthly_returns`: prices to monthly returns<br>`first_valid_dates`: when each asset's history starts<br>`drop_partial_month`: removes an unfinished month<br>`find_internal_gaps`: finds missing months |
| `bonds.py` | Builds long-history bond returns from Treasury yields | `bond_price`: price of a bond from its yield<br>`yield_from_curve`: estimates a yield the Fed does not publish<br>`bond_returns_from_yields`: monthly returns, with roll-down<br>`bond_returns_duration_approx`: duration shortcut, for comparison |
| `cash.py` | Builds the monthly risk-free rate from T-bill yields | `tbill_returns_from_yields`: annual yields to monthly returns |

### Notebooks

| File | What it does |
|---|---|
| `01_data_check.ipynb` | Checks that the ETF, bond and T-bill returns can be trusted |

### Tests (`tests/`)

| File | What it checks |
|---|---|
| `test_bonds.py` | Pricing, monthly returns against published data, roll-down, duration |
| `test_cash.py` | The risk-free rate uses last month's yield |
| `test_data_loader.py` | Month-end returns, unfinished months, missing prices |

Run them with `python -m pytest`.

### Docs

| File | Question it answers |
|---|---|
| `methodology.md` | How is it calculated? |
| `decisions.md` | Why was it done this way? |
| `results.md` | What did we find? |
| `literature.md` | Which papers is it based on? |

## Setup

1. Install the packages: `pip install -r requirements.txt`
2. Download the Federal Reserve's H.15 Treasury constant maturities CSV and save it as `data/H15_TCM.csv`.
3. Open `notebooks/01_data_check.ipynb` and run all cells.

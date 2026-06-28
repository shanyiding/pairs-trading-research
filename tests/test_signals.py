import pandas as pd
from pairs_trading.signals import generate_signals


def test_generate_signals_enters_and_exits():
    z = pd.Series([0, 2.5, 1.0, 0.2, 0])
    sig = generate_signals(z, entry_z=2, exit_z=0.5)
    assert sig.iloc[1] == -1
    assert sig.iloc[3] == 0

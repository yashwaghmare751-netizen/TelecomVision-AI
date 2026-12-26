import pandas as pd
import pytest
from src.data.validator import load_and_validate

def test_validator_rejects_missing_columns(tmp_path):
    file = tmp_path / "bad.csv"
    pd.DataFrame({"hello": [1]}).to_csv(file, index=False)
    with pytest.raises(ValueError):
        load_and_validate(file)

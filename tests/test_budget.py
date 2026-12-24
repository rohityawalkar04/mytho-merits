import pytest
from src.budget import Budget

def test_budget_allows_within_cap():
    b=Budget(20)
    b.reserve(18,"test")
    assert b.spent_estimate==18

def test_budget_blocks_over_cap():
    b=Budget(20)
    b.reserve(18,"first")
    with pytest.raises(RuntimeError):
        b.reserve(2.01,"second")

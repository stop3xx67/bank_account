from models import BankAccount
from exceptions import (
    AccountFrozenError,
    AccountClosedError,
    InvalidOperationError,
    InsufficientFundsError
)
import pytest

@pytest.fixture
def active_account():
    return BankAccount(name='test_user', age=25, balance=1000, currency='USD', account_id='1234567890', status='active')

@pytest.fixture
def closed_account():
    return BankAccount(name='test_user', age=25, balance=1000, currency='USD', account_id='1234567890', status='closed')

@pytest.fixture
def frozen_account():
    return BankAccount(name='test_user', age=25, balance=1000, currency='USD', account_id='1234567890', status='frozen')

def test_deposit_active_account(active_account):
    active_account.deposit(500)
    assert active_account._balance == 1500

def test_withdraw_active_account(active_account):
    active_account.withdraw(300)
    assert active_account._balance == 700

def test_deposit_frozen_account(frozen_account):
    with pytest.raises(AccountFrozenError) as e:
        frozen_account.deposit(200)
    assert frozen_account._balance == 1000

def test_withdraw_frozen_account(frozen_account):
    with pytest.raises(AccountFrozenError) as e:
        frozen_account.withdraw(300)
    assert frozen_account._balance == 1000

def test_deposit_closed_account(closed_account):
    with pytest.raises(AccountClosedError) as e:
        closed_account.deposit(200)
    assert closed_account._balance == 1000

def test_withdraw_closed_account(closed_account):
    with pytest.raises(AccountClosedError) as e:
        closed_account.withdraw(300)
    assert closed_account._balance == 1000

def test_withdraw_insufficient_funds(active_account):
    with pytest.raises(InsufficientFundsError) as e:
        active_account.withdraw(2000)
    assert active_account._balance == 1000

def test_deposit_invalid_amount(active_account):
    with pytest.raises(InvalidOperationError) as e:
        active_account.deposit(-100)
    assert active_account._balance == 1000

def test_withdraw_invalid_amount(active_account):
    with pytest.raises(InvalidOperationError) as e:
        active_account.withdraw(-200)
    assert active_account._balance == 1000

def test_deposit_zero_amount(active_account):
    with pytest.raises(InvalidOperationError) as e:
        active_account.deposit(0)
    assert active_account._balance == 1000

def test_withdraw_zero_amount(active_account):
    with pytest.raises(InvalidOperationError) as e:
        active_account.withdraw(0)
    assert active_account._balance == 1000

def test_account_info(active_account):
    info = active_account.get_account_info()
    assert info['owner_data']['name'] == 'test_user'
    assert info['owner_data']['age'] == 25
    assert info['currency'] == 'USD'
    assert info['balance'] == 1000
    assert info['status'] == 'active'


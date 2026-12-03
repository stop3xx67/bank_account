from models import BankAccount, SavingsAccount, PremiumAccount, InvestmentAccount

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

@pytest.fixture
def savings_account():
    return SavingsAccount(name='test_user', age=25, balance=10000, currency='USD', account_id='1234567890', status='active')

@pytest.fixture
def premium_account():
    return PremiumAccount(name='test_user', age=25, balance=1000, currency='USD', account_id='1234567890', status='active')

@pytest.fixture
def investment_account():
    return InvestmentAccount(name='test_user', age=25, balance=1000, currency='USD', account_id='1234567890', status='active')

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

def test_savings_account_withdraw(savings_account):
    with pytest.raises(InsufficientFundsError) as e:
        savings_account.withdraw(9500)
    assert savings_account._balance == 10000

def test_savings_account_withdraw2(savings_account):
    savings_account.withdraw(5000)
    assert savings_account._balance == 5000

def test_savings_account_info(savings_account):
    info = savings_account.get_account_info()
    assert info['owner_data']['name'] == 'test_user'
    assert info['owner_data']['age'] == 25
    assert info['currency'] == 'USD'
    assert info['balance'] == 10000
    assert info['status'] == 'active'
    assert info['interest_rate'] == 5

def test_premium_account_withdraw(premium_account):
    with pytest.raises(InsufficientFundsError) as e:
        premium_account.withdraw(100000)
    assert premium_account._balance == 1000

def test_premium_account_withdraw2(premium_account):
    premium_account.withdraw(500)
    assert premium_account._balance == 475
    premium_account.withdraw(5000)
    assert premium_account._balance == -4775

def test_premium_account_info(premium_account):
    info = premium_account.get_account_info()
    assert info['owner_data']['name'] == 'test_user'
    assert info['owner_data']['age'] == 25
    assert info['account_id'] == '1234567890'
    assert info['currency'] == 'USD'
    assert info['balance'] == 1000
    assert info['status'] == 'active'
    assert info['commision_rate'] == 0.05
    assert info['min_balance'] == -10000

def test_add_investment(investment_account):
    investment_account.add_investment('stocks', 500)
    assert investment_account._balance == 500
    assert investment_account.investment_portfolio['stocks'] == 500


def test_add_investment_invalid_type(investment_account):
    with pytest.raises(ValueError) as e:
        investment_account.add_investment('crypto', 500)
    assert investment_account._balance == 1000


def test_add_investment_negative_amount(investment_account):
    with pytest.raises(InvalidOperationError) as e:
        investment_account.add_investment('stocks', -500)
    assert investment_account._balance == 1000
    assert investment_account.investment_portfolio['stocks'] == 0


def test_add_investment_zero_amount(investment_account):
    with pytest.raises(InvalidOperationError) as e:
        investment_account.add_investment('stocks', 0)
    assert investment_account._balance == 1000
    assert investment_account.investment_portfolio['stocks'] == 0


def test_add_investment_insufficient_funds(investment_account):
    with pytest.raises(InsufficientFundsError) as e:
        investment_account.add_investment('stocks', 1500)
    assert investment_account._balance == 1000
    assert investment_account.investment_portfolio['stocks'] == 0


def test_add_multiple_investments(investment_account):
    investment_account.add_investment('stocks', 500)
    investment_account.add_investment('bonds', 300)
    investment_account.add_investment('etf', 200)

    assert investment_account._balance == 0
    assert investment_account.investment_portfolio['stocks'] == 500
    assert investment_account.investment_portfolio['bonds'] == 300
    assert investment_account.investment_portfolio['etf'] == 200


def test_project_yearly_growth(investment_account):
    investment_account.add_investment('stocks', 500)
    investment_account.add_investment('bonds', 300)
    investment_account.add_investment('etf', 200)

    growth_rates = {
        'stocks': '10%',
        'bonds': '4%',
        'etf': '7%'
    }

    total = investment_account.project_yearly_growth(growth_rates)

    assert total == 76
    assert investment_account._balance == 0
    assert investment_account.investment_portfolio == {
        'stocks': 500,
        'bonds': 300,
        'etf': 200
    }


def test_investment_account_withdraw(investment_account):
    investment_account.withdraw(500)
    assert investment_account._balance == 500


def test_investment_account_withdraw_insufficient_funds(investment_account):
    with pytest.raises(InsufficientFundsError) as e:
        investment_account.withdraw(1500)
    assert investment_account._balance == 1000


def test_investment_account_info(investment_account):
    info = investment_account.get_account_info()

    assert info['owner_data']['name'] == 'test_user'
    assert info['owner_data']['age'] == 25
    assert info['account_id'] == '1234567890'
    assert info['currency'] == 'USD'
    assert info['balance'] == 1000
    assert info['status'] == 'active'
    assert info['investment_portfolio'] == {
        'stocks': 0,
        'bonds': 0,
        'etf': 0
    }








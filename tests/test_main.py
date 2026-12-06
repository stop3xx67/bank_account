from models import BankAccount, SavingsAccount, PremiumAccount, InvestmentAccount, Bank, Client, Transaction, TransactionProcessor, TransactionQueue
from datetime import datetime
from exceptions import (
    AccountFrozenError,
    AccountClosedError,
    InvalidOperationError,
    InsufficientFundsError
)
import pytest

@pytest.fixture
def queue():
    return TransactionQueue()

@pytest.fixture
def processor(bank, queue):
    return TransactionProcessor(bank, queue)


@pytest.fixture
def client():
    return Client(
        full_name='test_user',
        age=25,
        phone='123456789',
        email='test@gmail.com',
        password='password123'
    )


@pytest.fixture
def bank(client):
    bank = Bank()
    bank.add_client(client)
    return bank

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
        'stocks': 0.10,
        'bonds': 0.04,
        'etf': 0.07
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

def test_add_client(bank, client):
    assert client.id in bank.clients


def test_open_account(bank, client, active_account):
    bank.open_account(client.id, active_account)

    assert active_account.account_id in client._accounts
    assert active_account.status == 'active'


def test_close_account(bank, client, active_account):
    bank.open_account(client.id, active_account)
    bank.withdraw(client.id, active_account.account_id, 1000)
    bank.close_account(client.id, active_account.account_id)

    assert active_account.status == 'closed'


def test_freeze_unfreeze_account(bank, client, active_account):
    bank.open_account(client.id, active_account)

    bank.freeze_account(client.id, active_account.account_id)
    assert active_account.status == 'frozen'

    bank.unfreeze_account(client.id, active_account.account_id)
    assert active_account.status == 'active'


def test_authenticate_client(bank, client):
    assert bank.authenticate_client(client.id, 'password123') is True


def test_block_client(bank, client):
    for _ in range(3):
        bank.authenticate_client(client.id, 'wrong_password')

    assert client._status == 'blocked'
    assert client._failed_attempts == 3
    assert len(bank.suspicious_actions) == 1


def test_get_total_balance(bank, client, active_account):
    bank.open_account(client.id, active_account)

    assert bank.get_total_balance() == {'USD': 1000}


def test_get_clients_ranking(bank, client, active_account):
    bank.open_account(client.id, active_account)

    ranking = bank.get_clients_ranking()

    assert ranking[0]['client_id'] == client.id
    assert ranking[0]['balance'] == 1000







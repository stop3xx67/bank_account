from models import BankAccount, SavingsAccount, PremiumAccount, InvestmentAccount, Bank, Client
from exceptions import AccountFrozenError, AccountClosedError, InvalidOperationError, InsufficientFundsError

active_account = BankAccount(name='stop3xx', age=30, balance=1000, currency='USD', account_id='2950294315', status='active')
frozen_account = BankAccount(name='stop3xx', age=30, balance=1000, currency='USD', account_id='2950294316', status='frozen')

try:
    frozen_account.deposit(100)
except AccountFrozenError as e:
    print(e)

try:
    frozen_account.withdraw(100)
except AccountFrozenError as e:
    print(e)

try:
    active_account.withdraw(2000)
except InsufficientFundsError as e:
    print(e)

active_account.deposit(500)
active_account.withdraw(200)

print(active_account)
print(frozen_account)


savings_account = SavingsAccount(name='stop3xx', age=30, balance=5000, currency='USD', account_id='2950294318', status='active')
premium_account = PremiumAccount(name='stop3xx', age=30, balance=1000, currency='USD', account_id='2950294317', status='active')
investment_account = InvestmentAccount(name='stop3xx', age=30, balance=1000000, currency='USD', account_id='2950294319', status='active')

try:
    savings_account.withdraw(4500)
except InsufficientFundsError as e:
    print(e)

savings_account.apply_monthly_interest()
savings_account.apply_monthly_interest()
savings_account.apply_monthly_interest()

savings_account.deposit(1000)
savings_account.withdraw(500)

print(savings_account)


premium_account.withdraw(500)

try:
    premium_account.withdraw(100000000000)
except InvalidOperationError as e:
    print(e)

premium_account.deposit(45000)
premium_account.withdraw(50000)

print(premium_account)


investment_account.add_investment('stocks', 100000)
investment_account.add_investment('bonds', 50000)
investment_account.add_investment('etf', 200000)

try:
    investment_account.add_investment('reserves', 10000)
except ValueError as e:
    print(e)

try:
    investment_account.add_investment('stocks', -20000)
except InvalidOperationError as e:
    print(e)

try:
    investment_account.add_investment('stocks', 20000000)
except InsufficientFundsError as e:
    print(e)


percentages = {
    'stocks': '5%',
    'bonds': '7%',
    'etf': '10%'
}


money_growth = investment_account.project_yearly_growth(percentages)
print(money_growth)

print(investment_account)


bank = Bank()

client1 = Client(
    full_name='Ivan Ivanov',
    age=25,
    phone='123456789',
    email='ivan@gmail.com',
    password='password123'
)

client2 = Client(
    full_name='Petr Petrov',
    age=30,
    phone='987654321',
    email='petr@gmail.com',
    password='password456'
)

bank.add_client(client1)
bank.add_client(client2)


account1 = BankAccount(
    name=client1.full_name,
    age=client1.age,
    balance=5000,
    currency='USD'
)

bank.open_account(client1.id, account1)





    








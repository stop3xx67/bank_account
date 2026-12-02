from models import BankAccount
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
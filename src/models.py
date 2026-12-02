from abc import ABC, abstractmethod
from exceptions import AccountFrozenError, AccountClosedError, InvalidOperationError, InsufficientFundsError
from utils import (
    validate_account_id,
    validate_owner_data,
    validate_balance,
    validate_currency,
    validate_status,
    generate_account_id
)

class AbstractAccount(ABC):
    def __init__(self, account_id, name, age, balance, currency, status):
        self.account_id = account_id
        self.owner_data = {
            "name": name,
            "age": age
        }
        self.currency = currency
        self._balance = balance
        self.status = status


    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    @abstractmethod
    def get_account_info(self):
        pass


class BankAccount(AbstractAccount):
    def __init__(self, name, age, balance, currency, account_id=None, status='closed'):
        validate_owner_data(name, age)
        validate_balance(balance)
        validate_currency(currency)
        if account_id is None:
            account_id = generate_account_id()
        validate_account_id(account_id)
        validate_status(status)

        super().__init__(account_id, name, age, balance, currency, status)



    @staticmethod
    def _check_status(status):
        if status == 'frozen':
            raise AccountFrozenError('Счет заморожен. Операция невозможна')
        if status == 'closed':
            raise AccountClosedError('Счет закрыт. Операция невозможна')

    @staticmethod
    def _check_amount(amount):
        if type(amount) not in (int, float) or amount <= 0:
            raise InvalidOperationError('Сумма операции должна быть положительной')


    def deposit(self, amount):
        self._check_status(self.status)
        self._check_amount(amount)
        self._balance += amount


    def withdraw(self, amount):
        self._check_status(self.status)
        self._check_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError('Недостаточно средств на счете')
        self._balance -= amount


    def get_account_info(self):
        return {
            "account_id": self.account_id,
            "owner_data": self.owner_data,
            "balance": self._balance,
            "currency": self.currency,
            "status": self.status
        }


    def __str__(self):
        return f"""
        Тип счета : {type(self).__name__}
        Инфа по клиенту : {self.owner_data}
        Последние 4 цифрв счета : {self.account_id[-4:]}
        Статус счета : {self.status}
        Баланс и валюта : {self._balance} {self.currency}
        """

obj = BankAccount(name='John Doe', age=30, balance=1000, currency='USD', account_id='2950294315', status='active')
print(obj)
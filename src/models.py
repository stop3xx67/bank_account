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



class SavingsAccount(BankAccount):
    def __init__(self, name, age, balance, currency, account_id=None, status='closed', min_balance=1000, interest_rate=0.05):
        super().__init__(name, age, balance, currency, account_id, status)

        if type(min_balance) not in (int, float) or min_balance < 0:
            raise ValueError("Минимальный баланс должен быть числом не меньше 0")
        if type(interest_rate) is not float or interest_rate < 0 or interest_rate > 1:
            raise ValueError("Процентная ставка должна быть числом от 0 до 1")


        self.min_balance = min_balance
        self.interest_rate = interest_rate


    def withdraw(self, amount):
        self._check_amount(amount)
        self._check_status(self.status)

        if self._balance - amount < self.min_balance:
            raise InsufficientFundsError("Недостаточно средств для снятия")

        self._balance -= amount


    def apply_monthly_interest(self):
        self._check_status(self.status)
        self._balance = self._balance * (1 + self.interest_rate)


    def __str__(self):
        info = super().__str__()

        info += f"""
        Процентная ставка: {self.interest_rate * 100}%
        Минимальный баланс: {self.min_balance}
        """

        return info


    def get_account_info(self):
        info = super().get_account_info()
        info['interest_rate'] = self.interest_rate * 100
        info['min_balance'] = self.min_balance
        return info


class PremiumAccount(BankAccount):
    def __init__(self, name, age, balance, currency, account_id=None, status='closed', min_balance=-10000):
        super().__init__(name, age, balance, currency, account_id, status)
        self.min_balance = min_balance
        self.max_withdraw_amount = 100000
        self.__commision_rate = 0.05


    def withdraw(self, amount):
        self._check_amount(amount)
        self._check_status(self.status)

        if amount > self.max_withdraw_amount:
            raise InvalidOperationError("Перевод больше максимального допустимого")   
        if self._balance - amount - self.commision_rate * amount >= self.min_balance:
            self._balance -= self.commision_rate * amount
            self._balance -= amount
        else:
            raise InsufficientFundsError("Недостаточно средств для снятия")


    @property
    def commision_rate(self):
        return self.__commision_rate


    def __str__(self):
        info = super().__str__()

        info += f""""
        Минимальный баланс: {self.min_balance}
        Максимальный размер перевода: {self.max_withdraw_amount}
        Процентная комиссия: {self.commision_rate * 100}%
        """        

        return info


    def get_account_info(self):
        info = super().get_account_info()
        info['commision_rate'] = self.commision_rate
        info['min_balance'] = self.min_balance
        return info


class InvestmentAccount(BankAccount):
    def __init__(self, name, age, balance, currency, account_id=None, status='closed'):
        super().__init__(name, age, balance, currency, account_id, status)

        self.investment_portfolio = {
            'stocks': 0,
            'bonds': 0,
            'etf': 0
            }

    def add_investment(self, investment_type, amount):
        self._check_status(self.status)
        self._check_amount(amount)

        if investment_type not in self.investment_portfolio:
            raise ValueError("Недопустимый тип инвестиции")
        if self._balance < amount:
            raise InsufficientFundsError("Недостаточно средств для инвестиций")

        self.investment_portfolio[investment_type] += amount
        self._balance -= amount


    def project_yearly_growth(self, growth_rates: dict):
        total = 0

        for investment_type, growth_rate in growth_rates.items():

            if investment_type not in self.investment_portfolio:
                raise ValueError("Недопустимый тип инвестиции")
            
            try:
                if float(growth_rate[:-1]) > 0:
                    total += self.investment_portfolio[investment_type] * (float(growth_rate[:-1]) / 100)
                else:
                    raise ValueError("Отрицательный процент должен быть положительным")
            except ValueError:
                raise ValueError("Неверный формат данных для процентного роста")

        if total < 0:
            raise ValueError("Итоговый рост должен быть положительным")

        return total


    def withdraw(self, amount):
        self._check_status(self.status)
        self._check_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError('Недостаточно средств на счете')
        self._balance -= amount


    def get_account_info(self):
        info = super().get_account_info()
        info['investment_portfolio'] = self.investment_portfolio
        return info


    def __str__(self):
        info = super().__str__()

        info += f"""
        Инвестиционный портфель: {self.investment_portfolio}
        """

        return info
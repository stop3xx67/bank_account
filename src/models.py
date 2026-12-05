from abc import ABC, abstractmethod
from exceptions import AccountFrozenError, AccountClosedError, InvalidOperationError, InsufficientFundsError
from utils import (
    validate_account_id,
    validate_owner_data,
    validate_balance,
    validate_currency,
    generate_account_id,
    generate_client_id
)
from datetime import datetime

class AbstractAccount(ABC):
    def __init__(self, account_id, name, age, balance, currency, status):
        self.account_id = account_id
        self.owner_data = {
            "name": name,
            "age": age
        }
        self.currency = currency
        self._balance = balance
        self._status = status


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
        super().__init__(account_id, name, age, balance, currency, status)


    def __setattr__(self, name, value):
        if name == '_status' and value not in ('active', 'frozen', 'closed'):
            raise ValueError('Недопустимый статус счета')
        super().__setattr__(name, value)

    @property
    def status(self):
        return self._status


    @staticmethod
    def _check_status(status):
        if status == 'frozen':
            raise AccountFrozenError('Счет заморожен. Операция невозможна')
        if status == 'closed':
            raise AccountClosedError('Счет закрыт. Операция невозможна')


    @staticmethod
    def _check_amount(amount):
        import math
        if type(amount) not in (int, float) or amount <= 0:
            raise InvalidOperationError('Сумма операции должна быть положительной')
        if not math.isfinite(amount):
            raise InvalidOperationError('Сумма операции должна быть конечным числом')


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
        if type(min_balance) not in (int, float) or min_balance < 0:
            raise ValueError("Минимальный баланс должен быть числом не меньше 0")
        if type(interest_rate) is not float or interest_rate < 0 or interest_rate > 1:
            raise ValueError("Процентная ставка должна быть числом от 0 до 1")

        self.min_balance = min_balance
        self.interest_rate = interest_rate

        super().__init__(name, age, balance, currency, account_id, status)


    def __setattr__(self, name, value):
        if name == '_balance' and value < self.min_balance:
            raise ValueError("Баланс не может быть меньше минимального баланса")
        super().__setattr__(name, value)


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
        self.__types = ['stocks', 'bonds', 'etf']

        self.investment_portfolio = {
            'stocks': 0,
            'bonds': 0,
            'etf': 0
            }


    def add_investment(self, investment_type, amount):
        self._check_status(self.status)
        self._check_amount(amount)

        if investment_type not in self.__types:
            raise ValueError("Недопустимый тип инвестиции")
        if self._balance < amount:
            raise InsufficientFundsError("Недостаточно средств для инвестиций")

        self.investment_portfolio[investment_type] += amount
        self._balance -= amount


    def project_yearly_growth(self, growth_rates: dict):
        import math
        total = 0

        for investment_type, growth_rate in growth_rates.items():

            if investment_type not in self.__types:
                raise ValueError("Недопустимый тип инвестиции")

            if type(growth_rate) not in (int, float):
                raise ValueError("Ставка должна быть числом")

            if not math.isfinite(growth_rate):
                raise ValueError("Ставка должна быть конечным числом")

            if not 0 <= growth_rate <= 1:
                raise ValueError("Ставка должна быть от 0 до 1")
            
            total += self.investment_portfolio[investment_type] * growth_rate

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


class Client:
    def __init__(self, full_name, age, phone, email, password, status='active'):
        validate_owner_data(full_name, age)

        if status not in ('active', 'blocked'):
            raise ValueError('Недопустимый статус клиента')

        self.id = generate_client_id()
        self.full_name = full_name
        self.age = age
        self.phone = phone
        self.email = email
        self._status = status
        self._accounts = []
        self._password = password
        self._failed_attempts = 0


class Bank:
    def __init__(self):
        self.__clients = {}
        self.__accounts = {}
        self.__suspicious_actions = []

    @property
    def clients(self):
        return self.__clients.copy()

    @property
    def suspicious_actions(self):
        return [action.copy() for action in self.__suspicious_actions]

    def _mark_suspicious_action(self, client_id, reason):
        self.__suspicious_actions.append({
            'client_id': client_id,
            'reason': reason,
            'time': datetime.now()
        })

    def _check_operation_time(self, client_id):
        current_hour = datetime.now().hour

        if 0 <= current_hour < 5:
            self._mark_suspicious_action(
                client_id,
                'Попытка проведения ночной операции'
            )

            raise InvalidOperationError(
                'Операции запрещены с 00:00 до 05:00'
            )

    def _get_client(self, client_id):
        if client_id not in self.__clients:
            raise KeyError('Клиент с таким ID не найден')

        return self.__clients[client_id]

    def _check_client_status(self, client):
        if client._status != 'active':
            raise InvalidOperationError('Клиент заблокирован')

    def _get_client_account(self, client_id, account_id):
        client = self._get_client(client_id)

        if account_id not in self.__accounts:
            raise KeyError('Счет не найден')

        if account_id not in client._accounts:
            self._mark_suspicious_action(
                client_id,
                'Попытка доступа к чужому счету'
            )

            raise InvalidOperationError(
                'Счет не принадлежит клиенту'
            )

        return self.__accounts[account_id]

    def add_client(self, client):
        if client.id in self.__clients:
            raise ValueError('Клиент уже существует')

        self.__clients[client.id] = client

    def open_account(self, client_id, account):
        client = self._get_client(client_id)

        self._check_client_status(client)
        self._check_operation_time(client_id)

        if account.account_id in self.__accounts:
            raise ValueError('Счет уже существует')

        if (account.owner_data['name'] != client.full_name or account.owner_data['age'] != client.age):
            raise ValueError('Данные владельца не совпадают')

        account._status = 'active'

        self.__accounts[account.account_id] = account
        client._accounts.append(account.account_id)

    def close_account(self, client_id, account_id):
        account = self._get_client_account(client_id, account_id)

        self._check_client_status(self._get_client(client_id))
        self._check_operation_time(client_id)

        if account.status == 'closed':
            raise ValueError('Счет уже закрыт')

        if account._balance != 0:
            raise InvalidOperationError('Баланс счета должен быть равен 0')

        account._status = 'closed'

    def freeze_account(self, client_id, account_id):
        account = self._get_client_account(client_id, account_id)

        self._check_operation_time(client_id)

        if account.status != 'active':
            raise ValueError('Счет не активен')

        account._status = 'frozen'

    def unfreeze_account(self, client_id, account_id):
        account = self._get_client_account(client_id, account_id)

        self._check_operation_time(client_id)

        if account.status != 'frozen':
            raise ValueError('Счет не заморожен')

        account._status = 'active'

    def authenticate_client(self, client_id, password):
        client = self._get_client(client_id)

        self._check_client_status(client)

        if client._password == password:
            client._failed_attempts = 0
            return True

        client._failed_attempts += 1

        if client._failed_attempts >= 3:
            client._status = 'blocked'

            self._mark_suspicious_action(
                client_id,
                'Три неудачные попытки входа'
            )

        return False

    def search_accounts(self, client_id, account_id):
        client = self._get_client(client_id)
        self._check_client_status(client)

        return self._get_client_account(client_id, account_id)

    def deposit(self, client_id, account_id, amount):
        client = self._get_client(client_id)
        self._check_client_status(client)
        self._check_operation_time(client_id)

        account = self._get_client_account(client_id, account_id)
        account.deposit(amount)

    def withdraw(self, client_id, account_id, amount):
        client = self._get_client(client_id)
        self._check_client_status(client)
        self._check_operation_time(client_id)

        account = self._get_client_account(client_id, account_id)
        account.withdraw(amount)

    def add_investment(self, client_id, account_id, investment_type, amount):
        client = self._get_client(client_id)
        self._check_client_status(client)
        self._check_operation_time(client_id)

        account = self._get_client_account(client_id, account_id)

        if not isinstance(account, InvestmentAccount):
            raise InvalidOperationError('Счет не является инвестиционным')

        account.add_investment(investment_type, amount)

    def get_total_balance(self):
        totals = dict()

        for account in self.__accounts.values():

            if account.status == 'closed':
                continue

            if account.currency not in totals:
                totals[account.currency] = 0

            totals[account.currency] += account._balance

        return totals
                

    def get_clients_ranking(self, currency='USD'):
        ranking = []

        for client in self.__clients.values():
            total = 0

            for account_id in client._accounts:
                account = self.__accounts[account_id]

                if account.currency == currency and account.status != 'closed':
                    total += account._balance

            ranking.append({
                'client_id': client.id,
                'full_name': client.full_name,
                'balance': total
            })

        return sorted(
            ranking,
            key=lambda client: client['balance'],
            reverse=True
        )
            

from __future__ import annotations
from abc import ABC, abstractmethod
from exceptions import AccountFrozenError, AccountClosedError, InvalidOperationError, InsufficientFundsError, HighRiskError
from utils import (
    validate_account_id,
    validate_owner_data,
    validate_balance,
    validate_currency,
    generate_account_id,
    generate_client_id
)
from datetime import datetime, timedelta
import json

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
        self._balance_history = [balance]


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
    def accounts(self):
        return self.__accounts.copy()

    @property
    def suspicious_actions(self):
        return [action.copy() for action in self.__suspicious_actions]


    def get_account_owner(self, account_id):
        for client in self.clients.values():
            if account_id in client._accounts:
                return client

        raise ValueError('Счет не найден')



    def get_client_accounts(self, client_id):
        client = self._get_client(client_id)
        return client._accounts[:]


    def get_account_by_id(self, account_id):
        if account_id not in self.__accounts:
            raise ValueError('Счет не найден')

        return self.__accounts[account_id]
    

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


    def get_total_balance_of_client(self, client_id):
        totals = {}
        client = self._get_client(client_id)

        for account_id in client._accounts:
            account = self.__accounts[account_id]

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
            


class Transaction:
    def __init__(self, transaction_type, amount, currency, sender_id, receiver_id, scheduled_at=None):
        self.transaction_id = generate_client_id()
        self.transaction_type = transaction_type
        self.amount = amount
        self.currency = currency
        self.sender_id = sender_id
        self.receiver_id = receiver_id
        self._commission_rate = 0
        self._commission = 0
        self._transaction_status = 'pending'
        self._failure_reason = None
        self.priority = None
        self._created_at = datetime.now()
        self._scheduled_at = scheduled_at
        self._processed_at = None
        self.retry_count = 0
        self._risk_score = 0
        self._risk_level = None



class TransactionQueue:
    def __init__(self):
        self.transactions = dict()


    def add_transaction(self, sender_account, transaction: Transaction):
        transaction.priority = self._get_priority(sender_account)
        self.transactions[transaction.transaction_id] = transaction


    def _get_priority(self, sender_account):
        if isinstance(sender_account, PremiumAccount):
            return 1
        
        elif type(sender_account) in (SavingsAccount, InvestmentAccount):
            return 2
        
        elif isinstance(sender_account, BankAccount):
            return 3
        
        else:
            raise ValueError("Неизвестный тип счета")


    def get_next_transaction(self):
        available_transactions = []

        for transaction in self.transactions.values():
            if transaction._scheduled_at is None or datetime.now() >= transaction._scheduled_at:
                available_transactions.append(transaction)

        if not available_transactions:
            return None

        transaction = min(
            available_transactions,
            key=lambda t: t.priority
            )

        del self.transactions[transaction.transaction_id]

        return transaction
    

    def get_cancelled_transactions(self, transaction_id):
        if transaction_id not in self.transactions:
            raise ValueError("Транзакция не найдена")

        transaction = self.transactions[transaction_id]

        if transaction._transaction_status != 'pending':
            raise ValueError("Транзакция уже выполнена или отменена")

        transaction._transaction_status = 'cancelled'

        del self.transactions[transaction_id]

        return transaction



class TransactionProcessor:
    def __init__(self, bank: Bank, queue: TransactionQueue, risk: RiskAnalyzer, log: AuditLog):
        self.bank = bank
        self.queue = queue
        self.risk = risk
        self.log = log
        self._transactions_errors = []

        self.exchange_rates = {
            'USD': 1,
            'EUR': 0.9,
            'RUB': 90,
            'KZT': 500,
            'CNY': 7.2
        }


    def _calculate_comission(self, transaction: Transaction):
        if transaction.transaction_type == 'external':
            return transaction.amount * 0.01
        return 0


    def convertation_currency(self, amount, currency_from, currency_to):
        if currency_from == currency_to:
            return amount

        usd_amount_from = amount / self.exchange_rates[currency_from]

        amount_to = self.exchange_rates[currency_to] * usd_amount_from

        return round(amount_to, 2)


    def _execute_transaction(self, transaction: Transaction):
        account_from = self.bank.get_account_by_id(transaction.sender_id)
        account_to = self.bank.get_account_by_id(transaction.receiver_id)
        client = self.bank.get_account_owner(transaction.sender_id)

        if account_from.currency != transaction.currency:
            raise InvalidOperationError('Невозможно перевести деньги в другую валюту')

        self.bank._check_operation_time(client.id)

        account_from._check_status(account_from.status)
        account_to._check_status(account_to.status)

        old_balance_account_from = account_from._balance
        old_balance_account_to = account_to._balance

        comission = self._calculate_comission(transaction)

        total_amount = transaction.amount + comission

        converted_amount = self.convertation_currency(
            transaction.amount,
            account_from.currency,
            account_to.currency
        )

        try:
            account_from.withdraw(total_amount)
            account_to.deposit(converted_amount)

        except Exception:
            account_from._balance = old_balance_account_from
            account_to._balance = old_balance_account_to
            raise

        transaction._commission = comission

        account_from._balance_history.append(account_from._balance)

        if account_to is not account_from:
            account_to._balance_history.append(account_to._balance)


    def process_transaction(self, transaction: Transaction):
        if transaction._transaction_status != 'pending':
            raise InvalidOperationError('Транзакция уже обработана')

        transaction._transaction_status = 'proccesing'

        self.risk.analyze_transaction(transaction)
        self.risk.add_transaction(transaction)

        if transaction._risk_level == 'high':
            transaction._transaction_status = 'failed'
            transaction._failure_reason = 'Высокий риск'
            transaction._processed_at = datetime.now()
            self.log.add_log(
                'ERROR',
                'Высокий риск',
                transaction.sender_id,
                transaction.transaction_id
                )

            raise HighRiskError('Высокий риск')


        if transaction._risk_level == 'medium':
            self.log.add_log(
                'WARNING',
                'Средний риск',
                transaction.sender_id,
                transaction.transaction_id
                )

        
        if transaction._risk_level == 'low':
            self.log.add_log(
                'INFO',
                'Низкий риск',
                transaction.sender_id,
                transaction.transaction_id
                )


        for attempt in range(3):
            try:
                self._execute_transaction(transaction)
                transaction._transaction_status = 'success'
                transaction._failure_reason = None

                self.log.add_log(
                    'INFO',
                    'Транзакция успешно выполнена',
                    transaction.sender_id,
                    transaction.transaction_id
                    )

                break

            except (ConnectionError, TimeoutError) as ex:
                transaction._failure_reason = str(ex)

                if attempt == 2:
                    transaction._transaction_status = 'failed'

                    self._transactions_errors.append({
                        'Причина': transaction._failure_reason,
                        'Дата': datetime.now(),
                        'Счет отправителя': transaction.sender_id,
                    })

                    self.log.add_log(
                        'ERROR',
                        str(ex),
                        transaction.sender_id,
                        transaction.transaction_id
                        )
                else:
                    transaction.retry_count += 1

                    self.log.add_log(
                        'WARNING',
                        'Повторная попытка выполнения транзакции',
                        transaction.sender_id,
                        transaction.transaction_id
                        )
                   

            except Exception as ex:
                transaction._transaction_status = 'failed'
                transaction._failure_reason = str(ex)
                self._transactions_errors.append({
                    'Причина': transaction._failure_reason,
                    'Дата': datetime.now(),
                    'Счет отправителя': transaction.sender_id,
                    })

                self.log.add_log(
                    'ERROR',
                    str(ex),
                    transaction.sender_id,
                    transaction.transaction_id
                    )

                break

        transaction._processed_at = datetime.now()


    def procces_queue(self):
        processed_transactions = []

        while True:
            transaction = self.queue.get_next_transaction()

            if transaction is None:
                break

            try:
                self.process_transaction(transaction)
            except HighRiskError:
                pass

            processed_transactions.append(transaction)

        return processed_transactions



class AuditLog:
    def __init__(self):
        self._logs = []
        self._errors = ['INFO', 'WARNING', 'ERROR']


    def add_log(self, level, message, sender_id, transaction_id):
        if level not in self._errors:
            raise ValueError("Неверный уровень логирования")
    
        self._logs.append({
            'Уровень': level,
            'Сообщение': message,
            'ID аккаунта отправителя': sender_id,
            'ID транзакции': transaction_id,
            'Время': datetime.now(),
            'ID лога': generate_account_id()
            })


    def save_to_file(self):
        with open('audit_log.txt', 'w', encoding='utf-8') as file:
            json.dump(self._logs,
                      file,
                      ensure_ascii=False,
                      indent=4,
                      default=str
                      )


    def filter_logs(self, level=None, transaction_id=None):
        result = []

        for log in self._logs:
            if level is not None and log['Уровень'] != level:
                continue

            if transaction_id is not None and log['ID транзакции'] != transaction_id:
                continue

            result.append(log)

        return result


    def get_error_statistics(self):
        logs_stats = {
            'total_logs': len(self._logs),
            'info': 0,
            'warning': 0,
            'error': 0
            }

        for log in self._logs:
            if log['Уровень'] == 'INFO':
                logs_stats['info'] += 1
            if log['Уровень'] == 'WARNING':
                logs_stats['warning'] += 1
            if log['Уровень'] == 'ERROR':
                logs_stats['error'] += 1

        return logs_stats



class RiskAnalyzer:
    def __init__(self):
        self._transaction_history = []

        self.exchange_rates = {
                            'USD': 1,
                            'EUR': 0.9,
                            'RUB': 90,
                            'KZT': 500,
                            'CNY': 7.2
                        }


    def add_transaction(self, transaction: Transaction):
        if transaction in self._transaction_history:
            raise ValueError("Транзакция уже была добавлена")
        self._transaction_history.append(transaction)


    def _check_amount(self, transaction: Transaction):
        if transaction.amount / self.exchange_rates[transaction.currency] > 10000:
            return 40
        return 0


    def _check_frequency(self, transaction: Transaction):
        time_now = datetime.now()
        count = 0

        for trans in self._transaction_history:
            if trans.sender_id == transaction.sender_id and time_now - trans._created_at < timedelta(minutes=5):
                count += 1

        return 30 if count >= 4 else 0


    def _check_new_receiver(self, transaction: Transaction):
        for trans in self._transaction_history:
            if (
                trans.sender_id == transaction.sender_id
                and trans.receiver_id == transaction.receiver_id
                and trans._transaction_status == 'success'
                ):
                return 0
        return 20


    def _check_night_operations(self, transaction: Transaction):
        return 30 if transaction._created_at.hour in range(0, 5) else 0


    def analyze_transaction(self, transaction: Transaction):
        score = (
            self._check_frequency(transaction)
            + self._check_amount(transaction)
            + self._check_new_receiver(transaction)
            + self._check_night_operations(transaction)
            )

        if score >= 60:
            transaction._risk_level = 'high' 
        elif 30 <= score < 60:
            transaction._risk_level = 'medium'
        else:
            transaction._risk_level = 'low'

        transaction._risk_score = score


    def get_suspicious_transactions(self):
        res = []

        for trans in self._transaction_history:
            if trans._risk_level in ('high', 'medium'):
                res.append(trans)

        return res


    def get_client_risk_profile(self, client_id, bank: Bank):
        accounts = bank.get_client_accounts(client_id)

        transactions = []

        for transaction in self._transaction_history:
            if transaction.sender_id in accounts:
                transactions.append(transaction)

        total_transactions = len(transactions)
        low_risk = 0
        medium_risk = 0
        high_risk = 0

        risk_score = 0

        for transaction in transactions:
            risk_score += transaction._risk_score

            if transaction._risk_level == 'low':
                low_risk += 1
            if transaction._risk_level == 'medium':
                medium_risk += 1
            if transaction._risk_level == 'high':
                high_risk += 1

        average_risk_score = risk_score / total_transactions if transactions else 0

        profile = {
            'total_transactions': total_transactions,
            'low_risk_transactions': low_risk,
            'medium_risk_transactions': medium_risk,
            'high_risk_transactions': high_risk,
            'average_risk_score': average_risk_score,
            'client_id': client_id
            }

        return profile


    def get_client_transaction_history(self, client_id, bank: Bank):
        transactions = []

        for trans in self._transaction_history:
            if trans.sender_id == client_id or trans.receiver_id == client_id:
                transactions.append(trans)

        return transactions


    def get_client_succesful_operations(self, client_id, bank: Bank):
        transactions = []

        for trans in self._transaction_history:
            if (trans.sender_id == client_id or trans.receiver_id == client_id) and trans._transaction_status == 'success':
                transactions.append(trans)

        return transactions


    def get_client_failed_operations(self, client_id, bank: Bank):
        transactions = []

        for trans in self._transaction_history:
            if (trans.sender_id == client_id or trans.receiver_id == client_id) and trans._transaction_status == 'failed':
                transactions.append(trans)

        return transactions


    def get_successful_operations_rate(self, bank: Bank):
        total_operations = len(self._transaction_history)
        succesful_operations = 0

        if total_operations == 0:
            return 0

        for client_id in bank.clients:
            success = self.get_client_succesful_operations(client_id, bank)
            succesful_operations += len(success)

        return total_operations / succesful_operations


    def get_failed_operations_rate(self, bank: Bank):
        total_operations = len(self._transaction_history)
        failed_operations = 0

        if total_operations == 0:
            return 0

        for client_id in bank.clients:
            failed = self.get_client_failed_operations(client_id, bank)
            failed_operations += len(failed)

        return total_operations / failed_operations


    def get_risked_transactions(self):
        transactions = []

        for trans in self._transaction_history:
            if trans._risk_level in ('high', 'medium'):
                transactions.append(trans)

        return transactions


    def get_low_risk_operations(self):
        transactions = []

        for trans in self._transaction_history:
            if trans._risk_level == 'low':
                transactions.append(trans)

        return transactions


    def get_high_risk_operations(self):
        transactions = []
    
        for trans in self._transaction_history:
            if trans._risk_level == 'high':
                transactions.append(trans)

        return transactions


    def get_medium_risk_operations(self):
        transactions = []

        for trans in self._transaction_history:
            if trans._risk_level == 'medium':
                transactions.append(trans)

        return transactions


    def get_average_risk_score(self):
        risk_scores = [trans._risk_score for trans in self._transaction_history]

        if risk_scores:
            return sum(risk_scores) / len(risk_scores)

        return 0


    def get_suspicious_transactions_of_client(self, client_id, bank: Bank):
        transactions = []

        for trans in self._transaction_history:
            if trans._risk_level in ('high', 'medium') and (client_id == trans.sender_id or client_id == trans.receiver_id):
                transactions.append(trans)

        return transactions





        











    






    

        


        

        

    


        


from models import (
    BankAccount,
    SavingsAccount,
    PremiumAccount,
    InvestmentAccount,
    Bank,
    Client,
    Transaction,
    TransactionProcessor,
    TransactionQueue,
    RiskAnalyzer,
    AuditLog
)

from exceptions import (
    AccountFrozenError,
    AccountClosedError,
    InvalidOperationError,
    InsufficientFundsError
)


# ==================== DAY 1 ====================

active_account = BankAccount(
    name='stop3xx', age=30, balance=1000,
    currency='USD', account_id='2950294315',
    status='active'
)

frozen_account = BankAccount(
    name='stop3xx', age=30, balance=1000,
    currency='USD', account_id='2950294316',
    status='frozen'
)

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


# ==================== DAY 2 ====================

savings_account = SavingsAccount(
    name='stop3xx', age=30, balance=5000,
    currency='USD', account_id='2950294318',
    status='active'
)

premium_account = PremiumAccount(
    name='stop3xx', age=30, balance=1000,
    currency='USD', account_id='2950294317',
    status='active'
)

investment_account = InvestmentAccount(
    name='stop3xx', age=30, balance=1000000,
    currency='USD', account_id='2950294319',
    status='active'
)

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
    'stocks': 0.05,
    'bonds': 0.07,
    'etf': 0.10
}

money_growth = investment_account.project_yearly_growth(percentages)

print(money_growth)
print(investment_account)


# ==================== DAY 3 ====================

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
    name=client1.full_name.split()[0],
    age=client1.age,
    balance=5000,
    currency='USD'
)

account2 = BankAccount(
    name=client2.full_name.split()[0],
    age=client2.age,
    balance=200,
    currency='EUR'
)

account3 = PremiumAccount(
    name=client1.full_name.split()[0],
    age=client1.age,
    balance=100,
    currency='USD'
)

account4 = BankAccount(
    name=client2.full_name.split()[0],
    age=client2.age,
    balance=500,
    currency='USD'
)

bank.open_account(client1.id, account1)
bank.open_account(client2.id, account2)
bank.open_account(client1.id, account3)
bank.open_account(client2.id, account4)

bank.freeze_account(client2.id, account4.account_id)


# ==================== DAY 4 ====================

queue = TransactionQueue()
risk = RiskAnalyzer()
log = AuditLog()

processor = TransactionProcessor(bank, queue, risk, log)

transactions = [
    Transaction(
        'internal', 100, 'USD',
        account1.account_id, account2.account_id
    ),
    Transaction(
        'external', 200, 'USD',
        account1.account_id, account2.account_id
    ),
    Transaction(
        'internal', 45, 'EUR',
        account2.account_id, account1.account_id
    ),
    Transaction(
        'internal', 200, 'USD',
        account3.account_id, account1.account_id
    ),
    Transaction(
        'internal', 50, 'USD',
        account1.account_id, account3.account_id
    ),
    Transaction(
        'internal', 100, 'USD',
        account4.account_id, account1.account_id
    ),
    Transaction(
        'internal', 20, 'USD',
        account1.account_id, account4.account_id
    ),
    Transaction(
        'internal', 10000, 'USD',
        account1.account_id, account2.account_id
    ),
    Transaction(
        'internal', 90, 'EUR',
        account2.account_id, account3.account_id
    ),
    Transaction(
        'external', 50, 'USD',
        account3.account_id, account2.account_id
    )
]


# ==================== DAY 5 ====================

# Добавляем подозрительную транзакцию

high_risk_transaction = Transaction(
    'internal',
    15000,
    'USD',
    account1.account_id,
    account2.account_id
)

transactions.append(high_risk_transaction)


# Добавляем транзакции в очередь

for transaction in transactions:
    sender_account = bank.get_account_by_id(
        transaction.sender_id
    )

    queue.add_transaction(sender_account, transaction)


# Обрабатываем очередь

results = processor.procces_queue()


# Выводим результаты всех транзакций

print('\n========== РЕЗУЛЬТАТЫ ТРАНЗАКЦИЙ ==========')

for transaction in results:
    print(f"""
    ID: {transaction.transaction_id}
    Тип: {transaction.transaction_type}
    Сумма: {transaction.amount} {transaction.currency}
    Приоритет: {transaction.priority}
    Комиссия: {transaction._commission}
    Статус: {transaction._transaction_status}
    Причина отказа: {transaction._failure_reason}
    Баллы риска: {transaction._risk_score}
    Уровень риска: {transaction._risk_level}
    Повторные попытки: {transaction.retry_count}
    Время завершения: {transaction._processed_at}
    """)


# Ошибки транзакций

print('\n========== ОШИБКИ ТРАНЗАКЦИЙ ==========')

for error in processor._transactions_errors:
    print(error)


# Итоговые балансы

print('\n========== ИТОГОВЫЕ БАЛАНСЫ ==========')

for account in [account1, account2, account3, account4]:
    print(account)


# Отчёт по подозрительным транзакциям

print('\n========== ПОДОЗРИТЕЛЬНЫЕ ТРАНЗАКЦИИ ==========')

suspicious_transactions = risk.get_suspicious_transactions()

for transaction in suspicious_transactions:
    print(f"""
    ID: {transaction.transaction_id}
    Сумма: {transaction.amount} {transaction.currency}
    Отправитель: {transaction.sender_id}
    Получатель: {transaction.receiver_id}
    Баллы риска: {transaction._risk_score}
    Уровень риска: {transaction._risk_level}
    Статус: {transaction._transaction_status}
    Причина отказа: {transaction._failure_reason}
    """)


# Риск-профили клиентов

print('\n========== РИСК-ПРОФИЛЬ ПЕРВОГО КЛИЕНТА ==========')

profile1 = risk.get_client_risk_profile(client1.id, bank)

for key, value in profile1.items():
    print(f'{key}: {value}')


print('\n========== РИСК-ПРОФИЛЬ ВТОРОГО КЛИЕНТА ==========')

profile2 = risk.get_client_risk_profile(client2.id, bank)

for key, value in profile2.items():
    print(f'{key}: {value}')


# Статистика ошибок

print('\n========== СТАТИСТИКА ЛОГОВ ==========')

statistics = log.get_error_statistics()

for key, value in statistics.items():
    print(f'{key}: {value}')


# Фильтрация журнала

print('\n========== INFO ==========')

for record in log.filter_logs(level='INFO'):
    print(record)


print('\n========== WARNING ==========')

for record in log.filter_logs(level='WARNING'):
    print(record)


print('\n========== ERROR ==========')

for record in log.filter_logs(level='ERROR'):
    print(record)


# Сохранение журнала в файл

log.save_to_file()

print('\nЖурнал аудита успешно сохранён')


# Проверки Day 5

print('\n========== ПРОВЕРКИ DAY 5 ==========')

assert high_risk_transaction._risk_level == 'high'
assert high_risk_transaction._transaction_status == 'failed'
assert high_risk_transaction._failure_reason == 'Высокий риск'

assert len(results) == len(transactions)

assert any(
    transaction._transaction_status == 'success'
    for transaction in results
)

assert all(
    transaction._processed_at is not None
    for transaction in results
)

assert all(
    transaction._risk_level in ('medium', 'high')
    for transaction in suspicious_transactions
)

assert (
    statistics['total_logs']
    == statistics['info']
    + statistics['warning']
    + statistics['error']
)

print('Все демонстрационные проверки Day 5 пройдены!')
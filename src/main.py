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

import random


def initialize_bank():
    bank = Bank()

    client1 = Client('Ivan Ivanov', 25, '79000000001', 'ivan@mail.com', 'password1')
    client2 = Client('Petr Petrov', 30, '79000000002', 'petr@mail.com', 'password2')
    client3 = Client('Alex Smirnov', 35, '79000000003', 'alex@mail.com', 'password3')
    client4 = Client('Anna Sokolova', 28, '79000000004', 'anna@mail.com', 'password4')
    client5 = Client('Dmitry Volkov', 40, '79000000005', 'dmitry@mail.com', 'password5')
    client6 = Client('Maria Popova', 32, '79000000006', 'maria@mail.com', 'password6')
    client7 = Client('Max Orlov', 45, '79000000007', 'max@mail.com', 'password7')

    clients = [
        client1, client2, client3, client4,
        client5, client6, client7
    ]

    for client in clients:
        bank.add_client(client)

    account1 = BankAccount('Ivan Ivanov', 25, 50000, 'USD')
    account2 = BankAccount('Petr Petrov', 30, 15000, 'EUR')
    account3 = BankAccount('Alex Smirnov', 35, 300000, 'RUB')
    account4 = BankAccount('Anna Sokolova', 28, 5000, 'USD')

    account5 = SavingsAccount('Ivan Ivanov', 25, 20000, 'USD')
    account6 = SavingsAccount('Dmitry Volkov', 40, 35000, 'EUR')
    account7 = SavingsAccount('Maria Popova', 32, 10000, 'USD')

    account8 = PremiumAccount('Petr Petrov', 30, 60000, 'EUR')
    account9 = PremiumAccount('Alex Smirnov', 35, 80000, 'USD')
    account10 = PremiumAccount('Max Orlov', 45, 120000, 'USD')

    account11 = InvestmentAccount('Dmitry Volkov', 40, 150000, 'USD')
    account12 = InvestmentAccount('Max Orlov', 45, 200000, 'USD')
    
    bank.open_account(client1.id, account1)
    bank.open_account(client2.id, account2)
    bank.open_account(client3.id, account3)
    bank.open_account(client4.id, account4)

    bank.open_account(client1.id, account5)
    bank.open_account(client5.id, account6)
    bank.open_account(client6.id, account7)

    bank.open_account(client2.id, account8)
    bank.open_account(client3.id, account9)
    bank.open_account(client7.id, account10)

    bank.open_account(client5.id, account11)
    bank.open_account(client7.id, account12)

    return bank


def generate_transactions(bank: Bank) -> list[Transaction]:
    transactions = []
    types = ['internal', 'external']
    currency = ['RUB', 'USD', 'EUR', 'KZT', 'CNY']

    accounts = list(bank.accounts.values())

    for _ in range(40):
        account1, account2 = random.sample(accounts, 2)
        amount = random.randint(1, 20000)
        transaction_type = random.choice(types)
        currency = account1.currency
        transaction = Transaction(transaction_type, amount, currency, account1.account_id, account2.account_id)
        transactions.append(transaction)

    return transactions


def simulate_transactions(bank: Bank, transactions: list):
    queue = TransactionQueue()
    log = AuditLog()
    risk = RiskAnalyzer()

    processor = TransactionProcessor(bank, queue, risk, log)

    for transaction in transactions:
        sender_account = bank.get_account_by_id(transaction.sender_id)

        queue.add_transaction(sender_account, transaction)

        log.add_log('INFO',
                    'Транзакция добавлена в очередь',
                    transaction.sender_id,
                    transaction.transaction_id
                    )

    results = processor.procces_queue()

    return results, risk, log


def show_client_accounts(bank: Bank, client_id: str):
    client = bank._get_client(client_id)

    if not client._accounts:
        print('Клиент не имеет счетов')
        return


    for account_id in client._accounts:
        account = bank.get_account_by_id(account_id)

        print(f'ID счета: {account.account_id}')
        print(f'Владелец: {account.owner_data}')
        print(f'Баланс: {account._balance}')
        print(f'Валюта: {account.currency}')
        print(f'Статус: {account.status}')


def show_client_history(bank: Bank, client_id: str, results: list):
    client = bank._get_client(client_id)

    if not client._accounts:
        print('Клиент не имеет счетов')
        return

    accounts = client._accounts

    trans_of_this_client = []

    for transaction in results:
        if transaction.sender_id in accounts or transaction.receiver_id in accounts:
            trans_of_this_client.append(transaction)

    for transaction in trans_of_this_client:
        print(f'ID: {transaction.transaction_id}')
        print(f'Сумма: {transaction.amount} {transaction.currency}')
        print(f'Статус: {transaction._transaction_status}')
        print(f'Риск: {transaction._risk_level}')
        print(f'Причина отказа: {transaction._failure_reason}')


def show_risk_operation(bank: Bank, client_id: str, results: list):
    client = bank._get_client(client_id)

    if not client._accounts:
        print('Клиент не имеет счетов')
        return []

    trans_of_this_client = []

    for transaction in results:
        if transaction._risk_level in ('high', 'medium') and (transaction.sender_id in client._accounts or transaction.receiver_id in client._accounts):
            trans_of_this_client.append(transaction)

    for transaction in trans_of_this_client:
        print(f'ID: {transaction.transaction_id}')
        print(f'Сумма: {transaction.amount} {transaction.currency}')
        print(f'Статус: {transaction._transaction_status}')
        print(f'Риск: {transaction._risk_level}')
        print(f'Причина отказа: {transaction._failure_reason}')



def show_top_clients(bank: Bank):
    results = bank.get_clients_ranking(currency='USD')

    print(results[:3])


def show_transaction_statistics(results: list):
    total_amount = 0
    success_transactions = 0
    failed_transactions = 0

    for transaction in results:
        total_amount += transaction.amount

        if transaction._transaction_status == 'success':
            success_transactions += 1
        if transaction._transaction_status == 'failed':
            failed_transactions += 1

    statistics = {
        'total_transactions': len(results),
        'success_transactions': success_transactions,
        'failed_transactions': failed_transactions,
        'success_rate': success_transactions / len(results) if len(results) else 0,
        'failure_rate': failed_transactions / len(results) if len(results) else 0
        }

    print(statistics)


def show_total_amount(bank: Bank):
    total = bank.get_total_balance()
    print(f"Общий баланс банка: {total}")



if __name__ == '__main__':
    bank = initialize_bank()

    transactions = generate_transactions(bank)

    results, risk, log = simulate_transactions(bank, transactions)

    client_id = random.choice(list(bank.clients))

    print('\nСчета клиента:')
    show_client_accounts(bank, client_id)

    print('\nИстория клиента:')
    show_client_history(bank, client_id, results)

    print('\nПодозрительные операции:')
    show_risk_operation(bank, client_id, results)

    print('\nТоп-3 клиентов:')
    show_top_clients(bank)

    print('\nСтатистика транзакций:')
    show_transaction_statistics(results)

    print('\nОбщий баланс банка:')
    show_total_amount(bank)

    log.save_to_file()







    





        
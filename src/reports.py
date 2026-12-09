from models import Bank, RiskAnalyzer, Transaction
import matplotlib.pyplot as plt
import json
import csv



class ReportBuilder():
    def __init__(self, bank: Bank, risk_analyzer: RiskAnalyzer):
        self.bank = bank
        self.risk_analyzer = risk_analyzer


    def generate_client_report(self, client_id):
        client = self.bank._get_client(client_id)

        report = {
            'Как зовут клиента': client.full_name,
            'ID Клиента': client_id,
            'Кол-во счетов': len(client._accounts),
            'Балансы по валютам': self.bank.get_total_balance_of_client(client_id),
            'История транзакций': self.risk_analyzer.get_client_transaction_history(client_id, self.bank),
            'Кол-во успешных операций': len(self.risk_analyzer.get_client_succesful_operations(client_id, self.bank)),
            'Кол-во неуспешных операций': len(self.risk_analyzer.get_client_failed_operations(client_id, self.bank)),
            'Кол-во подозрительных операций': len(self.risk_analyzer.get_suspicious_transactions_of_client(client_id, self.bank)),
            }

        return report


    def generate_bank_report(self):
        report = {
            'Кол-во клиентов': len(self.bank.clients),
            'Кол-во счетов': len(self.bank.accounts),
            'Общий баланс по валютам': self.bank.get_total_balance(),
            'Топ 3 клиента': self.bank.get_clients_ranking(currency='USD')[:3],
            'Кол-во транзакций': len(self.risk_analyzer._transaction_history),
            '% Успешных операций': self.risk_analyzer.get_successful_operations_rate(self.bank) * 100,
            '% Неуспешных операций': self.risk_analyzer.get_failed_operations_rate(self.bank) * 100,
            }

        return report


    def generate_risk_report(self):
        report = {
            'Количество операций низкого риска': len(self.risk_analyzer.get_low_risk_operations()),
            'Количество операций среднего риска': len(self.risk_analyzer.get_medium_risk_operations()),
            'Количество операций высокого риска': len(self.risk_analyzer.get_high_risk_operations()),
            'Средний бал риска': self.risk_analyzer.get_average_risk_score(),
            'Подозрительные транзакции': self.risk_analyzer.get_risked_transactions(),
            }

        return report


    def create_pie_chart(self):
        low_risk = self.generate_risk_report()['Количество операций низкого риска']
        medium_risk = self.generate_risk_report()['Количество операций среднего риска']
        high_risk = self.generate_risk_report()['Количество операций высокого риска']

        data = [low_risk, medium_risk, high_risk]
        labels = ['Низкий риск', 'Средний риск', 'Высокий риск']

        if sum(data) == 0:
            print("Нет данных для построения графика.")
            return

        plt.figure(figsize=(8, 6))
        plt.pie(data, labels=labels, autopct='%1.1f%%')
        plt.title('Распределение рисков клиентов')

        return plt.gcf()

    def create_bar_chart(self):
        top3_clients = self.bank.get_clients_ranking(currency='USD')[:3]

        if not top3_clients:
            print("Нет данных для построения графика.")
            return

        plt.figure(figsize=(8, 6))
        plt.bar(range(len(top3_clients)), [client['balance'] for client in top3_clients], align='center')
        plt.xticks(range(len(top3_clients)), [client['full_name'] for client in top3_clients])
        plt.xlabel('Клиенты')
        plt.ylabel('Сумма')
        plt.title('Топ 3 клиента')

        return plt.gcf()


    def create_balance_chart(self, account_id):
        account = self.bank.get_account_by_id(account_id)

        balances = account._balance_history
        operations = range(len(balances))

        plt.figure(figsize=(8, 6))
        plt.plot(operations, balances, marker='o')
        plt.xlabel('Номер операции')
        plt.ylabel(f'Баланс ({account.currency})')
        plt.title('Движение баланса счета')
        plt.grid(True)

        return plt.gcf()


    def export_to_json(self, report, file):
        with open(file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=4)


    def export_to_csv(self, report, file):
        with open(file, 'w', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(report.keys())
            writer.writerow(report.values())


    def save_charts(self, account_id):
        charts = {
            'risk_chart.png': self.create_pie_chart(),
            'top_clients.png': self.create_bar_chart(),
            'balance_chart.png': self.create_balance_chart(account_id)
        }

        for filename, chart in charts.items():
            if chart is not None:
                chart.savefig(filename)
                plt.close(chart)



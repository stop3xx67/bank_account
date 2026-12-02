def validate_balance(balance):
    if type(balance) not in (int, float) or balance < 0:
        raise ValueError("Баланс должен быть числом не меньше 0") 

def validate_currency(currency):
    if type(currency) is not str or currency not in ['RUB', 'USD', 'EUR', 'KZT', 'CNY']:
        raise ValueError("Валюта должна быть одной из следующих: 'RUB', 'USD', 'EUR', 'KZT', 'CNY'")

def validate_owner_data(name, age):
    if type(name) is not str or not name.strip() or len(name) == 0:
        raise ValueError("Имя должно быть непустой строкой")
    if type(age) is not int or age < 18:
        raise ValueError("Возраст должен быть целым числом не меньше 18")

def validate_account_id(account_id):
    if account_id is not None and (type(account_id) is not str or len(account_id) != 10 or not account_id.isdigit()):
        raise ValueError("ID счета должен быть строкой из 10 цифр")

def validate_status(status):
    if type(status) is not str or status not in ['active', 'frozen', 'closed']:
        raise ValueError("Статус счета должен быть одним из следующих: 'active', 'frozen', 'closed'")

def generate_account_id():
    import random
    return ''.join(random.choices('0123456789', k=10))
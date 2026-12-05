def validate_balance(balance):
    import math
    if type(balance) not in (int, float) or balance < 0 :
        raise ValueError("Баланс должен быть числом не меньше 0") 
    if not math.isfinite(balance):
        raise ValueError("Баланс должен быть конечным числом")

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

def generate_account_id():
    import uuid
    uid = uuid.uuid4()
    return uid.hex[:10]

def generate_client_id():
    import random
    id = ""
    for _ in range(10):
        id += str(random.randint(1, 5))
        return id


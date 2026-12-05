import requests
def get_exchange_rate(base, target, amount):
    url = f"https://open.er-api.com/v6/latest/{base}"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    data = response.json()
    if data.get("result") != "success":
        return None
    rates = data.get("rates", {})
    if target not in rates:
        return None
    rate = rates[target]
    converted_amount = amount * rate
    return {
        "base": base,
        "target": target,
        "rate": rate,
        "converted_amount": converted_amount
    }
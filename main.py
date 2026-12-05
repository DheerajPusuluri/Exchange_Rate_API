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
try:
    base = input("Enter your currency (eg. USD): ").upper()
    target = input("Enter Output currency (eg. INR): ").upper()
    amount = float(input("Enter amount: "))
    if amount <= 0:
        print("Please enter an amount greater than zero.")
    else:
        result = get_exchange_rate(base, target, amount)
        if result:
            print("\n--- EXCHANGE RATE REPORT ---")
            print("From:", result["base"])
            print("To:", result["target"])
            print("Exchange Rate:", result["rate"])
            print("Converted Amount:",
                  round(result["converted_amount"], 2))
        else:
            print("Currency not found or API error.")
except ValueError:
    print("Please enter a valid number.")
except requests.exceptions.RequestException:
    print("Unable to connect to the API. Check your internet connection.")
print("\nRates provided by ExchangeRate-API")

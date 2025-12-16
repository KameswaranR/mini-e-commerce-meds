import requests
import json

URL = "https://www.walgreens.com/productapi/v1/products"

PARAMS = {
    "skuId": "sku301852",
}

def print_json(data, indent=0):
    spacing = "  " * indent

    if isinstance(data, dict):
        for key, value in data.items():
            print(f"{spacing}{key}:")
            print_json(value, indent + 1)

    elif isinstance(data, list):
        for index, item in enumerate(data):
            print(f"{spacing}[{index}]")
            print_json(item, indent + 1)

    else:
        print(f"{spacing}{data}")

response = requests.get(URL, params=PARAMS)
response.raise_for_status()

data = response.json()

print("\n===== FULL API RESPONSE =====\n")
print_json(data)

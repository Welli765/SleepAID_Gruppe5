import requests

url = "http://127.0.0.1:5000/api/seneste"
headers = {
    'Authorization' : 'Bearer cleartoken',
}

response = requests.get(url, headers=headers)

print(response.status_code) # 201
result_co2 = response.json()
print(result_co2)


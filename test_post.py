from app import app

client = app.test_client()

payload_card_min = {"transaction_id":"t1","timestamp":"2025-01-01T00:00:00Z","receiver_name":"R","receiver_id":"","method":"card","amount":57.98}
resp = client.post('/predict', json=payload_card_min)
print('status', resp.status_code, 'json:', resp.get_json())

payload_upi_min = {"transaction_id":"t2","timestamp":"2025-01-01T00:00:00Z","receiver_name":"R","receiver_id":"unknown@upi","method":"upi","amount":57.98}
resp2 = client.post('/predict', json=payload_upi_min)
print('status', resp2.status_code, 'json:', resp2.get_json())

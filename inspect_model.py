from model_utils import load_model, preprocess_single, MODEL_PATH
import pandas as pd

def show():
    m = load_model()
    print('Model type:', type(m))
    try:
        print('Classes:', m.classes_)
        print('Intercept:', m.intercept_)
        print('Coefs shape:', getattr(m, 'coef_', None).shape)
    except Exception as e:
        print('Could not read model internals:', e)

    cases = [
        {'amount': 10, 'method':'upi','merchant_risk':0.01,'transactions_24h':0,'location_distance':1,'time_delta':1440,'receiver_id':'a@u'},
        {'amount': 100, 'method':'card','merchant_risk':0.02,'transactions_24h':0,'location_distance':1,'time_delta':60,'user_age':30},
        {'amount': 50000, 'method':'card','merchant_risk':0.9,'transactions_24h':10,'location_distance':100,'time_delta':1,'user_age':25},
        # frontend-minimal: only amount and method (no merchant features)
        {'amount': 57.98, 'method':'card'},
        {'amount': 57.98, 'method':'upi','receiver_id':'unknown@upi'},
    ]
    for i,c in enumerate(cases,1):
        X = preprocess_single(c)
        prob = m.predict_proba(X)[0,1]
        pred = m.predict(X)[0]
        print(f'case{i}: payload={c}')
        print(f'  prob={prob:.6f} pred={pred}')

if __name__ == '__main__':
    show()

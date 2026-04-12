import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from config import MODEL_PATH

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
np.random.seed(42)

rows = []
for idx in range(800):
    hour = np.random.randint(7, 21)
    is_failed = np.random.choice([0, 1], p=[0.92, 0.08])
    is_login_attempt = 1
    is_out_of_hours = 0
    is_mobile = np.random.choice([0, 1], p=[0.7, 0.3])
    username_len = np.random.randint(4, 10)
    details_len = np.random.randint(10, 45)
    ip_last_octet = np.random.randint(2, 200)
    event_id_mod = idx % 256
    same_user_prev_incidents = np.random.choice([0, 1, 2], p=[0.85, 0.1, 0.05])
    label = 0
    rows.append([hour, is_failed, is_login_attempt, is_out_of_hours, is_mobile, username_len, details_len, ip_last_octet, event_id_mod, same_user_prev_incidents, label])

for idx in range(300):
    hour = np.random.choice([0, 1, 2, 3, 4, 23])
    is_failed = np.random.choice([0, 1], p=[0.15, 0.85])
    is_login_attempt = 1
    is_out_of_hours = 1
    is_mobile = np.random.choice([0, 1], p=[0.5, 0.5])
    username_len = np.random.randint(4, 10)
    details_len = np.random.randint(25, 95)
    ip_last_octet = np.random.randint(201, 254)
    event_id_mod = idx % 256
    same_user_prev_incidents = np.random.choice([1, 2, 3, 4], p=[0.25, 0.35, 0.25, 0.15])
    label = 1
    rows.append([hour, is_failed, is_login_attempt, is_out_of_hours, is_mobile, username_len, details_len, ip_last_octet, event_id_mod, same_user_prev_incidents, label])

columns = [
    'hour', 'is_failed', 'is_login_attempt', 'is_out_of_hours', 'is_mobile',
    'username_len', 'details_len', 'ip_last_octet', 'event_id_mod', 'same_user_prev_incidents', 'label'
]
df = pd.DataFrame(rows, columns=columns)
X = df.drop(columns=['label'])
y = df['label']

model = RandomForestClassifier(n_estimators=160, max_depth=9, random_state=42)
model.fit(X, y)
joblib.dump(model, MODEL_PATH)
print(f'Modelo entrenado y guardado en: {MODEL_PATH}')

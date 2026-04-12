import os

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from config import MODEL_PATH

os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
np.random.seed(42)

rows = []
for idx in range(900):
    hour = np.random.randint(7, 21)
    is_failed = np.random.choice([0, 1], p=[0.93, 0.07])
    is_login_attempt = 1
    is_out_of_hours = 0
    is_mobile = np.random.choice([0, 1], p=[0.7, 0.3])
    username_len = np.random.randint(4, 10)
    details_len = np.random.randint(10, 45)
    ip_last_octet = np.random.randint(2, 180)
    event_id_mod = idx % 256
    same_user_prev_incidents = np.random.choice([0, 1, 2], p=[0.84, 0.12, 0.04])
    known_user = np.random.choice([0, 1], p=[0.15, 0.85])
    known_device = np.random.choice([0, 1], p=[0.1, 0.9])
    known_ip = np.random.choice([0, 1], p=[0.15, 0.85])
    fails_same_context = np.random.choice([0, 1, 2], p=[0.8, 0.15, 0.05])
    fails_same_user = np.random.choice([0, 1, 2, 3], p=[0.7, 0.18, 0.09, 0.03])
    fails_user_device = np.random.choice([0, 1], p=[0.88, 0.12])
    fails_user_ip = np.random.choice([0, 1], p=[0.9, 0.1])
    ip_fail_total = np.random.choice([0, 1, 2], p=[0.82, 0.13, 0.05])
    ip_fail_users = np.random.choice([0, 1], p=[0.95, 0.05])
    label = 0
    rows.append([hour, is_failed, is_login_attempt, is_out_of_hours, is_mobile, username_len, details_len,
                 ip_last_octet, event_id_mod, same_user_prev_incidents, known_user, known_device, known_ip,
                 fails_same_context, fails_same_user, fails_user_device, fails_user_ip, ip_fail_total, ip_fail_users, label])

for idx in range(450):
    scenario = np.random.choice(['repeat_context', 'new_device_fail', 'unusual_ip', 'multiuser_ip', 'success_after_fails', 'offhours_success'])
    hour = np.random.choice([0, 1, 2, 3, 4, 23]) if scenario in ['offhours_success', 'unusual_ip'] else np.random.randint(0, 24)
    is_failed = 0 if scenario in ['success_after_fails', 'offhours_success'] else 1
    is_login_attempt = 1
    is_out_of_hours = 1 if hour < 6 or hour > 22 else 0
    is_mobile = np.random.choice([0, 1])
    username_len = np.random.randint(4, 10)
    details_len = np.random.randint(25, 95)
    ip_last_octet = np.random.randint(181, 254)
    event_id_mod = idx % 256
    same_user_prev_incidents = np.random.choice([1, 2, 3, 4], p=[0.15, 0.35, 0.3, 0.2])
    known_user = 1
    known_device = 0 if scenario == 'new_device_fail' else np.random.choice([0, 1], p=[0.3, 0.7])
    known_ip = 0 if scenario in ['unusual_ip', 'offhours_success'] else np.random.choice([0, 1], p=[0.25, 0.75])
    fails_same_context = np.random.randint(3, 7) if scenario in ['repeat_context', 'success_after_fails'] else np.random.randint(0, 3)
    fails_same_user = np.random.randint(4, 8) if scenario in ['new_device_fail', 'unusual_ip'] else np.random.randint(1, 4)
    fails_user_device = np.random.randint(1, 4) if scenario == 'new_device_fail' else np.random.randint(0, 2)
    fails_user_ip = np.random.randint(1, 4) if scenario == 'unusual_ip' else np.random.randint(0, 2)
    ip_fail_total = np.random.randint(5, 10) if scenario == 'multiuser_ip' else np.random.randint(1, 5)
    ip_fail_users = np.random.randint(3, 6) if scenario == 'multiuser_ip' else np.random.randint(0, 3)
    label = 1
    rows.append([hour, is_failed, is_login_attempt, is_out_of_hours, is_mobile, username_len, details_len,
                 ip_last_octet, event_id_mod, same_user_prev_incidents, known_user, known_device, known_ip,
                 fails_same_context, fails_same_user, fails_user_device, fails_user_ip, ip_fail_total, ip_fail_users, label])

columns = [
    'hour', 'is_failed', 'is_login_attempt', 'is_out_of_hours', 'is_mobile', 'username_len', 'details_len',
    'ip_last_octet', 'event_id_mod', 'same_user_prev_incidents', 'known_user', 'known_device', 'known_ip',
    'fails_same_context', 'fails_same_user', 'fails_user_device', 'fails_user_ip', 'ip_fail_total', 'ip_fail_users', 'label'
]
df = pd.DataFrame(rows, columns=columns)
X = df.drop(columns=['label'])
y = df['label']

model = RandomForestClassifier(n_estimators=220, max_depth=10, random_state=42)
model.fit(X, y)
joblib.dump(model, MODEL_PATH)
print(f'Modelo entrenado y guardado en: {MODEL_PATH}')

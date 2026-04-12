from config import (
    MODEL_HIGH_RISK_REPEAT_THRESHOLD,
    MULTIUSER_ATTACK_FAIL_THRESHOLD,
    MULTIUSER_ATTACK_USER_THRESHOLD,
    NEW_DEVICE_FAIL_THRESHOLD,
    NEW_DEVICE_SUCCESS_ALERT,
    OFFHOURS_SUCCESS_ALERT,
    REPEAT_FAIL_SAME_CONTEXT_THRESHOLD,
    REPEAT_FAIL_SAME_USER_THRESHOLD,
    SUCCESS_AFTER_FAILS_THRESHOLD,
    UNUSUAL_IP_FAIL_THRESHOLD,
    UNUSUAL_IP_SUCCESS_ALERT,
)


class NotificationPolicy:
    def __init__(self, behavior_repository):
        self.behavior = behavior_repository

    def evaluate(self, row: dict, model_result: dict) -> dict:
        ts = row.get('timestamp')
        username = str(row.get('username') or 'unknown')
        ip = str(row.get('ip') or 'unknown')
        device = str(row.get('device') or 'unknown')
        status = str(row.get('status') or '').lower()
        hour = getattr(ts, 'hour', None)
        is_offhours = hour is not None and (hour < 6 or hour > 22)

        baseline = self.behavior.get_user_baseline(username)
        known_user = baseline['known_user']
        known_device = self.behavior.is_known_device(username, device)
        known_ip = self.behavior.is_known_ip(username, ip)
        fails_same_context = self.behavior.count_failures_same_context(username, ip, device, ts)
        fails_same_user = self.behavior.count_failures_same_user(username, ts)
        fails_user_device = self.behavior.count_failures_user_device(username, device, ts)
        fails_user_ip = self.behavior.count_failures_user_ip(username, ip, ts)
        ip_fail_total = self.behavior.count_failures_from_ip(ip, ts)
        ip_fail_users = self.behavior.count_distinct_users_failed_from_ip(ip, ts)
        recent_high_risk_incidents = self.behavior.count_recent_incidents_for_user(username, ts, risk='ALTO')

        anomaly_type = 'normal'
        policy_risk = model_result.get('risk', 'BAJO')
        notify = False
        reasons = []
        recommendation = model_result.get('recommendation', 'Sin acción')

        if status == 'failed':
            if fails_same_context >= REPEAT_FAIL_SAME_CONTEXT_THRESHOLD:
                anomaly_type = 'repeated_failed_same_context'
                policy_risk = 'ALTO'
                notify = True
                reasons.append(f'{fails_same_context} fallos repetidos para el mismo usuario/IP/dispositivo')
                recommendation = 'Bloquear temporalmente el origen y revisar credenciales.'
            elif fails_same_user >= REPEAT_FAIL_SAME_USER_THRESHOLD:
                anomaly_type = 'repeated_failed_same_user'
                policy_risk = 'ALTO'
                notify = True
                reasons.append(f'{fails_same_user} fallos del mismo usuario en la ventana de tiempo')
                recommendation = 'Solicitar segundo factor o bloqueo temporal de la cuenta.'
            elif known_user and not known_device and fails_user_device >= NEW_DEVICE_FAIL_THRESHOLD:
                anomaly_type = 'failed_on_new_device'
                policy_risk = 'ALTO'
                notify = True
                reasons.append('fallo en un dispositivo no reconocido para un usuario conocido')
                recommendation = 'Verificar el nuevo dispositivo antes de permitir acceso.'
            elif known_user and not known_ip and fails_user_ip >= UNUSUAL_IP_FAIL_THRESHOLD:
                anomaly_type = 'failed_from_unusual_ip'
                policy_risk = 'ALTO'
                notify = True
                reasons.append('fallo desde una IP no habitual del usuario')
                recommendation = 'Validar origen, reputación de IP y ubicación del acceso.'
            elif ip_fail_users >= MULTIUSER_ATTACK_USER_THRESHOLD and ip_fail_total >= MULTIUSER_ATTACK_FAIL_THRESHOLD:
                anomaly_type = 'multiuser_attack_from_ip'
                policy_risk = 'ALTO'
                notify = True
                reasons.append(f'la misma IP generó {ip_fail_total} fallos sobre {ip_fail_users} usuarios')
                recommendation = 'Bloquear la IP en perímetro y revisar si es ataque automatizado.'
            else:
                reasons.append('fallo aislado o de bajo contexto; se almacena pero no se notifica')
        else:
            if fails_same_context >= SUCCESS_AFTER_FAILS_THRESHOLD:
                anomaly_type = 'success_after_multiple_failures'
                policy_risk = 'ALTO'
                notify = True
                reasons.append(f'éxito después de {fails_same_context} fallos previos en el mismo contexto')
                recommendation = 'Revisar si el acceso exitoso fue legítimo y rotar credenciales si aplica.'
            elif known_user and not known_ip and is_offhours and OFFHOURS_SUCCESS_ALERT:
                anomaly_type = 'success_offhours_unusual_ip'
                policy_risk = 'ALTO'
                notify = True
                reasons.append('inicio de sesión exitoso fuera de horario desde IP no habitual')
                recommendation = 'Solicitar validación adicional y revisar origen del acceso.'
            elif known_user and not known_ip and UNUSUAL_IP_SUCCESS_ALERT and model_result.get('risk') == 'ALTO':
                anomaly_type = 'success_from_unusual_ip'
                policy_risk = 'MEDIO'
                notify = True
                reasons.append('inicio exitoso desde IP no habitual con alta sospecha del motor')
                recommendation = 'Marcar el acceso para revisión y comparar contra histórico reciente.'
            elif known_user and not known_device and NEW_DEVICE_SUCCESS_ALERT and is_offhours:
                anomaly_type = 'success_from_new_device_offhours'
                policy_risk = 'MEDIO'
                notify = True
                reasons.append('inicio exitoso desde dispositivo nuevo fuera de horario')
                recommendation = 'Registrar dispositivo como pendiente de verificación.'
            elif model_result.get('risk') == 'ALTO' and recent_high_risk_incidents >= MODEL_HIGH_RISK_REPEAT_THRESHOLD:
                anomaly_type = 'model_high_risk_repeated'
                policy_risk = 'MEDIO'
                notify = True
                reasons.append('el motor ya venía marcando patrones de alto riesgo para este usuario')
            else:
                reasons.append('evento exitoso o neutro sin evidencia suficiente para notificar')

        if notify and self.behavior.was_alert_sent_recently(username, ip, anomaly_type, ts):
            notify = False
            reasons.append('alerta suprimida por cooldown para evitar duplicados')

        if model_result.get('risk') == 'ALTO' and policy_risk == 'BAJO':
            policy_risk = 'MEDIO'

        return {
            'should_notify': notify,
            'policy_risk': policy_risk,
            'anomaly_type': anomaly_type,
            'policy_reason': '; '.join(reasons),
            'known_user': known_user,
            'known_device': known_device,
            'known_ip': known_ip,
            'counters': {
                'fails_same_context': fails_same_context,
                'fails_same_user': fails_same_user,
                'fails_user_device': fails_user_device,
                'fails_user_ip': fails_user_ip,
                'ip_fail_total': ip_fail_total,
                'ip_fail_users': ip_fail_users,
                'recent_high_risk_incidents': recent_high_risk_incidents,
            },
            'recommendation': recommendation,
        }

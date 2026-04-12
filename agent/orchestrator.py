from config import AUTO_RETRAIN, ENGINE, RETRAIN_EVERY_N_EVENTS
from agent.action import ActionAgent
from agent.alert_repository import AlertRepository
from agent.backup_exporter import export_cloud_backup
from agent.behavior_repository import BehaviorRepository
from agent.event_repository import EventRepository
from agent.features import FeatureBuilder
from agent.learning import LearningAgent
from agent.memory import MemoryAgent
from agent.notification_policy import NotificationPolicy
from agent.reasoning_gemini import GeminiReasoner
from agent.reasoning_llama import LlamaCompatibleReasoner
from agent.reasoning_rf import RandomForestReasoner


class AgentOrchestrator:
    def __init__(self):
        self.memory = MemoryAgent()
        self.events = EventRepository()
        self.alerts = AlertRepository()
        self.behavior = BehaviorRepository()
        self.feature_builder = FeatureBuilder()
        self.action = ActionAgent()
        self.learning_agent = LearningAgent(self.memory)
        self.policy = NotificationPolicy(self.behavior)
        self.processed_count = 0

        if ENGINE == 'randomforest':
            self.reasoner = RandomForestReasoner()
        elif ENGINE == 'gemini':
            self.reasoner = GeminiReasoner()
        elif ENGINE == 'llama_compatible':
            self.reasoner = LlamaCompatibleReasoner()
        else:
            raise ValueError('ENGINE inválido. Use randomforest, gemini o llama_compatible.')

    def process_events(self, new_df):
        if new_df.empty:
            return

        feature_df = self.feature_builder.build_features(new_df, self.behavior, self.memory)

        for idx, row in new_df.iterrows():
            row_dict = row.to_dict()
            self.events.save_event(row_dict)

            if ENGINE == 'randomforest':
                features_row = feature_df.loc[idx].tolist()
                model_result = self.reasoner.analyze(row_dict, features_row)
            else:
                model_result = self.reasoner.analyze(row_dict)

            policy_result = self.policy.evaluate(row_dict, model_result)
            final_result = dict(model_result)
            final_result.update({
                'is_alert': policy_result['should_notify'],
                'risk': policy_result['policy_risk'] if policy_result['policy_risk'] else model_result.get('risk'),
                'anomaly_type': policy_result['anomaly_type'],
                'policy_reason': policy_result['policy_reason'],
                'policy_counters': policy_result['counters'],
                'known_user': policy_result['known_user'],
                'known_device': policy_result['known_device'],
                'known_ip': policy_result['known_ip'],
                'recommendation': policy_result['recommendation'] or model_result.get('recommendation'),
            })

            self.memory.save_incident(row_dict, final_result)
            self.memory.save_training_record(row_dict, final_result)

            print(
                f"[{row_dict.get('timestamp')}] CloudID={row_dict.get('id')} Usuario={row_dict.get('username')} "
                f"Tipo={final_result.get('anomaly_type')} Riesgo={final_result.get('risk')} Notifica={final_result.get('is_alert')}"
            )

            if final_result.get('is_alert'):
                message = self.action.build_message(row_dict, final_result)
                self.alerts.save_alert(
                    source_event_id=int(row_dict.get('id')) if row_dict.get('id') is not None else None,
                    timestamp=str(row_dict.get('timestamp')),
                    username=row_dict.get('username'),
                    ip=row_dict.get('ip'),
                    risk=final_result.get('risk'),
                    message=final_result.get('policy_reason') or final_result.get('reason'),
                    anomaly_type=final_result.get('anomaly_type'),
                )
                self.action.send_telegram(message)

            self.processed_count += 1
            if self.processed_count % 25 == 0:
                export_cloud_backup(limit=5000)

            if AUTO_RETRAIN and ENGINE == 'randomforest' and self.processed_count % RETRAIN_EVERY_N_EVENTS == 0:
                _, msg = self.learning_agent.retrain_model()
                print(msg)

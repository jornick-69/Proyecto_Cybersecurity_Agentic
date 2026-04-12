from config import AUTO_RETRAIN, ENGINE, RETRAIN_EVERY_N_EVENTS
from agent.action import ActionAgent
from agent.alert_repository import AlertRepository
from agent.backup_exporter import export_cloud_backup
from agent.event_repository import EventRepository
from agent.features import FeatureBuilder
from agent.learning import LearningAgent
from agent.memory import MemoryAgent
from agent.reasoning_gemini import GeminiReasoner
from agent.reasoning_llama import LlamaCompatibleReasoner
from agent.reasoning_rf import RandomForestReasoner


class AgentOrchestrator:
    def __init__(self):
        self.memory = MemoryAgent()
        self.events = EventRepository()
        self.alerts = AlertRepository()
        self.feature_builder = FeatureBuilder()
        self.action = ActionAgent()
        self.learning_agent = LearningAgent(self.memory)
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

        feature_df = self.feature_builder.build_features(new_df, self.memory)

        for idx, row in new_df.iterrows():
            row_dict = row.to_dict()
            self.events.save_event(row_dict)

            if ENGINE == 'randomforest':
                features_row = feature_df.loc[idx].tolist()
                result = self.reasoner.analyze(row_dict, features_row)
            else:
                result = self.reasoner.analyze(row_dict)

            self.memory.save_incident(row_dict, result)
            self.memory.save_training_record(row_dict, label=1 if result.get('is_alert') else 0)

            print(
                f"[{row_dict.get('timestamp')}] CloudID={row_dict.get('id')} "
                f"Usuario={row_dict.get('username')} Riesgo={result.get('risk')} Alerta={result.get('is_alert')}"
            )

            if result.get('is_alert'):
                message = self.action.build_message(row_dict, result)
                self.alerts.save_alert(
                    source_event_id=int(row_dict.get('id')) if row_dict.get('id') is not None else None,
                    timestamp=str(row_dict.get('timestamp')),
                    username=row_dict.get('username'),
                    ip=row_dict.get('ip'),
                    risk=result.get('risk'),
                    message=result.get('reason'),
                )
                self.action.send_telegram(message)

            self.processed_count += 1
            if self.processed_count % 25 == 0:
                export_cloud_backup(limit=5000)

            if AUTO_RETRAIN and ENGINE == 'randomforest' and self.processed_count % RETRAIN_EVERY_N_EVENTS == 0:
                _, msg = self.learning_agent.retrain_model()
                print(msg)

import time

from agent.cloud_db import test_connection
from agent.orchestrator import AgentOrchestrator
from agent.perception import CloudPerceptionAgent
from config import POLL_SECONDS


def main():
    print('Conectando a PostgreSQL en la nube...')
    test_connection()
    print('Iniciando agente de monitoreo en tiempo real...')
    perception = CloudPerceptionAgent()
    orchestrator = AgentOrchestrator()

    while True:
        try:
            new_events = perception.read_new_events()
            if not new_events.empty:
                orchestrator.process_events(new_events)
            time.sleep(POLL_SECONDS)
        except KeyboardInterrupt:
            print('Agente detenido manualmente.')
            break
        except Exception as exc:
            print(f'Error en el monitoreo: {exc}')
            time.sleep(POLL_SECONDS)


if __name__ == '__main__':
    main()

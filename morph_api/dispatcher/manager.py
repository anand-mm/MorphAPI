from morph_api.dispatcher.code_strategy import CustomCodeStrategy
from .sql_strategy import SQLStrategy
# from .http_strategy import HTTPStrategy # Assume this exists

class ActionDispatcher:
    """
    Decides which strategy to use based on the YAML 'action' key.
    """
    def __init__(self):
        self._strategies = {
            "database_query": SQLStrategy(),
            "custom_code": CustomCodeStrategy()
            # "http_request": HTTPStrategy(),
            # Add more easily here: "kafka_publish": KafkaStrategy()
        }

    def get_strategy(self, action_type: str):
        strategy = self._strategies.get(action_type)
        if not strategy:
            raise ValueError(f"❌ No strategy found for action: {action_type}")
        return strategy

# Singleton instance
dispatcher = ActionDispatcher()
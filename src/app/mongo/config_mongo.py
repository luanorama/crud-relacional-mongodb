"""Configuração do cliente MongoDB por variáveis de ambiente."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class ConfigMongo:
    uri: str = ""
    database: str = "universidade_mongo"
    max_pool: int = 20
    server_selection_ms: int = 5000
    max_time_ms: int = 5000
    modo_integridade: str = "touch"
    plano_path: str = "evidencias/plano_mapeamento.json"

    @classmethod
    def do_ambiente(cls) -> "ConfigMongo":
        config = cls(
            uri=os.getenv("MONGO_URI", ""),
            database=os.getenv("MONGO_DB", "universidade_mongo"),
            max_pool=int(os.getenv("MONGO_MAX_POOL", "20")),
            server_selection_ms=int(os.getenv("MONGO_SERVER_SELECTION_MS", "5000")),
            max_time_ms=int(os.getenv("MONGO_MAX_TIME_MS", "5000")),
            modo_integridade=os.getenv("INTEGRIDADE_MODO", "touch"),
            plano_path=os.getenv("MONGO_PLAN_PATH", "evidencias/plano_mapeamento.json"),
        )
        if config.max_pool < 1 or config.server_selection_ms < 1 or config.max_time_ms < 1:
            raise RuntimeError("Configuração numérica do MongoDB inválida")
        if config.modo_integridade not in {"touch", "check"}:
            raise RuntimeError("INTEGRIDADE_MODO deve ser touch ou check")
        return config


mongo_settings = ConfigMongo.do_ambiente()

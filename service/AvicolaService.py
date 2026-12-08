from collections.abc import Sequence
from helpers.logger import logger
from models.Avicola import Avicola
from repository.AvicolaRepository import AvicolaRepository


class AvicolaService:
    def __init__(self) -> None:
        self.avicolaRepository = AvicolaRepository()

    def getAll(self, filtros: dict[str, str] | None = None) -> Sequence[Avicola]:
        avicolas = self.avicolaRepository.getAll(filtros)
        logger.info(f"Retornando {len(avicolas)} avícolas")
        return avicolas

    def getByIdAvicola(self, id: int) -> Avicola | None:
        avicola = self.avicolaRepository.getByIdAvicola(id)
        logger.info("Lendo informações do resultado da consulta ao banco")
        return avicola

    def create(self, data: dict) -> Avicola:
        avicola = self.avicolaRepository.insert(
            data["nome"], data["tipo"], data["capacidade"]
        )
        logger.info(f"Avícola criada com id: {avicola.id}")
        return avicola

    def update(self, id: int, data: dict) -> Avicola | None:
        avicola = self.avicolaRepository.update(
            id, data["nome"], data["tipo"], data["capacidade"]
        )
        if avicola is None:
            return None
        logger.info(f"Avícola {id} atualizada")
        return avicola

    def delete(self, id: int) -> bool:
        removido = self.avicolaRepository.delete(id)
        logger.info(f"Avícola {id} removida: {removido}")
        return removido
import json
from flask import request, jsonify
from flask_restful import Resource, marshal
from marshmallow import ValidationError
from models.Avicola import AvicolaSchema, avicola_fields
from service.AvicolaService import AvicolaService
from helpers.cache import get_redis, invalidate_pattern
from helpers.logger import logger

CAMPOS_FILTRO = {"nome", "tipo"}
CACHE_TTL_SECONDS = 300


def _chave_lista_avicolas(filtros: dict[str, str]) -> str:
    if not filtros:
        return "avicola:list:all"
    partes = [f"{k}={filtros[k]}" for k in sorted(filtros.keys())]
    return "avicola:list:" + "&".join(partes)


def _chave_avicola_id(avicola_id: int) -> str:
    return f"avicola:item:{avicola_id}"


class AvicolasController(Resource):
    def get(self):
        logger.info("Listando todas as avícolas")
        filtros = {
            k: v for k, v in request.args.items() if k in CAMPOS_FILTRO and v
        }
        cache_key = _chave_lista_avicolas(filtros)
        cache = get_redis()

        if cache:
            cached = cache.get(cache_key)
            if cached:
                logger.info(f"Cache HIT para {cache_key}")
                return json.loads(cached), 200

        logger.info(f"Cache MISS para {cache_key}")
        avicolas = AvicolaService().getAll(filtros)
        resultado = marshal(avicolas, avicola_fields)

        if cache:
            cache.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(resultado))

        return resultado, 200

    def post(self):
        try:
            data = AvicolaSchema().load(request.get_json())
            if not isinstance(data, dict):
                return {"mensagem": "Payload inválido"}, 400
            avicola = AvicolaService().create(data)
            invalidate_pattern("avicola:list:*")
            return marshal(avicola, avicola_fields), 201
        except ValidationError as err:
            return jsonify(err.messages), 400


class AvicolaController(Resource):
    def get(self, avicola_id: int):
        logger.info(f"Buscando avícola pelo id: {avicola_id}")
        cache_key = _chave_avicola_id(avicola_id)
        cache = get_redis()

        if cache:
            cached = cache.get(cache_key)
            if cached:
                logger.info(f"Cache HIT para {cache_key}")
                return json.loads(cached), 200

        logger.info(f"Cache MISS para {cache_key}")
        avicola = AvicolaService().getByIdAvicola(avicola_id)
        if avicola is None:
            return {"mensagem": "Avícola não encontrada"}, 404

        resultado = marshal(avicola, avicola_fields)
        if cache:
            cache.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(resultado))

        return resultado, 200

    def put(self, avicola_id: int):
        try:
            data = AvicolaSchema().load(request.get_json())
            if not isinstance(data, dict):
                return {"mensagem": "Payload inválido"}, 400
            avicola = AvicolaService().update(avicola_id, data)
            if avicola is None:
                return {"mensagem": "Avícola não encontrada"}, 404
            invalidate_pattern("avicola:list:*")
            invalidate_pattern(_chave_avicola_id(avicola_id))
            return marshal(avicola, avicola_fields), 200
        except ValidationError as err:
            return jsonify(err.messages), 400

    def delete(self, avicola_id: int):
        logger.info(f"Removendo avícola id: {avicola_id}")
        removido = AvicolaService().delete(avicola_id)
        if not removido:
            return {"mensagem": "Avícola não encontrada"}, 404
        invalidate_pattern("avicola:list:*")
        invalidate_pattern(_chave_avicola_id(avicola_id))
        return {"mensagem": "Avícola removida com sucesso!"}, 200
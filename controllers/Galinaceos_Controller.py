import json
from flask import request
from flask_restful import Resource, marshal
from models.Galinaceos import galinaceo_fields
from service.GalinaceosService import GalinaceosService
from helpers.cache import get_redis
from helpers.logger import logger

CAMPOS_FILTRO = {"sist_cria", "niv_terr", "cod_terr", "nom_terr", "cl_gal"}
CACHE_TTL_SECONDS = 300  # 5 minutos


def _montar_chave_cache(filtros: dict[str, str]) -> str:
    if not filtros:
        return "galinaceos:all"
    partes = [f"{k}={filtros[k]}" for k in sorted(filtros.keys())]
    return "galinaceos:" + "&".join(partes)


class GalinaceosController(Resource):
    def get(self):
        filtros = {
            k: v for k, v in request.args.items() if k in CAMPOS_FILTRO and v
        }
        cache_key = _montar_chave_cache(filtros)
        cache = get_redis()

        if cache:
            dados_cacheados = cache.get(cache_key)
            if dados_cacheados:
                logger.info(f"Cache HIT para {cache_key}")
                return json.loads(dados_cacheados), 200

        logger.info(f"Cache MISS para {cache_key} - consultando PostgreSQL")
        registros = GalinaceosService().getAll(filtros)
        resultado = marshal(registros, galinaceo_fields)

        if cache:
            cache.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(resultado))

        return resultado, 200
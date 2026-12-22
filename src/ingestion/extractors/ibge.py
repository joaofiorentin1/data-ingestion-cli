"""
IBGE Population Extractor
Uses IBGE open API to fetch Brazilian municipality population data.
API docs: https://servicodados.ibge.gov.br/api/docs
"""
import httpx

from ingestion.extractors.base import BaseExtractor
from ingestion.models.schemas import IBGEPopulation

IBGE_BASE_URL = "https://servicodados.ibge.gov.br/api/v1"


class IBGEExtractor(BaseExtractor):
    source_name = "ibge"

    def __init__(self, timeout: int = 30):
        self._timeout = timeout

    def extract(self, state_code: str = "SC", **kwargs) -> list[IBGEPopulation]:
        """Fetches population data for all municipalities in a state."""
        with httpx.Client(timeout=self._timeout) as client:
            muni_response = client.get(
                f"{IBGE_BASE_URL}/localidades/estados/{state_code}/municipios"
            )
            muni_response.raise_for_status()
            municipalities = muni_response.json()

        ids = "|".join(str(m["id"]) for m in municipalities[:50])

        with httpx.Client(timeout=self._timeout) as client:
            pop_response = client.get(
                f"{IBGE_BASE_URL}/pesquisas/indicadores/29171/resultados/{ids}"
            )
            pop_response.raise_for_status()
            pop_data = pop_response.json()

        muni_map = {str(m["id"]): m for m in municipalities}
        records = []

        for item in pop_data:
            muni_id = item.get("localidade", {}).get("id")
            if not muni_id:
                continue

            results = item.get("res", [])
            if not results:
                continue

            latest = max(results, key=lambda r: r.get("periodo", "0"))
            muni_info = muni_map.get(str(muni_id), {})

            try:
                records.append(
                    IBGEPopulation(
                        municipality_id=str(muni_id),
                        municipality_name=muni_info.get("nome", "Unknown"),
                        state_code=state_code.upper(),
                        population=int(latest["res"]),
                        year=int(latest["periodo"]),
                    )
                )
            except (KeyError, ValueError):
                continue

        return records

"""Sales reporting controller applying business discount tier rules."""

from __future__ import annotations

from config.constants import DISCOUNT_TIERS
from models.relatorio_model import RelatorioModel
from utils.responses import success_response


def _calcular_desconto(faturamento: float) -> float:
    for min_revenue, rate in DISCOUNT_TIERS:
        if faturamento > min_revenue:
            return faturamento * rate
    return 0.0


def relatorio_vendas():
    metricas = RelatorioModel.obter_metricas_vendas()
    total_pedidos = metricas["total_pedidos"]
    faturamento = metricas["faturamento"]
    desconto = _calcular_desconto(faturamento)
    ticket_medio = round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0

    relatorio = {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": metricas["pedidos_pendentes"],
        "pedidos_aprovados": metricas["pedidos_aprovados"],
        "pedidos_cancelados": metricas["pedidos_cancelados"],
        "ticket_medio": ticket_medio,
    }
    return success_response(dados=relatorio, status_code=200)

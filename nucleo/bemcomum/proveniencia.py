"""Proveniência de evidências (ADR-0002): URL, data de coleta e SHA-256 do conteúdo."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, asdict
from datetime import datetime, timezone


@dataclass(frozen=True)
class Evidencia:
    fonte: str
    url: str
    coletado_em: str  # ISO 8601, UTC
    sha256: str

    @classmethod
    def de_conteudo(cls, fonte: str, url: str, conteudo: bytes, coletado_em: datetime | None = None) -> "Evidencia":
        instante = (coletado_em or datetime.now(timezone.utc)).astimezone(timezone.utc)
        return cls(
            fonte=fonte,
            url=url,
            coletado_em=instante.isoformat(timespec="seconds"),
            sha256=hashlib.sha256(conteudo).hexdigest(),
        )

    def confere(self, conteudo: bytes) -> bool:
        """True se o conteúdo é o mesmo que foi registrado na coleta."""
        return hashlib.sha256(conteudo).hexdigest() == self.sha256

    def para_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def de_dict(cls, d: dict) -> "Evidencia":
        return cls(fonte=d["fonte"], url=d["url"], coletado_em=d["coletado_em"], sha256=d["sha256"])

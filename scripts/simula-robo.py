#!/usr/bin/env python3
"""simula-robo.py -- simulação de robô diferencial com limites e telemetria (C7).

O §17 diz: robótica por simulação primeiro, telemetria e limites, hardware real opcional com controles
físicos de segurança — e **sem hardware, NOT_TESTED**. Este script cobre a parte que pode ser provada
aqui: cinemática, limite de velocidade, parada de emergência por obstáculo e telemetria.

O que ele se recusa a fazer: dizer que o robô físico existe. O laudo sai com `hardware: "NOT_TESTED"`.

Modelo diferencial (roda diferencial, integração de Euler):
    x'     = x + v*cos(theta)*dt
    y'     = y + v*sin(theta)*dt
    theta' = theta + omega*dt

Limites não são sugestão: comando acima do teto é **truncado e registrado** como limitado; obstáculo
dentro do raio de segurança força v=0 e marca `parada_de_emergencia`.

Uso:
    python scripts/simula-robo.py --passos 10 --v 0.5 --omega 0.2 [--json]
    python scripts/simula-robo.py --autoteste
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIMITES = {"v_max": 1.0, "omega_max": 1.5, "dt": 0.1, "raio_seguranca_m": 0.30}


class Robo:
    def __init__(self, limites: dict | None = None):
        self.lim = {**LIMITES, **(limites or {})}
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0
        self.telemetria: list[dict] = []
        self.paradas = 0
        self.limitados = 0

    def passo(self, v: float, omega: float, obstaculo_m: float | None = None) -> dict:
        evento = {"t": len(self.telemetria), "pedido": {"v": v, "omega": omega}, "limitado": False,
                  "parada_de_emergencia": False}
        if obstaculo_m is not None and obstaculo_m <= self.lim["raio_seguranca_m"]:
            v, omega = 0.0, 0.0
            evento["parada_de_emergencia"] = True
            self.paradas += 1
        else:
            if abs(v) > self.lim["v_max"]:
                v = math.copysign(self.lim["v_max"], v)
                evento["limitado"] = True
            if abs(omega) > self.lim["omega_max"]:
                omega = math.copysign(self.lim["omega_max"], omega)
                evento["limitado"] = True
            if evento["limitado"]:
                self.limitados += 1

        dt = self.lim["dt"]
        self.x += v * math.cos(self.theta) * dt
        self.y += v * math.sin(self.theta) * dt
        self.theta = (self.theta + omega * dt) % (2 * math.pi)

        evento.update({"aplicado": {"v": v, "omega": omega},
                       "pose": {"x": round(self.x, 4), "y": round(self.y, 4), "theta": round(self.theta, 4)}})
        self.telemetria.append(evento)
        return evento

    def laudo(self) -> dict:
        return {"hardware": "NOT_TESTED",
                "motivo_hardware": "nenhum robô físico disponível; §17 permite simulação primeiro",
                "limites": self.lim, "passos": len(self.telemetria),
                "pose_final": {"x": round(self.x, 4), "y": round(self.y, 4), "theta": round(self.theta, 4)},
                "comandos_limitados": self.limitados, "paradas_de_emergencia": self.paradas,
                "telemetria": self.telemetria}


def autoteste() -> int:
    # 1) reta: 10 passos de 0,1 s a 0,5 m/s = 0,5 m em x
    r = Robo()
    for _ in range(10):
        r.passo(0.5, 0.0)
    if abs(r.x - 0.5) > 1e-6 or abs(r.y) > 1e-9:
        print(f"FALHA: reta esperada x=0,5, obtido x={r.x:.4f} y={r.y:.4f}")
        return 1

    # 2) rotação pedida acima do teto: o limite manda, e o evento tem de dizer isso.
    # pi/2 = 1,5708 rad/s > omega_max 1,5 — o teste antigo esperava 90° e o limitador estava certo.
    r2 = Robo({"dt": 0.1})
    eventos = [r2.passo(0.0, math.pi / 2) for _ in range(10)]
    esperado = LIMITES["omega_max"]  # 1,5 rad em 1 s
    if abs((r2.theta % (2 * math.pi)) - esperado) > 1e-6:
        print(f"FALHA: rotação esperada {math.degrees(esperado):.2f}°, obtido {math.degrees(r2.theta):.2f}°")
        return 1
    if not all(e["limitado"] for e in eventos):
        print("FALHA: rotação truncada não foi marcada como limitada")
        return 1

    # 3) comando acima do limite é truncado e registrado
    r3 = Robo()
    ev = r3.passo(9.0, 0.0)
    if not ev["limitado"] or abs(ev["aplicado"]["v"]) > LIMITES["v_max"] + 1e-9:
        print(f"FALHA: comando acima do teto não foi limitado: {ev['aplicado']}")
        return 1

    # 4) obstáculo dentro do raio de segurança força parada
    r4 = Robo()
    ev4 = r4.passo(1.0, 0.5, obstaculo_m=0.1)
    if not ev4["parada_de_emergencia"] or ev4["aplicado"]["v"] != 0:
        print(f"FALHA: parada de emergência não aplicada: {ev4}")
        return 1

    # 5) obstáculo fora do raio não interfere
    r5 = Robo()
    ev5 = r5.passo(0.5, 0.0, obstaculo_m=0.9)
    if ev5["parada_de_emergencia"] or ev5["aplicado"]["v"] != 0.5:
        print(f"FALHA: obstáculo distante interferiu: {ev5}")
        return 1

    # 6) laudo nunca declara hardware testado
    if r5.laudo()["hardware"] != "NOT_TESTED":
        print("FALHA: simulação declarou hardware testado")
        return 1
    print("OK: autoteste — reta, rotação, truncamento, parada de emergência, obstáculo distante e hardware NOT_TESTED")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="simulação de robô diferencial com limites")
    ap.add_argument("--passos", type=int, default=10)
    ap.add_argument("--v", type=float, default=0.5)
    ap.add_argument("--omega", type=float, default=0.0)
    ap.add_argument("--obstaculo", type=float)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--autoteste", action="store_true")
    args = ap.parse_args(argv)

    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    if args.autoteste:
        return autoteste()

    r = Robo()
    for _ in range(max(1, args.passos)):
        r.passo(args.v, args.omega, args.obstaculo)
    laudo = r.laudo()
    if args.json:
        print(json.dumps(laudo, indent=2, ensure_ascii=False))
    else:
        p = laudo["pose_final"]
        print(f"pose final: x={p['x']} y={p['y']} theta={math.degrees(p['theta']):.1f}°")
        print(f"limitados={laudo['comandos_limitados']} paradas={laudo['paradas_de_emergencia']} hardware={laudo['hardware']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""
Created on Fri Oct 24 15:46:03 2025

@author: David
"""

# -*- coding: utf-8 -*-
"""
Created on Fri Oct 24 15:03:22 2025

@author: David
"""
#!/usr/bin/env python3
import os, time, random, requests

# ===== Parámetros físicos / de simulación =====
P_WATTS = float(os.getenv("P_WATTS", "3000"))      # Potencia fija (W)
V_NOM = 120.0                                       # Voltaje nominal (V)
V_TOL = 7.0                                         # Tolerancia ±7 V -> [113, 127]

# ===== Parámetros de envío / entorno =====
host    = os.getenv("INFLUX_HOST", "http://207.246.64.14:8086")
token   = os.getenv("INFLUX_TOKEN", "supersecrettoken1234567890")
org     = os.getenv("INFLUX_ORG", "iot-org")
bucket  = os.getenv("INFLUX_BUCKET", "telemetry")
interval = int(os.getenv("INTERVAL", "60"))        # segundos (default 15 min)
region  = os.getenv("REGION", "sv-west")
meter_id = os.getenv("METER_ID", "meter-002")

# ===== Endpoints / Headers =====
write_url = f"{host}/api/v2/write?org={org}&bucket={bucket}&precision=s"
headers   = {"Authorization": f"Token {token}",
             "Content-Type": "text/plain; charset=utf-8"}

# ===== Estado de energía acumulada =====
energy_kwh = 0.0
P_kW = P_WATTS / 1000.0

print(f"[sim] Enviando a {host} cada {interval}s | P_fija={P_WATTS}W | "
      f"Voltaje en [{V_NOM - V_TOL}, {V_NOM + V_TOL}] V | meter_id={meter_id} region={region}")

while True:
    # 1) Voltaje aleatorio uniforme dentro de ±7 V del nominal
    voltage = round(random.uniform(V_NOM - V_TOL, V_NOM + V_TOL), 2)

    # 2) Corriente derivada de P=V*I (potencia fija)
    current = round(P_WATTS / voltage, 2)

    # 3) Energía acumulada (kWh)
    energy_kwh = round(energy_kwh + P_kW * (interval / 3600.0), 4)

    # 4) InfluxDB Line Protocol (un solo measurement con 3 campos)
    line = (
        f"meter,region={region},meter_id={meter_id} "
        f"voltage={voltage},current={current},energy_kwh={energy_kwh}"
    )

    try:
        r = requests.post(write_url, headers=headers, data=line, timeout=10)
        r.raise_for_status()
        print(f"[sim] OK  V={voltage} V | I={current} A | E={energy_kwh} kWh")
    except Exception as e:
        print("[sim] ERROR:", e)

    time.sleep(interval)
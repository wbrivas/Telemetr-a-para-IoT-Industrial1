#!/usr/bin/env python3
import os, time, random, requests
host = os.getenv("INFLUX_HOST", "http://127.0.0.1:8086")
token = os.getenv("INFLUX_TOKEN", "supersecrettoken1234567890")
org = os.getenv("INFLUX_ORG", "iot-org")
bucket = os.getenv("INFLUX_BUCKET", "telemetry")
interval = int(os.getenv("INTERVAL", "900"))
region = os.getenv("REGION", "sv-west")
meter_id = os.getenv("METER_ID", "meter-001")

write_url = f"{host}/api/v2/write?org={org}&bucket={bucket}&precision=s"
headers = {"Authorization": f"Token {token}", "Content-Type": "text/plain; charset=utf-8"}
energy = 0.0
print(f"[sim] Starting simulation for {meter_id}, sending every {interval}s...")

while True:
    voltage = round(random.uniform(110.0, 125.0), 2)
    current = round(random.uniform(0.3, 2.5), 2)
    power_kw = round(voltage * current / 1000.0, 3)
    energy += round(power_kw * (interval / 3600.0), 4)
    data = f"meter,region={region},meter_id={meter_id} voltage={voltage},current={current},energy_kwh={energy}"
    try:
        r = requests.post(write_url, headers=headers, data=data)
        r.raise_for_status()
        print(f"[sim] OK -> V={voltage}V I={current}A E={energy}kWh")
    except Exception as e:
        print("[sim] Error:", e)
    time.sleep(interval)

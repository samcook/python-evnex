import asyncio
import logging

from pydantic import SecretStr
from pydantic_settings import BaseSettings
from evnex.api import Evnex
from httpx import ReadTimeout

logging.basicConfig(level=logging.WARNING)


class EvnexAuthDetails(BaseSettings):
    EVNEX_CLIENT_USERNAME: str
    EVNEX_CLIENT_PASSWORD: SecretStr


async def main():
    creds = EvnexAuthDetails()
    evnex = Evnex(
        username=creds.EVNEX_CLIENT_USERNAME,
        password=creds.EVNEX_CLIENT_PASSWORD.get_secret_value(),
    )

    user_data = await evnex.get_user_detail()

    print("User:", user_data.name, user_data.email)

    for org in user_data.organisations:
        print(f"\nGetting charge points for '{org.name}'")
        charge_points = await evnex.get_org_charge_points(org_id=org.id)

        for charge_point in charge_points:
            print(f"\nCharge Point: {charge_point.name} ({charge_point.networkStatus})")

            if charge_point.networkStatus == "OFFLINE":
                print("  Skipping offline charge point")
                continue

            try:
                print("  Getting energy meter reading...")
                meter_reading = await evnex.get_energy_meter_reading(
                    charge_point_id=charge_point.id
                )
                print(f"  Status: {meter_reading.status}")
                print(f"  Timestamp: {meter_reading.data.timestamp}")
                print(
                    f"  Charging Active Power: {meter_reading.data.chargingActivePower:.2f} W"
                )
                print(
                    f"  Supply Active Power: {meter_reading.data.supplyActivePower:.2f} W"
                )
            except ReadTimeout:
                print("  Request timed out (charge point may be unreachable)")
            except Exception as e:
                print(f"  Error getting meter reading: {e}")


if __name__ == "__main__":
    asyncio.run(main())

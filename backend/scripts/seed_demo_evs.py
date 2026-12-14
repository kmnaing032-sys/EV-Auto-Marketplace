"""Idempotent local development seed script for 6 demo EV vehicles."""

import asyncio
import sys
from decimal import Decimal

from sqlalchemy import select

from app.core.config import settings
from app.database.database import AsyncSessionLocal, engine
from app.models.brand import EVBrand
from app.models.car import CarBodyType, CarCondition, CarStatus, EVCar
from app.models.inventory import Inventory
from app.models.vehicle_image import VehicleImage
from app.utils.slug import slugify

DEMO_BRANDS = [
    {"name": "Tesla", "description": "All-electric vehicles and clean energy."},
    {"name": "BYD", "description": "Global electric vehicle manufacturer."},
    {"name": "Hyundai", "description": "Innovative electric mobility."},
    {"name": "Kia", "description": "Dedicated EV platform vehicles."},
]

DEMO_CARS = [
    {
        "brand": "Tesla",
        "model_name": "Model 3",
        "slug": "tesla-model-3-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.SEDAN,
        "price": Decimal("42990.00"),
        "driving_range": 550,
        "battery_capacity": Decimal("75.00"),
        "motor_power": Decimal("210.00"),
        "acceleration": Decimal("4.40"),
        "top_speed": 201,
        "charging_time": "25 min (10-80% DC)",
        "seating_capacity": 5,
        "color": "Pearl White",
        "is_featured": True,
        "description": "DEMO listing: All-electric mid-size sedan with long-range battery.",
        "image_url": "https://images.unsplash.com/photo-1560958089-b8a1929cea89?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "brand": "Tesla",
        "model_name": "Model Y",
        "slug": "tesla-model-y-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.SUV,
        "price": Decimal("47990.00"),
        "driving_range": 533,
        "battery_capacity": Decimal("75.00"),
        "motor_power": Decimal("255.00"),
        "acceleration": Decimal("5.00"),
        "top_speed": 217,
        "charging_time": "27 min (10-80% DC)",
        "seating_capacity": 5,
        "color": "Midnight Silver",
        "is_featured": True,
        "description": "DEMO listing: Versatile all-electric SUV with spacious cargo capacity.",
        "image_url": "https://images.unsplash.com/photo-1619767886558-efdc259cde1a?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "brand": "BYD",
        "model_name": "Seal",
        "slug": "byd-seal-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.SEDAN,
        "price": Decimal("38900.00"),
        "driving_range": 570,
        "battery_capacity": Decimal("82.50"),
        "motor_power": Decimal("230.00"),
        "acceleration": Decimal("5.90"),
        "top_speed": 180,
        "charging_time": "30 min (10-80% DC)",
        "seating_capacity": 5,
        "color": "Arctic Blue",
        "is_featured": True,
        "description": "DEMO listing: Sleek electric sedan powered by Blade Battery technology.",
        "image_url": "https://images.unsplash.com/photo-1593941707882-a5bba14938c7?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "brand": "BYD",
        "model_name": "Atto 3",
        "slug": "byd-atto-3-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.SUV,
        "price": Decimal("32500.00"),
        "driving_range": 420,
        "battery_capacity": Decimal("60.48"),
        "motor_power": Decimal("150.00"),
        "acceleration": Decimal("7.30"),
        "top_speed": 160,
        "charging_time": "29 min (30-80% DC)",
        "seating_capacity": 5,
        "color": "Boulder Gray",
        "is_featured": False,
        "description": "DEMO listing: Compact all-electric SUV designed for urban and family driving.",
        "image_url": "https://images.unsplash.com/photo-1617788138017-80ad40651399?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "brand": "Hyundai",
        "model_name": "IONIQ 5",
        "slug": "hyundai-ioniq-5-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.CROSSOVER,
        "price": Decimal("44500.00"),
        "driving_range": 507,
        "battery_capacity": Decimal("77.40"),
        "motor_power": Decimal("225.00"),
        "acceleration": Decimal("5.20"),
        "top_speed": 185,
        "charging_time": "18 min (10-80% 800V DC)",
        "seating_capacity": 5,
        "color": "Matte Gray",
        "is_featured": True,
        "description": "DEMO listing: 800V ultra-fast charging electric crossover.",
        "image_url": "https://images.unsplash.com/photo-1652509525608-6b44097ea5a7?auto=format&fit=crop&w=1200&q=80",
    },
    {
        "brand": "Kia",
        "model_name": "EV6",
        "slug": "kia-ev6-2026-demo",
        "manufacturing_year": 2026,
        "body_type": CarBodyType.CROSSOVER,
        "price": Decimal("45900.00"),
        "driving_range": 528,
        "battery_capacity": Decimal("77.40"),
        "motor_power": Decimal("239.00"),
        "acceleration": Decimal("5.20"),
        "top_speed": 185,
        "charging_time": "18 min (10-80% 800V DC)",
        "seating_capacity": 5,
        "color": "Runway Red",
        "is_featured": False,
        "description": "DEMO listing: Sporty electric crossover with 800V fast-charging architecture.",
        "image_url": "https://images.unsplash.com/photo-1663852408695-f57f4d75a536?auto=format&fit=crop&w=1200&q=80",
    },
]


def _ensure_local_db() -> None:
    url = settings.DATABASE_URL
    is_local = ("localhost" in url) or ("127.0.0.1" in url) or url.startswith("sqlite")
    if settings.ENVIRONMENT == "production" or not is_local:
        print("ABORTED: Refusing to seed non-local or production database.")
        sys.exit(1)


async def seed() -> None:
    _ensure_local_db()

    brands_created = 0
    cars_created = 0
    cars_skipped = 0

    async with AsyncSessionLocal() as db:
        brand_map: dict[str, EVBrand] = {}

        for b_data in DEMO_BRANDS:
            b_slug = slugify(b_data["name"])
            res = await db.execute(select(EVBrand).where(EVBrand.slug == b_slug))
            brand = res.scalar_one_or_none()
            if not brand:
                brand = EVBrand(
                    name=b_data["name"],
                    slug=b_slug,
                    description=b_data["description"],
                    is_active=True,
                )
                db.add(brand)
                await db.flush()
                brands_created += 1
            brand_map[b_data["name"]] = brand

        for c_data in DEMO_CARS:
            res = await db.execute(select(EVCar).where(EVCar.slug == c_data["slug"]))
            if res.scalar_one_or_none():
                cars_skipped += 1
                continue

            brand = brand_map[c_data["brand"]]
            car = EVCar(
                brand_id=brand.id,
                model_name=c_data["model_name"],
                slug=c_data["slug"],
                description=c_data["description"],
                manufacturing_year=c_data["manufacturing_year"],
                price=c_data["price"],
                battery_capacity=c_data["battery_capacity"],
                driving_range=c_data["driving_range"],
                motor_power=c_data["motor_power"],
                acceleration=c_data["acceleration"],
                top_speed=c_data["top_speed"],
                charging_time=c_data["charging_time"],
                seating_capacity=c_data["seating_capacity"],
                body_type=c_data["body_type"],
                transmission="Single-Speed Automatic",
                color=c_data["color"],
                condition=CarCondition.NEW,
                status=CarStatus.AVAILABLE,
                is_featured=c_data["is_featured"],
            )
            db.add(car)
            await db.flush()

            db.add(
                Inventory(
                    car_id=car.id,
                    stock_quantity=3,
                    reserved_quantity=0,
                    sold_quantity=0,
                )
            )
            db.add(
                VehicleImage(
                    car_id=car.id,
                    image_url=c_data["image_url"],
                    is_primary=True,
                    display_order=0,
                )
            )
            cars_created += 1

        await db.commit()

    await engine.dispose()
    print(
        f"Seed complete: brands_created={brands_created}, cars_created={cars_created}, cars_skipped={cars_skipped}"
    )


if __name__ == "__main__":
    asyncio.run(seed())

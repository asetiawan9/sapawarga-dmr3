"""Reset password untuk semua akun super_admin di database.

Jalankan: cd /app/backend && python reset_super_admin.py
"""
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

MONGO_URL = os.environ["MONGO_URL"]
DB_NAME = os.environ["DB_NAME"]

# Password to set: env override wins, otherwise fallback to a literal for one-off local use.
# Set via: NEW_SUPER_ADMIN_PASSWORD=xxx python reset_super_admin.py
NEW_PASSWORD = os.environ.get("NEW_SUPER_ADMIN_PASSWORD", "#Admin@2026#")

pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def main() -> None:
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DB_NAME]

    new_hash = pwd_ctx.hash(NEW_PASSWORD)

    print("=" * 60)
    print(f"Reset password super_admin @ DB '{DB_NAME}'")
    print("=" * 60)

    total = 0
    async for u in db.users.find({"role": "super_admin"}):
        email = u.get("email", "<no-email>")
        res = await db.users.update_one(
            {"_id": u["_id"]},
            {"$set": {"password": new_hash, "status": "active"}},
        )
        status = "OK" if res.modified_count else "no-change"
        print(f"  [{status}] {email}  (id={u.get('id')})")
        total += 1

    print("-" * 60)
    print(f"Selesai. {total} akun super_admin diproses.")
    print(f"Password baru: {NEW_PASSWORD}")
    print("=" * 60)

    client.close()


if __name__ == "__main__":
    asyncio.run(main())

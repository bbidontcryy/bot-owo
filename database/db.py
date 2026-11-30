import asyncio
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

import aiosqlite
from config import Config

logger = logging.getLogger(__name__)


class Database:
    """
    Quản lý kết nối SQLite bất đồng bộ với WAL mode và Write Lock
    đảm bảo tính nguyên tử (Atomic Transaction) tuyệt đối.
    """

    def __init__(self, db_path: str = Config.DB_PATH):
        self.db_path = db_path
        self._conn: Optional[aiosqlite.Connection] = None
        self._write_lock = asyncio.Lock()

    async def connect(self) -> None:
        if self._conn is not None:
            return
        self._conn = await aiosqlite.connect(self.db_path, isolation_level=None)
        self._conn.row_factory = aiosqlite.Row

        # Tối ưu concurrency & toàn vẹn dữ liệu
        await self._conn.execute("PRAGMA journal_mode=WAL;")
        await self._conn.execute("PRAGMA synchronous=NORMAL;")
        await self._conn.execute("PRAGMA foreign_keys=ON;")
        await self._conn.execute("PRAGMA busy_timeout=5000;")
        logger.info("Connected to SQLite database (WAL mode): %s", self.db_path)

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None
            logger.info("SQLite connection closed.")

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Database chưa được kết nối. Hãy gọi await db.connect() trước.")
        return self._conn

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[aiosqlite.Connection, None]:
        """
        Context manager khóa ghi (BEGIN IMMEDIATE) chống race condition
        cho các thao tác nhạy cảm: cộng/trừ tiền, đặt cược, mua bán chợ P2P.
        """
        async with self._write_lock:
            await self.conn.execute("BEGIN IMMEDIATE;")
            try:
                yield self.conn
                await self.conn.execute("COMMIT;")
            except Exception:
                await self.conn.execute("ROLLBACK;")
                raise

    async def fetchone(self, query: str, params: tuple = ()) -> Optional[aiosqlite.Row]:
        async with self.conn.execute(query, params) as cursor:
            return await cursor.fetchone()

    async def fetchall(self, query: str, params: tuple = ()) -> list[aiosqlite.Row]:
        async with self.conn.execute(query, params) as cursor:
            return await cursor.fetchall()

    async def execute(self, query: str, params: tuple = ()) -> int:
        async with self._write_lock:
            async with self.conn.execute(query, params) as cursor:
                return cursor.lastrowid


# Singleton instance dùng toàn ứng dụng
db = Database()

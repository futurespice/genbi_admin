import asyncio
from logging.config import fileConfig
import sys
import os

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# ------------------------------------------------------------------------
# 1. Добавляем текущую директорию в path, чтобы видеть папку app
# ------------------------------------------------------------------------
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ------------------------------------------------------------------------
# 2. Импортируем конфиг и Base модель (в app.db.base уже импортированы модели)
# ------------------------------------------------------------------------
from app.core.config import settings
from app.db.base import Base


print("---------------------------------------------------")
print(f"DEBUG: Connecting to URL: {settings.DATABASE_URL}")
print("---------------------------------------------------")
# Это конфиг Alembic, который берет настройки из alembic.ini
config = context.config

# ------------------------------------------------------------------------
# 3. Подменяем URL базы данных на тот, что в settings (из .env)
# ------------------------------------------------------------------------
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Настройка логгирования
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# ------------------------------------------------------------------------
# 4. Указываем метаданные для autogenerate
# ------------------------------------------------------------------------
target_metadata = Base.metadata

def run_migrations_offline() -> None:
    """Запуск миграций в offline режиме."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_migrations_online() -> None:
    """Запуск миграций в online режиме (с Async движком)."""
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
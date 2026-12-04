from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import sys
import os

# Add the app directory to sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import the app's models and database
from app import create_app
from app import get_db

# Alembic Config object
config = context.config

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Get the Flask app and database
app = create_app()

# Set target metadata for 'autogenerate' support
# We need to manually define metadata from our schema
from sqlalchemy import MetaData, Table, Column, Integer, Text, Real, ForeignKey, Index
from sqlalchemy.dialects.sqlite import BOOLEAN

metadata = MetaData()

# Define tables based on schema.sql
users = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('username', Text, nullable=False, unique=True),
    Column('password_hash', Text, nullable=False),
    Column('role', Text, nullable=False),
    Column('full_name', Text, nullable=False),
    Column('locality_id', Integer, ForeignKey('localities.id')),
    Column('created_at', Text, nullable=False),
)

localities = Table(
    'localities', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('name', Text, nullable=False, unique=True),
    Column('ward', Text, nullable=False),
    Column('population', Integer, nullable=False),
    Column('severity', Real, nullable=False, default=5.0),
)

tankers = Table(
    'tankers', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('reg_no', Text, nullable=False, unique=True),
    Column('capacity_l', Integer, nullable=False),
    Column('status', Text, nullable=False, default='available'),
    Column('driver_name', Text),
    Column('base_node', Text, nullable=False, default='depot'),
)

requests = Table(
    'requests', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('user_id', Integer, ForeignKey('users.id'), nullable=False),
    Column('locality_id', Integer, ForeignKey('localities.id'), nullable=False),
    Column('household_size', Integer, nullable=False),
    Column('required_volume_l', Integer, nullable=False),
    Column('days_without_supply', Integer, nullable=False, default=0),
    Column('storage_remaining_l', Integer, nullable=False, default=0),
    Column('vulnerability', Text, nullable=False, default='none'),
    Column('severity', Real, nullable=False, default=5.0),
    Column('wait_hours', Real, nullable=False, default=0.0),
    Column('population_served', Integer, nullable=False, default=1),
    Column('priority_score', Real),
    Column('status', Text, nullable=False, default='requested'),
    Column('created_at', Text, nullable=False),
    Column('updated_at', Text, nullable=False),
)

deliveries = Table(
    'deliveries', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('request_id', Integer, ForeignKey('requests.id'), nullable=False),
    Column('tanker_id', Integer, ForeignKey('tankers.id'), nullable=False),
    Column('operator_id', Integer, ForeignKey('users.id')),
    Column('planned_volume_l', Integer, nullable=False),
    Column('allocated_volume_l', Integer, nullable=False),
    Column('status', Text, nullable=False, default='prioritized'),
    Column('route_path', Text),
    Column('route_distance_km', Real),
    Column('actual_volume_l', Integer),
    Column('confirmed_by', Text),
    Column('assigned_at', Text, nullable=False),
    Column('dispatched_at', Text),
    Column('en_route_at', Text),
    Column('delivered_at', Text),
)

audit_log = Table(
    'audit_log', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('request_id', Integer, ForeignKey('requests.id')),
    Column('delivery_id', Integer, ForeignKey('deliveries.id')),
    Column('event', Text, nullable=False),
    Column('detail', Text),
    Column('created_at', Text, nullable=False),
)

# Indexes
Index('idx_requests_status', requests.c.status)
Index('idx_requests_created', requests.c.created_at)
Index('idx_deliveries_status', deliveries.c.status)
Index('idx_audit_request', audit_log.c.request_id)
Index('idx_audit_time', audit_log.c.created_at)

target_metadata = metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # Get the database URL from the Flask app config
    with app.app_context():
        db = get_db()
        # Get the raw SQLite connection
        db_url = "sqlite:///aqua.db"

    connectable = engine_from_config(
        {"sqlalchemy.url": db_url},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
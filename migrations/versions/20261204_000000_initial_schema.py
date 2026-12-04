"""Initial schema from schema.sql

Revision ID: 20261204_000000
Revises: 
Create Date: 2026-12-04 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.sqlite import BOOLEAN

# revision identifiers, used by Alembic.
revision = '20261204_000000'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('username', sa.Text(), nullable=False, unique=True),
        sa.Column('password_hash', sa.Text(), nullable=False),
        sa.Column('role', sa.Text(), nullable=False),
        sa.Column('full_name', sa.Text(), nullable=False),
        sa.Column('locality_id', sa.Integer(), sa.ForeignKey('localities.id')),
        sa.Column('created_at', sa.Text(), nullable=False,
                  server_default=sa.text("datetime('now')")),
    )

    # Localities table
    op.create_table(
        'localities',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.Text(), nullable=False, unique=True),
        sa.Column('ward', sa.Text(), nullable=False),
        sa.Column('population', sa.Integer(), nullable=False),
        sa.Column('severity', sa.REAL(), nullable=False, server_default='5.0'),
    )

    # Tankers table
    op.create_table(
        'tankers',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('reg_no', sa.Text(), nullable=False, unique=True),
        sa.Column('capacity_l', sa.Integer(), nullable=False),
        sa.Column('status', sa.Text(), nullable=False, server_default='available'),
        sa.Column('driver_name', sa.Text()),
        sa.Column('base_node', sa.Text(), nullable=False, server_default='depot'),
    )

    # Requests table
    op.create_table(
        'requests',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('locality_id', sa.Integer(), sa.ForeignKey('localities.id'), nullable=False),
        sa.Column('household_size', sa.Integer(), nullable=False),
        sa.Column('required_volume_l', sa.Integer(), nullable=False),
        sa.Column('days_without_supply', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('storage_remaining_l', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('vulnerability', sa.Text(), nullable=False, server_default='none'),
        sa.Column('severity', sa.REAL(), nullable=False, server_default='5.0'),
        sa.Column('wait_hours', sa.REAL(), nullable=False, server_default='0.0'),
        sa.Column('population_served', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('priority_score', sa.REAL()),
        sa.Column('status', sa.Text(), nullable=False, server_default='requested'),
        sa.Column('created_at', sa.Text(), nullable=False,
                  server_default=sa.text("datetime('now')")),
        sa.Column('updated_at', sa.Text(), nullable=False,
                  server_default=sa.text("datetime('now')")),
    )

    # Deliveries table
    op.create_table(
        'deliveries',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('request_id', sa.Integer(), sa.ForeignKey('requests.id'), nullable=False),
        sa.Column('tanker_id', sa.Integer(), sa.ForeignKey('tankers.id'), nullable=False),
        sa.Column('operator_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('planned_volume_l', sa.Integer(), nullable=False),
        sa.Column('allocated_volume_l', sa.Integer(), nullable=False),
        sa.Column('status', sa.Text(), nullable=False, server_default='prioritized'),
        sa.Column('route_path', sa.Text()),
        sa.Column('route_distance_km', sa.REAL()),
        sa.Column('actual_volume_l', sa.Integer()),
        sa.Column('confirmed_by', sa.Text()),
        sa.Column('assigned_at', sa.Text(), nullable=False,
                  server_default=sa.text("datetime('now')")),
        sa.Column('dispatched_at', sa.Text()),
        sa.Column('en_route_at', sa.Text()),
        sa.Column('delivered_at', sa.Text()),
    )

    # Audit log table
    op.create_table(
        'audit_log',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('request_id', sa.Integer(), sa.ForeignKey('requests.id')),
        sa.Column('delivery_id', sa.Integer(), sa.ForeignKey('deliveries.id')),
        sa.Column('event', sa.Text(), nullable=False),
        sa.Column('detail', sa.Text()),
        sa.Column('created_at', sa.Text(), nullable=False,
                  server_default=sa.text("datetime('now')")),
    )

    # Indexes
    op.create_index('idx_requests_status', 'requests', ['status'])
    op.create_index('idx_requests_created', 'requests', ['created_at'])
    op.create_index('idx_deliveries_status', 'deliveries', ['status'])
    op.create_index('idx_audit_request', 'audit_log', ['request_id'])
    op.create_index('idx_audit_time', 'audit_log', ['created_at'])

    # Seed data - Localities
    op.bulk_insert(
        sa.table('localities',
            sa.Column('name', sa.Text()),
            sa.Column('ward', sa.Text()),
            sa.Column('population', sa.Integer()),
            sa.Column('severity', sa.REAL())),
        [
            {'name': 'Kadri', 'ward': 'Ward 1', 'population': 12400, 'severity': 6.0},
            {'name': 'Pandeshwar', 'ward': 'Ward 2', 'population': 9800, 'severity': 5.5},
            {'name': 'Bejai', 'ward': 'Ward 3', 'population': 11200, 'severity': 5.0},
            {'name': 'Bendur', 'ward': 'Ward 4', 'population': 8600, 'severity': 5.0},
            {'name': 'Mangaladevi', 'ward': 'Ward 5', 'population': 7300, 'severity': 4.5},
            {'name': 'Falnir', 'ward': 'Ward 6', 'population': 6900, 'severity': 5.0},
            {'name': 'Hampankatta', 'ward': 'Ward 7', 'population': 10500, 'severity': 6.5},
            {'name': 'Kodialgud', 'ward': 'Ward 8', 'population': 5700, 'severity': 4.5},
            {'name': 'Urwa', 'ward': 'Ward 9', 'population': 9100, 'severity': 5.0},
            {'name': 'Boloor', 'ward': 'Ward 10', 'population': 8400, 'severity': 5.5},
        ]
    )

    # Seed data - Tankers
    op.bulk_insert(
        sa.table('tankers',
            sa.Column('reg_no', sa.Text()),
            sa.Column('capacity_l', sa.Integer()),
            sa.Column('driver_name', sa.Text()),
            sa.Column('base_node', sa.Text())),
        [
            {'reg_no': 'KA-19-A-3001', 'capacity_l': 3000, 'driver_name': 'Ravi Kumar', 'base_node': 'depot'},
            {'reg_no': 'KA-19-A-3002', 'capacity_l': 6000, 'driver_name': 'Suresh Shetty', 'base_node': 'depot'},
            {'reg_no': 'KA-19-A-3003', 'capacity_l': 10000, 'driver_name': 'Mohammed Irfan', 'base_node': 'depot'},
        ]
    )

    # Seed data - Demo users
    # Password is 'demo1234' hashed with pbkdf2:sha256
    from werkzeug.security import generate_password_hash
    pwd_hash = generate_password_hash('demo1234', method='pbkdf2:sha256')

    op.bulk_insert(
        sa.table('users',
            sa.Column('username', sa.Text()),
            sa.Column('password_hash', sa.Text()),
            sa.Column('role', sa.Text()),
            sa.Column('full_name', sa.Text()),
            sa.Column('locality_id', sa.Integer())),
        [
            {'username': 'resident-demo', 'password_hash': pwd_hash, 'role': 'resident',
             'full_name': 'Resident Demo', 'locality_id': 1},
            {'username': 'operator-demo', 'password_hash': pwd_hash, 'role': 'operator',
             'full_name': 'Operator Demo', 'locality_id': None},
            {'username': 'admin-demo', 'password_hash': pwd_hash, 'role': 'admin',
             'full_name': 'Admin Demo', 'locality_id': None},
        ]
    )


def downgrade() -> None:
    op.drop_table('audit_log')
    op.drop_table('deliveries')
    op.drop_table('requests')
    op.drop_table('tankers')
    op.drop_table('localities')
    op.drop_table('users')
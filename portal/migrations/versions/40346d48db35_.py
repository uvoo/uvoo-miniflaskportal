"""baseline schema

Revision ID: 40346d48db35
Revises:
Create Date: 2026-05-12

"""
from alembic import op
import sqlalchemy as sa


revision = '40346d48db35'
down_revision = None
branch_labels = None
depends_on = None


key_cipher = sa.Enum('ed25519', 'rsa', name='keycipher')
key_format = sa.Enum('openssh', 'pem', 'pkcs12', name='keyformat')
container_type = sa.Enum('lxd', 'docker', name='containertypes')
transport_protocol = sa.Enum('tcp', 'udp', name='transportprotocol')
app_protocol = sa.Enum('ssh', 'http', 'https', name='appprotocol')
app_name = sa.Enum('demoapp1', name='appname')


def upgrade():
    op.create_table(
        'orgs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=128)),
        sa.Column('short_name', sa.String(length=128)),
        sa.Column('note', sa.String(length=256)),
        sa.Column('ts_created', sa.DateTime()),
        sa.Column('ts_updated', sa.DateTime()),
    )

    op.create_table(
        'products',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=128)),
        sa.Column('short_name', sa.String(length=128)),
        sa.Column('note', sa.String(length=256)),
        sa.Column('license_id', sa.Integer()),
        sa.Column('ts_created', sa.DateTime()),
        sa.Column('ts_updated', sa.DateTime()),
    )
    op.create_index('ix_products_license_id', 'products', ['license_id'])

    op.create_table(
        'apis',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=32)),
        sa.Column('display_name', sa.String(length=128)),
        sa.Column('desc_text', sa.String(length=128)),
        sa.Column('url', sa.String(length=128), unique=True),
        sa.Column('version', sa.String(length=16)),
        sa.Column('note', sa.String(length=128)),
    )

    op.create_table(
        'task_queue_client',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=128)),
        sa.Column('ips', sa.String(length=128)),
        sa.Column('token', sa.String(length=128)),
        sa.Column('note', sa.String(length=256)),
    )

    op.create_table(
        'prov_client',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=128)),
        sa.Column('ips', sa.String(length=128)),
        sa.Column('token', sa.String(length=128)),
        sa.Column('note', sa.String(length=256)),
    )

    op.create_table(
        'message',
        sa.Column('id', sa.Integer(), primary_key=True),
    )

    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('username', sa.String(length=128)),
        sa.Column('org_id', sa.Integer(), sa.ForeignKey('orgs.id')),
        sa.Column('password_hash', sa.String(length=128)),
        sa.Column('email', sa.String(length=128)),
        sa.Column('phone', sa.String(length=20)),
        sa.Column('phone_has_sms', sa.Boolean()),
        sa.Column('recovery_email', sa.String(length=128)),
        sa.Column('recovery_mobile_phone', sa.String(length=20)),
        sa.Column('reset_token', sa.String(length=128)),
        sa.Column('reset_token_ts', sa.DateTime()),
        sa.Column('status', sa.String(length=1)),
        sa.Column('email_to_sms', sa.String(length=128)),
        sa.Column('failed', sa.String(length=128)),
        sa.Column('otp_secret', sa.String(length=64)),
        sa.Column('otp_enabled', sa.Boolean()),
        sa.Column('note', sa.String(length=128)),
        sa.Column('ts_created', sa.DateTime()),
        sa.Column('ts_updated', sa.DateTime()),
    )
    op.create_index('ix_users_username', 'users', ['username'])
    op.create_index('ix_users_email', 'users', ['email'])
    op.create_index('ix_users_phone', 'users', ['phone'])
    op.create_index(
        'ix_users_recovery_mobile_phone',
        'users',
        ['recovery_mobile_phone'],
    )

    op.create_table(
        'auth',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('failed_login_count_without_success', sa.Integer()),
        sa.Column('last_successful_login_timestamp', sa.DateTime()),
        sa.Column('last_failed_login_timestamp', sa.DateTime()),
    )

    op.create_table(
        'licenses',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('product_id', sa.Integer(), sa.ForeignKey('products.id')),
        sa.Column('uuid', sa.String(length=128)),
        sa.Column('token', sa.String(length=128)),
        sa.Column('private_key', sa.String(length=128)),
        sa.Column('public_key', sa.String(length=128)),
        sa.Column('expiration_date', sa.DateTime()),
    )

    op.create_table(
        'key',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('private_key', sa.String()),
        sa.Column('public_key', sa.String()),
        sa.Column('key_cipher', key_cipher),
        sa.Column('key_format', key_format),
        sa.Column('add_to_authorized_keys', sa.Boolean()),
        sa.Column('note', sa.String(length=256)),
    )

    op.create_table(
        'access_tokens',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('org_id', sa.Integer(), sa.ForeignKey('orgs.id')),
        sa.Column('access_token', sa.String(length=128)),
        sa.Column('note', sa.String(length=128)),
    )

    op.create_table(
        'user_apis',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('api_id', sa.Integer(), sa.ForeignKey('apis.id'), nullable=False),
        sa.Column('monthly_requests', sa.Integer()),
        sa.Column('total_requests', sa.Integer()),
        sa.Column('note', sa.String(length=128)),
    )

    op.create_table(
        'container',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('org_id', sa.Integer(), sa.ForeignKey('orgs.id')),
        sa.Column('type', container_type),
        sa.Column('name', sa.String(length=128)),
        sa.Column('short_name', sa.String(length=128)),
        sa.Column('created', sa.DateTime()),
        sa.Column('deleted', sa.DateTime()),
        sa.Column('status', sa.Integer()),
        sa.Column('note', sa.String(length=256)),
        sa.Column('license_id', sa.Integer()),
        sa.Column('ts_created', sa.DateTime()),
        sa.Column('ts_updated', sa.DateTime()),
    )
    op.create_index('ix_container_license_id', 'container', ['license_id'])

    op.create_table(
        'task_queue',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column(
            'task_queue_client_id',
            sa.Integer(),
            sa.ForeignKey('task_queue_client.id'),
        ),
        sa.Column('cmd', sa.JSON()),
        sa.Column('completed', sa.Boolean(), nullable=False),
        sa.Column('ts_created', sa.DateTime()),
        sa.Column('ts_updated', sa.DateTime()),
    )

    op.create_table(
        'ssh_key',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('private_key', sa.String(length=128)),
        sa.Column('public_key', sa.String(length=128)),
        sa.Column('key_format', sa.String(length=32)),
        sa.Column('key_cipher', sa.String(length=32)),
        sa.Column('add_to_authorized_keys', sa.Boolean()),
        sa.Column('note', sa.String(length=256)),
        sa.Column('note2', sa.String(length=256)),
    )

    op.create_table(
        'api_logs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('name', sa.String(length=128)),
        sa.Column('ts_created', sa.DateTime()),
    )

    op.create_table(
        'container_port_map',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id')),
        sa.Column('container_id', sa.Integer(), sa.ForeignKey('container.id')),
        sa.Column('ipv4_address', sa.String(length=128)),
        sa.Column('ipv6_address', sa.String(length=128)),
        sa.Column('transport_protocol', transport_protocol),
        sa.Column('proxy_port', sa.Integer()),
        sa.Column('container_port', sa.Integer()),
        sa.Column('app_protocol', app_protocol),
        sa.Column('app_name', app_name),
        sa.Column('created', sa.DateTime()),
        sa.Column('deleted', sa.DateTime()),
        sa.Column('status', sa.Integer()),
        sa.Column('note', sa.String(length=255)),
    )


def downgrade():
    op.drop_table('container_port_map')
    op.drop_table('api_logs')
    op.drop_table('ssh_key')
    op.drop_table('task_queue')
    op.drop_index('ix_container_license_id', table_name='container')
    op.drop_table('container')
    op.drop_table('user_apis')
    op.drop_table('access_tokens')
    op.drop_table('key')
    op.drop_table('licenses')
    op.drop_table('auth')
    op.drop_index('ix_users_recovery_mobile_phone', table_name='users')
    op.drop_index('ix_users_phone', table_name='users')
    op.drop_index('ix_users_email', table_name='users')
    op.drop_index('ix_users_username', table_name='users')
    op.drop_table('users')
    op.drop_table('message')
    op.drop_table('prov_client')
    op.drop_table('task_queue_client')
    op.drop_table('apis')
    op.drop_index('ix_products_license_id', table_name='products')
    op.drop_table('products')
    op.drop_table('orgs')

    bind = op.get_bind()
    for enum_type in (
        app_name,
        app_protocol,
        transport_protocol,
        container_type,
        key_format,
        key_cipher,
    ):
        enum_type.drop(bind, checkfirst=True)

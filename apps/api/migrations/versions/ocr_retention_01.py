"""OCR lease and durable Blob deletion tracking."""
from alembic import op
import sqlalchemy as sa
revision = 'ocr_retention_01'
down_revision = '7783e9a7c984'
branch_labels = depends_on = None

def upgrade():
    op.add_column('ocr_jobs', sa.Column('attempts', sa.Integer(), nullable=False, server_default='0'))
    for name, typ in [('lease_token', sa.String(36)), ('lease_until', sa.DateTime(timezone=True)), ('next_attempt_at', sa.DateTime(timezone=True))]:
        op.add_column('ocr_jobs', sa.Column(name, typ, nullable=True))
    op.create_table('ocr_blob_deletions', sa.Column('object_key', sa.String(128), primary_key=True), sa.Column('due_at', sa.DateTime(timezone=True), nullable=False))
    op.create_index('ix_ocr_blob_deletions_due_at','ocr_blob_deletions',['due_at'])
    op.execute('INSERT INTO ocr_blob_deletions (object_key, due_at) SELECT object_key, MIN(expires_at) FROM ocr_jobs GROUP BY object_key')

def downgrade():
    op.drop_table('ocr_blob_deletions')
    for name in ['next_attempt_at','lease_until','lease_token','attempts']:
        op.drop_column('ocr_jobs',name)

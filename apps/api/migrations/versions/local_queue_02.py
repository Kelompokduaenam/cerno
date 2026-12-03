"""Local PostgreSQL OCR queue readiness."""
from alembic import op
import sqlalchemy as sa
revision = 'local_queue_02'
down_revision = 'ocr_retention_01'
branch_labels = depends_on = None

def upgrade():
    op.add_column('ocr_jobs', sa.Column('enqueued_at', sa.DateTime(timezone=True), nullable=True))
    op.create_index('ix_ocr_jobs_enqueued_at', 'ocr_jobs', ['enqueued_at'])

def downgrade():
    op.drop_index('ix_ocr_jobs_enqueued_at', table_name='ocr_jobs')
    op.drop_column('ocr_jobs', 'enqueued_at')

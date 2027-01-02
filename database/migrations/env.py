from alembic import context
from database.connection import check_target

connection = context.config.attributes["connection"]
check_target(connection)
context.configure(
    connection=connection, version_table_schema="dbo", transactional_ddl=True
)
with context.begin_transaction():
    context.run_migrations()

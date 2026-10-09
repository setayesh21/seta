from django.db import migrations
from django.db.migrations.exceptions import IrreversibleError


class CreateModelIfMissing(migrations.CreateModel):
    """Both independently published 0018 branches create the same shared table."""
    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.name)
        if model._meta.db_table not in schema_editor.connection.introspection.table_names():
            super().database_forwards(app_label, schema_editor, from_state, to_state)

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        raise IrreversibleError('PublicProgram is shared by two applied migration branches; restore a database backup to roll back.')

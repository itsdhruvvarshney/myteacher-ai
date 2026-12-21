"""Cross-check physical keys, ownership constraints and required columns on PostgreSQL."""

from sqlalchemy import CheckConstraint, UniqueConstraint, inspect

from app.db import Base


def test_database_contract(app):
    with app.state.sessions.begin() as db:
        catalog = inspect(db.connection())
        for table in Base.metadata.sorted_tables:
            name, schema = table.name, table.schema
            columns = catalog.get_columns(name, schema=schema)
            assert {c["name"]: c["nullable"] for c in columns} == {c.name: c.nullable for c in table.columns}
            keys = catalog.get_foreign_keys(name, schema=schema)
            assert {
                (
                    tuple(k["constrained_columns"]),
                    k["referred_schema"],
                    k["referred_table"],
                    tuple(k["referred_columns"]),
                )
                for k in keys
            } == {
                (
                    tuple(k.column_keys),
                    k.referred_table.schema,
                    k.referred_table.name,
                    tuple(e.column.name for e in k.elements),
                )
                for k in table.foreign_key_constraints
            }
            unique = catalog.get_unique_constraints(name, schema=schema)
            assert {tuple(u["column_names"]) for u in unique} == {
                tuple(c.columns.keys()) for c in table.constraints if isinstance(c, UniqueConstraint)
            }
            assert len(catalog.get_check_constraints(name, schema=schema)) == sum(
                isinstance(c, CheckConstraint) for c in table.constraints
            )
            assert {
                i["name"]
                for i in catalog.get_indexes(name, schema=schema)
                if not i.get("duplicates_constraint")
            } == {i.name for i in table.indexes}

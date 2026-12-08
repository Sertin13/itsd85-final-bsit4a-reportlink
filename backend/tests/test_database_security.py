from sqlalchemy import text


def test_database_role_is_not_a_cluster_administrator(test_database):
    _, engine = test_database

    with engine.connect() as connection:
        role = connection.execute(
            text(
                """
                SELECT rolsuper, rolcreaterole, rolcreatedb, rolreplication
                FROM pg_roles
                WHERE rolname = current_user
                """
            )
        ).one()

    assert role.rolsuper is False
    assert role.rolcreaterole is False
    assert role.rolcreatedb is False
    assert role.rolreplication is False

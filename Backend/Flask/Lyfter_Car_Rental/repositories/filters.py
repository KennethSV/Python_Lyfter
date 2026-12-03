def build_where_clause(filters, valid_columns):
    conditions = []
    params = []

    for column, value in filters.items():
        if column not in valid_columns:
            raise ValueError(
                f"Filtro no válido: '{column}'. "
                f"Filtros permitidos: {', '.join(valid_columns)}"
            )
        conditions.append(f"CAST({column} AS TEXT) ILIKE %s")
        params.append(f"%{value}%")

    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
    return where_clause, params
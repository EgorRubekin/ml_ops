.PHONY: build docs lint
build:
	dbt deps --profiles-dir .
	dbt seed --profiles-dir .
	dbt build --profiles-dir .
docs:
	dbt docs generate --profiles-dir .
	dbt docs serve --profiles-dir . --port 8081
lint:
	sqlfluff lint models macros tests

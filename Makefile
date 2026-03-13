.PHONY: run ingest iceberg dbt-run dbt-test benchmark dashboard clean

run: ingest iceberg dbt-run benchmark dashboard
	@echo "✓ Full pipeline complete"

ingest:
	python data/ingest/fetch_nyc_taxi.py

iceberg:
	python iceberg/create_tables.py
	python iceberg/time_travel.py
	python iceberg/schema_evolution.py

dbt-run:
	cd dbt && dbt deps && dbt run

dbt-test:
	cd dbt && dbt test

dbt-docs:
	cd dbt && dbt docs generate && dbt docs serve

benchmark:
	python benchmarks/run_benchmarks.py
	python benchmarks/visualize_results.py

dashboard:
	cd dashboard && npx degit evidence-dev/template . --force 2>/dev/null || true
	@echo "Run: cd dashboard && npm run dev"

sync:
	python motherduck/sync_marts.py

clean:
	rm -rf data/raw/*.parquet
	rm -f data/warehouse.duckdb
	rm -f data/iceberg_catalog.db
	rm -rf data/iceberg_warehouse
	rm -rf dbt/target dbt/dbt_packages

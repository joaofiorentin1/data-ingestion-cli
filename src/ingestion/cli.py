"""
data-ingestion-cli — main CLI entrypoint
"""
from datetime import UTC, datetime

import typer
from rich.console import Console
from rich.table import Table

from ingestion.extractors.ibge import IBGEExtractor
from ingestion.extractors.weather import WeatherExtractor
from ingestion.loaders.postgres import PostgresLoader
from ingestion.models.schemas import IngestionResult

app = typer.Typer(
    name="ingest",
    help="CLI tool for ingesting data from public APIs into PostgreSQL.",
    no_args_is_help=True,
)
console = Console()

AVAILABLE_SOURCES = {
    "weather": "Open-Meteo weather API (current conditions by city)",
    "ibge":    "IBGE Brazilian municipality population data",
}


@app.command()
def run(
    source: str = typer.Option(..., "--source", "-s", help="Source to ingest (weather, ibge)"),
    city: str | None = typer.Option(None, "--city", "-c", help="City name (for weather source)"),
    state: str | None = typer.Option("SC", "--state", help="State code BR (for ibge source)"),
    database_url: str | None = typer.Option(None, "--db", envvar="DATABASE_URL"),
) -> None:
    """Run an ingestion pipeline for a given source."""
    if source not in AVAILABLE_SOURCES:
        console.print(f"[red]Unknown source: '{source}'. Run 'ingest list' to see available sources.[/red]")
        raise typer.Exit(1)

    started_at = datetime.now(UTC)
    console.print(f"[bold cyan]Starting ingestion:[/bold cyan] {source}")

    try:
        loader = PostgresLoader(database_url)

        if source == "weather":
            city_name = city or "Florianopolis"
            extractor = WeatherExtractor()
            records = extractor.extract(city=city_name)
            loaded = loader.load_weather(records)
            console.print(f"[green]Weather data for '{city_name}' loaded: {loaded} record(s)[/green]")

        elif source == "ibge":
            extractor = IBGEExtractor()
            records = extractor.extract(state_code=state)
            loaded = loader.load_ibge(records)
            console.print(f"[green]IBGE data for state '{state}' loaded: {loaded} record(s)[/green]")

        result = IngestionResult(
            source=source,
            records_extracted=len(records),
            records_loaded=loaded,
            started_at=started_at,
            finished_at=datetime.now(UTC),
            status="success",
        )

    except Exception as exc:  # noqa: BLE001 - CLI boundary, reported to the user
        result = IngestionResult(
            source=source,
            records_extracted=0,
            records_loaded=0,
            started_at=started_at,
            finished_at=datetime.now(UTC),
            status="error",
            error=str(exc),
        )
        console.print(f"[red]Error: {exc}[/red]")
        raise typer.Exit(1)

    console.print(
        f"[dim]Duration: {result.duration_seconds:.2f}s | "
        f"Extracted: {result.records_extracted} | Loaded: {result.records_loaded}[/dim]"
    )


@app.command(name="list")
def list_sources() -> None:
    """List all available ingestion sources."""
    table = Table(title="Available Sources", show_header=True)
    table.add_column("Source", style="cyan", no_wrap=True)
    table.add_column("Description")
    for name, desc in AVAILABLE_SOURCES.items():
        table.add_row(name, desc)
    console.print(table)


@app.command()
def status(
    database_url: str | None = typer.Option(None, "--db", envvar="DATABASE_URL"),
) -> None:
    """Show last ingestion status from the database."""
    try:
        from sqlalchemy import create_engine, text

        from ingestion.config import settings
        engine = create_engine(database_url or settings.database_url)
        with engine.connect() as conn:
            weather = conn.execute(
                text("SELECT city, collected_at FROM weather_data ORDER BY collected_at DESC LIMIT 5")
            ).fetchall()
            ibge = conn.execute(
                text("SELECT state_code, count(*) as total FROM ibge_population GROUP BY state_code")
            ).fetchall()

        table = Table(title="Ingestion Status")
        table.add_column("Source")
        table.add_column("Details")

        for row in weather:
            table.add_row("weather", f"{row[0]} — {row[1]}")
        for row in ibge:
            table.add_row("ibge", f"State {row[0]}: {row[1]} municipalities")

        console.print(table)
    except Exception as exc:  # noqa: BLE001 - CLI boundary, reported to the user
        console.print(f"[red]Could not connect to database: {exc}[/red]")


if __name__ == "__main__":
    app()

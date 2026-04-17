# Fintech Infrastructure Sourcing Dashboard (Mercato)

## The Vision
A high-density, Bloomberg-terminal style application dedicated to finding "alpha" in the private equity software space. This platform is specifically tailored to ingest, analyze, and visualize data related to fintech infrastructure (e.g., KYC, Ledgering, Payment Rails).

## Architecture

The system utilizes a decoupled architecture for maximum efficiency and scalability:

- **Frontend:** Next.js (App Router) + TailwindCSS
  - Implements a "pro-tool" aesthetic featuring dense data grids, dark mode palettes, and monospace typography optimized for rapid scanning of hiring and funding signals.
- **Backend:** FastAPI (Python)
  - Manages RESTful data serving, task orchestration, and high-performance ingestion.
- **Enrichment Engine:** Background Tasks / Celery
  - A dedicated background service that enriches sparse company profiles with targeted scraping and inference.

## The Dual-Feed Radar

The dashboard is powered by a "Dual-Feed" data pipeline:

1. **Feed 1: SEC EDGAR Form D Filings:** Regular, automated ingestion of Form D filings capturing very early-stage capital raises often missed by standard databases.
2. **Feed 2: SignalBase Apify API:** Aggregated external data providing real-time hiring bursts and tracked funding announcements.

Both feeds converge in our backend where data is normalized into a unified `Signal` model and streamed to the frontend radar component.

## The Enrichment Agent

When the Dual-Feed pipeline identifies a new entity, the **Enrichment Agent** is triggered:
1. **Discovery:** Conducts a broad semantic search using the raw company name to retrieve its canonical domain.
2. **Targeted Scraping:** Explores the domain specifically for developer-oriented pages (`/api`, `/docs`, `/developer`).
3. **Classification:** Analyzes extracted technical documentation to tag the company with precise sub-sectors (e.g., `Ledgering`, `KYC`, `Payment Rails`).

## Setup Requirements

Installation instructions and environment setup will be added here pending full codebase generation. Components expected:
- Python 3.10+
- Node.js 18+
- PostgreSQL or SQLite
- OpenAI / LLM API Key (for enrichment classification)
- Apify API Key

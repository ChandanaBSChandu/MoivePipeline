# Movie Data Pipeline

A complete ETL pipeline that processes movie data from CSV files, transforms it, and loads it into a SQLite database for analytical queries.

## Project Overview

This project demonstrates a full data engineering pipeline:
- *Extract*: Data from MovieLens CSV files
- *Transform*: Clean, enrich, and structure the data
- *Load*: Store in SQLite database
- *Analyze*: Run business intelligence queries

## Project Structure
movie-data-pipeline/
├── data/ # Source data files
│ ├── movies.csv # Movie metadata
│ └── ratings.csv # User ratings
├── etl.py # Main ETL pipeline (with API integration)
├── etl_no_api.py # ETL without external API dependencies
├── schema.sql # Database schema definition
├── queries.sql # Analytical SQL queries
├── run_queries.py # Python script to execute queries
├── requirements.txt # Python dependencies
├── .env # Environment variables (API keys)
├── movies.db # SQLite database (generated)
└── README.md # Project documentation

## Quick Start

### Prerequisites
- Python 3.8+
- VS Code (recommended)

### Installation

1. Clone and setup environment:
   ```bash
   # Create virtual environment
   python -m venv venv
   venv\Scripts\activate  # Windows

2.Install dependencies:
  pip install -r requirements.txt

3.Run the ETL pipeline:
  python etl_no_api.py

4.Execute analytical queries:
  python run_queries.py

Database Schema:
The pipeline creates 3 main tables:
1.movies - Movie details (title, year, director, etc.)
2.ratings - User ratings for movies
3.genres - Normalized movie genres

Analytical Queries:
1.The project answers these business questions:
2.Which movie has the highest average rating?
3.What are the top 5 highest-rated genres?
4.Which director has the most movies in the dataset?
5.What is the average rating trend by release year?

Technical Features:
Idempotent ETL: Can be run multiple times safely
Error Handling: Robust error handling and logging
Data Validation: Type checking and missing value handling
Modular Design: Separate extraction, transformation, loading phases
API Ready: Architecture supports OMDb API integration

Results:
Processed: 9,742 movies
Processed: 100,836 ratings
Created: 22,050 genre entries
Database: SQLite with full analytical capabilities

Future Enhancements:
Integrate OMDb API for movie enrichment
Add unit tests
Implement incremental loading
Add data validation framework
Create dashboard visualization

## Step 4: Test Everything End-to-End

Run this complete test sequence:

```cmd
# 1. Check project status
python final_check.py

# 2. Run queries to verify data
python run_queries.py

# 3. Quick file verification
python check_files.py
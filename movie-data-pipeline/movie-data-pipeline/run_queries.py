# run_queries.py
import sqlalchemy
import pandas as pd

engine = sqlalchemy.create_engine('sqlite:///movies.db')

print("=== Running Analytical Queries ===\n")

print("1. Movie with highest average rating:")
query1 = """
SELECT m.title, AVG(r.rating) as avg_rating
FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
GROUP BY m.movie_id, m.title
ORDER BY avg_rating DESC
LIMIT 5;
"""
result1 = pd.read_sql(query1, engine)
print(result1)
print()

print("2. Top 5 genres by average rating:")
query2 = """
SELECT g.genre, AVG(r.rating) as avg_rating
FROM genres g
JOIN ratings r ON g.movie_id = r.movie_id
GROUP BY g.genre
ORDER BY avg_rating DESC
LIMIT 5;
"""
result2 = pd.read_sql(query2, engine)
print(result2)
print()

print("3. Director with most movies:")
query3 = """
SELECT director, COUNT(*) as movie_count
FROM movies
WHERE director != 'N/A'
GROUP BY director
ORDER BY movie_count DESC
LIMIT 5;
"""
result3 = pd.read_sql(query3, engine)
print(result3)
print()

print("4. Average rating by year (first 10 years):")
query4 = """
SELECT m.year, AVG(r.rating) as avg_rating
FROM movies m
JOIN ratings r ON m.movie_id = r.movie_id
WHERE m.year IS NOT NULL
GROUP BY m.year
ORDER BY m.year
LIMIT 10;
"""
result4 = pd.read_sql(query4, engine)
print(result4)

print("\n=== All queries completed! ===")
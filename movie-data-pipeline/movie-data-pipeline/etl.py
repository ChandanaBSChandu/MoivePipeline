import pandas as pd
import sqlalchemy
import requests
import time
import os
from dotenv import load_dotenv
import re

load_dotenv()

class MovieDataPipeline:
    def _init_(self):
        # Database setup (SQLite) - FIXED: Initialize engine here
        self.engine = sqlalchemy.create_engine('sqlite:///movies.db')
        self.omdb_api_key = os.getenv('OMDB_API_KEY')
        self.base_omdb_url = "http://www.omdbapi.com/"
        print("Database engine initialized")
        
    def setup_database(self):
        """Create database tables"""
        try:
            with open('schema.sql', 'r') as file:
                schema = file.read()

            statements = schema.split(';')
            
            with self.engine.connect() as conn:
                for statement in statements:
                    if statement.strip():
                        conn.execute(sqlalchemy.text(statement + ';'))
                conn.commit()
            print("Database tables created successfully!")
        except Exception as e:
            print(f"Error creating database: {e}")
    
    def extract_csv_data(self):
        """Extract data from CSV files"""
        try:
            movies_df = pd.read_csv('data/movies.csv')
            print(f"Loaded {len(movies_df)} movies from CSV")

            ratings_df = pd.read_csv('data/ratings.csv')
            print(f"Loaded {len(ratings_df)} ratings from CSV")
            
            return movies_df, ratings_df
            
        except FileNotFoundError:
            print("CSV files not found. Please ensure movies.csv and ratings.csv are in the data/ folder")
            print("Download from: https://grouplens.org/datasets/movielens/latest/")
            return None, None
    
    def clean_movie_title(self, title):
        """Clean movie title and extract year"""
        try:

            title_clean = re.sub(r'\s*\(\d{4}\)\s*$', '', str(title))
            
            year_match = re.search(r'\((\d{4})\)', str(title))
            year = int(year_match.group(1)) if year_match else None
            
            return title_clean, year
        except:
            return str(title), None
    
    def fetch_omdb_data(self, movie_title, movie_id, year=None):
        """Fetch additional movie data from OMDb API"""
        if not self.omdb_api_key or self.omdb_api_key == 'your_api_key_here':
            print("OMDb API key not configured. Please get API key from http://www.omdbapi.com/ and add to .env file")
            return None

        clean_title, _ = self.clean_movie_title(movie_title)
        
        params = {
            'apikey': self.omdb_api_key,
            't': clean_title,
            'type': 'movie'
        }
        
        if year:
            params['y'] = year
        
        try:
            print(f"Fetching data for: {clean_title}")
            response = requests.get(self.base_omdb_url, params=params)
            data = response.json()
            
            if data.get('Response') == 'True':
                return {
                    'movie_id': movie_id,
                    'director': data.get('Director', 'N/A'),
                    'plot': data.get('Plot', 'N/A'),
                    'box_office': data.get('BoxOffice', 'N/A'),
                    'imdb_rating': pd.to_numeric(data.get('imdbRating', 0), errors='coerce'),
                    'runtime': data.get('Runtime', 'N/A'),
                    'imdb_id': data.get('imdbID', 'N/A')
                }
            else:
                print(f"Movie not found in OMDb: {clean_title} - {data.get('Error', 'Unknown error')}")
                return None
                
        except requests.RequestException as e:
            print(f"API request failed for {clean_title}: {e}")
            return None

        time.sleep(0.2)
    
    def transform_data(self, movies_df, ratings_df):
        """Transform and clean the data"""
        movies_clean = movies_df.copy()
        
        title_year_data = movies_clean['title'].apply(self.clean_movie_title)
        movies_clean['clean_title'] = title_year_data.apply(lambda x: x[0])
        movies_clean['year'] = title_year_data.apply(lambda x: x[1])
        
        movies_clean['genres'] = movies_clean['genres'].fillna('Unknown')
        
        movies_clean = movies_clean.rename(columns={'movieId': 'movie_id'})
        
        print("Fetching additional movie data from OMDb API...")
        omdb_data = []
        
        test_movies = movies_clean.head(20)
        
        for _, movie in test_movies.iterrows():
            omdb_info = self.fetch_omdb_data(movie['title'], movie['movie_id'], movie['year'])
            if omdb_info:
                omdb_data.append(omdb_info)
            else:
                
                omdb_data.append({
                    'movie_id': movie['movie_id'],
                    'director': 'N/A',
                    'plot': 'N/A',
                    'box_office': 'N/A',
                    'imdb_rating': 0.0,
                    'runtime': 'N/A',
                    'imdb_id': 'N/A'
                })
        
        omdb_df = pd.DataFrame(omdb_data)

        movies_enriched = pd.merge(movies_clean, omdb_df, on='movie_id', how='left')
  
        ratings_clean = ratings_df.copy()
        ratings_clean = ratings_clean.rename(columns={'movieId': 'movie_id', 'userId': 'user_id'})
        ratings_clean['rating'] = pd.to_numeric(ratings_clean['rating'], errors='coerce')
        ratings_clean = ratings_clean.dropna(subset=['rating'])

        movies_enriched['decade'] = movies_enriched['year'].apply(lambda x: (x // 10) * 10 if pd.notna(x) else None)
        
        print("Data transformation completed!")
        return movies_enriched, ratings_clean
    
    def load_data(self, movies_df, ratings_df):
        """Load data into database"""
        try:
            movies_df.to_sql('movies', self.engine, if_exists='replace', index=False)
            print(f"Loaded {len(movies_df)} movies into database")
            
            ratings_df.to_sql('ratings', self.engine, if_exists='replace', index=False)
            print(f"Loaded {len(ratings_df)} ratings into database")
            
            genres_data = []
            for _, movie in movies_df.iterrows():
                if pd.notna(movie['genres']):
                    for genre in str(movie['genres']).split('|'):
                        if genre.strip() and genre.strip() != '(no genres listed)':
                            genres_data.append({
                                'movie_id': movie['movie_id'],
                                'genre': genre.strip()
                            })
            
            if genres_data:
                genres_df = pd.DataFrame(genres_data)
                genres_df.to_sql('genres', self.engine, if_exists='replace', index=False)
                print(f"Loaded {len(genres_df)} genre entries into database")
            
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def run_pipeline(self):
        """Run the complete ETL pipeline"""
        print("Starting Movie Data Pipeline...")

        self.setup_database()

        movies_df, ratings_df = self.extract_csv_data()
        if movies_df is None:
            return

        movies_transformed, ratings_transformed = self.transform_data(movies_df, ratings_df)

        self.load_data(movies_transformed, ratings_transformed)
        
        print("Pipeline completed successfully!")
        print(f"Database file created: movies.db")

if __name__ == "__main__":
    pipeline = MovieDataPipeline()
    pipeline.run_pipeline()
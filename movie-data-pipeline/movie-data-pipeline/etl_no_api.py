# etl_no_api.py - Modified version that works without API
import pandas as pd
import sqlalchemy
import re

class MovieDataPipeline:
    def __init__(self):

        self.engine = sqlalchemy.create_engine('sqlite:///movies.db')
        print("Database engine initialized")
        
    def setup_database(self):
        """Create database tables"""
        try:
            with open('schema.sql', 'r') as file:
                schema = file.read()
            
           
            statements = [stmt.strip() for stmt in schema.split(';') if stmt.strip()]
            
            with self.engine.begin() as conn:
                for statement in statements:
                    if statement:  # Check if statement is not empty
                        conn.execute(sqlalchemy.text(statement))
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
            
        except FileNotFoundError as e:
            print(f"CSV files not found: {e}")
            return None, None
        except Exception as e:
            print(f"Error reading CSV files: {e}")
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
    
    def transform_data(self, movies_df, ratings_df):
        """Transform and clean the data without API"""
        print("Starting data transformation...")
        
       
        movies_clean = movies_df.copy()
        
       
        print("Extracting title and year information...")
        title_year_data = movies_clean['title'].apply(self.clean_movie_title)
        movies_clean['clean_title'] = title_year_data.apply(lambda x: x[0])
        movies_clean['year'] = title_year_data.apply(lambda x: x[1])
        
       
        movies_clean['genres'] = movies_clean['genres'].fillna('Unknown')
        
        
        movies_clean = movies_clean.rename(columns={'movieId': 'movie_id'})
        
       
        print("Adding placeholder data for API fields...")
        movies_clean['director'] = 'N/A (API Not Available)'
        movies_clean['plot'] = 'N/A (API Not Available)'
        movies_clean['box_office'] = 'N/A'
        movies_clean['imdb_rating'] = 0.0
        movies_clean['runtime'] = 'N/A'
        movies_clean['imdb_id'] = 'N/A'
        
       
        print("Cleaning ratings data...")
        ratings_clean = ratings_df.copy()
        ratings_clean = ratings_clean.rename(columns={'movieId': 'movie_id', 'userId': 'user_id'})
        ratings_clean['rating'] = pd.to_numeric(ratings_clean['rating'], errors='coerce')
        ratings_clean = ratings_clean.dropna(subset=['rating'])
        
        
        print("Creating additional features...")
        movies_clean['decade'] = movies_clean['year'].apply(lambda x: (x // 10) * 10 if pd.notna(x) else None)
        
        print("Data transformation completed! (Without API data)")
        return movies_clean, ratings_clean
    
    def load_data(self, movies_df, ratings_df):
        """Load data into database"""
        try:
            print("Loading data into database...")
            
           
            movies_df.to_sql('movies', self.engine, if_exists='replace', index=False)
            print(f" Loaded {len(movies_df)} movies into database")
            
            ratings_df.to_sql('ratings', self.engine, if_exists='replace', index=False)
            print(f" Loaded {len(ratings_df)} ratings into database")
        
            print("Creating genres table...")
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
                print(f" Loaded {len(genres_df)} genre entries into database")
            else:
                print(" No genre data to load")
            
            print(" All data loaded successfully!")
            
        except Exception as e:
            print(f" Error loading data: {e}")
            import traceback
            traceback.print_exc()
    
    def run_pipeline(self):
        """Run the complete ETL pipeline without API"""
        print("=" * 50)
        print("Starting Movie Data Pipeline (Without API)...")
        print("=" * 50)
      
        print("\nStep 1: Setting up database...")
        self.setup_database()
    
        print("\nStep 2: Extracting data from CSV files...")
        movies_df, ratings_df = self.extract_csv_data()
        if movies_df is None or ratings_df is None:
            print(" Failed to extract data. Exiting.")
            return
 
        print("\nStep 3: Transforming and cleaning data...")
        movies_transformed, ratings_transformed = self.transform_data(movies_df, ratings_df)

        print("\nStep 4: Loading data into database...")
        self.load_data(movies_transformed, ratings_transformed)
        
        print("\n" + "=" * 50)
        print(" Pipeline completed successfully! (Using only CSV data)")
        print("=" * 50)
        print(f" Database file created: movies.db")
        print(f" Movies processed: {len(movies_transformed)}")
        print(f" Ratings processed: {len(ratings_transformed)}")

if __name__ == "__main__":
    pipeline = MovieDataPipeline()
    pipeline.run_pipeline()
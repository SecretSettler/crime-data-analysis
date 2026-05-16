#!/usr/bin/env python3
"""
Crime Data Analysis Script
Analyzes local crime data to calculate average age of robbery suspects (2016-2021)
and identify most frequent robbery locations.
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

def load_crime_data(filepath):
    """
    Load crime data from various file formats.
    Supports CSV, Excel, JSON formats.
    """
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}")
        print("Please ensure the crime data file exists in the specified location.")
        return None
    
    file_ext = os.path.splitext(filepath)[1].lower()
    
    try:
        if file_ext == '.csv':
            df = pd.read_csv(filepath)
        elif file_ext in ['.xlsx', '.xls']:
            df = pd.read_excel(filepath)
        elif file_ext == '.json':
            df = pd.read_json(filepath)
        else:
            print(f"Error: Unsupported file format: {file_ext}")
            print("Supported formats: CSV, Excel (.xlsx, .xls), JSON")
            return None
        
        print(f"Successfully loaded data from {filepath}")
        print(f"Dataset shape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        return df
        
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def analyze_robbery_data(df, crime_type_column='crime_type', 
                         age_column='suspect_age', 
                         location_column='location',
                         date_column='date'):
    """
    Analyze robbery data to calculate average suspect age and most frequent locations.
    """
    print("\n" + "="*60)
    print("ROBBERY DATA ANALYSIS (2016-2021)")
    print("="*60)
    
    # Check if required columns exist
    required_columns = [crime_type_column, age_column, location_column, date_column]
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        print(f"Error: Missing required columns: {missing_columns}")
        print(f"Available columns: {list(df.columns)}")
        return
    
    # Convert date column to datetime if it's not already
    if not pd.api.types.is_datetime64_any_dtype(df[date_column]):
        try:
            df[date_column] = pd.to_datetime(df[date_column])
        except Exception as e:
            print(f"Error converting date column: {e}")
            return
    
    # Filter for robbery incidents
    robbery_mask = df[crime_type_column].str.contains('robbery', case=False, na=False)
    robbery_data = df[robbery_mask].copy()
    
    if robbery_data.empty:
        print("No robbery incidents found in the dataset.")
        return
    
    print(f"Total robbery incidents found: {len(robbery_data)}")
    
    # Filter for years 2016-2021
    robbery_data['year'] = robbery_data[date_column].dt.year
    year_mask = (robbery_data['year'] >= 2016) & (robbery_data['year'] <= 2021)
    robbery_2016_2021 = robbery_data[year_mask]
    
    if robbery_2016_2021.empty:
        print("No robbery incidents found between 2016-2021.")
        return
    
    print(f"Robbery incidents between 2016-2021: {len(robbery_2016_2021)}")
    
    # Calculate average age of suspects
    # Handle missing age values
    age_data = robbery_2016_2021[age_column].dropna()
    
    if age_data.empty:
        print("No age data available for robbery suspects (2016-2021).")
    else:
        average_age = age_data.mean()
        median_age = age_data.median()
        min_age = age_data.min()
        max_age = age_data.max()
        
        print("\n" + "-"*40)
        print("SUSPECT AGE ANALYSIS (2016-2021)")
        print("-"*40)
        print(f"Average age: {average_age:.1f} years")
        print(f"Median age: {median_age:.1f} years")
        print(f"Age range: {min_age:.0f} to {max_age:.0f} years")
        print(f"Number of suspects with age data: {len(age_data)}")
    
    # Identify most frequent locations
    location_counts = robbery_2016_2021[location_column].value_counts().head(10)
    
    print("\n" + "-"*40)
    print("TOP 10 MOST FREQUENT ROBBERY LOCATIONS (2016-2021)")
    print("-"*40)
    
    if location_counts.empty:
        print("No location data available.")
    else:
        for i, (location, count) in enumerate(location_counts.items(), 1):
            percentage = (count / len(robbery_2016_2021)) * 100
            print(f"{i:2d}. {location}: {count} incidents ({percentage:.1f}%)")
        
        most_frequent_location = location_counts.index[0]
        most_frequent_count = location_counts.iloc[0]
        most_frequent_percentage = (most_frequent_count / len(robbery_2016_2021)) * 100
        
        print("\n" + "="*60)
        print("SUMMARY")
        print("="*60)
        print(f"Most frequent robbery location (2016-2021): {most_frequent_location}")
        print(f"Number of robberies at this location: {most_frequent_count}")
        print(f"Percentage of all robberies: {most_frequent_percentage:.1f}%")
        
        if not age_data.empty:
            print(f"Average age of robbery suspects (2016-2021): {average_age:.1f} years")
    
    return {
        'average_age': average_age if not age_data.empty else None,
        'most_frequent_location': most_frequent_location if not location_counts.empty else None,
        'location_counts': location_counts.to_dict() if not location_counts.empty else {},
        'robbery_count': len(robbery_2016_2021)
    }

def create_sample_data():
    """
    Create sample crime data for demonstration purposes.
    """
    print("Creating sample crime data for demonstration...")
    
    np.random.seed(42)
    n_records = 1000
    
    # Generate sample data
    crime_types = ['Robbery', 'Burglary', 'Assault', 'Theft', 'Vandalism', 'Drug Offense']
    locations = ['Downtown', 'Northside', 'Southside', 'East End', 'West District', 
                 'Central Plaza', 'University Area', 'Industrial Zone', 'Residential District']
    
    data = {
        'incident_id': range(1, n_records + 1),
        'crime_type': np.random.choice(crime_types, n_records, p=[0.2, 0.25, 0.15, 0.25, 0.1, 0.05]),
        'suspect_age': np.random.normal(28, 8, n_records).clip(16, 65),
        'location': np.random.choice(locations, n_records),
        'date': pd.date_range('2015-01-01', '2022-12-31', periods=n_records),
        'time': pd.to_datetime([f"{np.random.randint(0, 24):02d}:{np.random.randint(0, 60):02d}" 
                               for _ in range(n_records)]).time
    }
    
    # Add some missing values
    data['suspect_age'][np.random.choice(n_records, 50, replace=False)] = np.nan
    
    df = pd.DataFrame(data)
    
    # Save sample data
    sample_file = 'sample_crime_data.csv'
    df.to_csv(sample_file, index=False)
    print(f"Sample data saved to: {sample_file}")
    print(f"Sample data shape: {df.shape}")
    
    return df

def main():
    """
    Main function to run the crime data analysis.
    """
    print("CRIME DATA ANALYSIS TOOL")
    print("="*60)
    
    # Check for command line arguments
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
        print(f"Loading data from: {data_file}")
        df = load_crime_data(data_file)
    else:
        # Try to find crime data files in current directory
        data_files = []
        for ext in ['.csv', '.xlsx', '.xls', '.json']:
            data_files.extend([f for f in os.listdir('.') if f.endswith(ext)])
        
        if data_files:
            print(f"Found data files: {data_files}")
            # Use the first data file found
            data_file = data_files[0]
            print(f"Using data file: {data_file}")
            df = load_crime_data(data_file)
        else:
            print("No crime data files found in current directory.")
            print("Creating sample data for demonstration...")
            df = create_sample_data()
    
    if df is not None:
        # Analyze the data
        results = analyze_robbery_data(
            df,
            crime_type_column='crime_type',
            age_column='suspect_age',
            location_column='location',
            date_column='date'
        )
        
        # Save results to file
        if results:
            with open('robbery_analysis_results.txt', 'w') as f:
                f.write("ROBBERY ANALYSIS RESULTS (2016-2021)\n")
                f.write("="*60 + "\n\n")
                
                if results['average_age'] is not None:
                    f.write(f"Average age of robbery suspects: {results['average_age']:.1f} years\n\n")
                
                if results['most_frequent_location'] is not None:
                    f.write(f"Most frequent robbery location: {results['most_frequent_location']}\n")
                    f.write(f"Total robberies analyzed: {results['robbery_count']}\n\n")
                    
                    f.write("Top robbery locations:\n")
                    for location, count in results['location_counts'].items():
                        percentage = (count / results['robbery_count']) * 100
                        f.write(f"  - {location}: {count} incidents ({percentage:.1f}%)\n")
            
            print(f"\nResults saved to: robbery_analysis_results.txt")
    
    print("\nAnalysis complete!")

if __name__ == "__main__":
    main()
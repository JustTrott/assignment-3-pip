# The Bazinga-Meter - Main Orchestration Script
"""
Main script for The Bazinga-Meter project.
This script orchestrates the entire AI pipeline for analyzing The Big Bang Theory episodes.
"""

import os
import time
import re
import sys
import argparse
import kagglehub
import pandas as pd
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from dotenv import load_dotenv
from concurrent.futures import ThreadPoolExecutor, as_completed
from deepseek_enrichment import analyze_episode_humor

# Load environment variables from .env file
load_dotenv()
TRANSCRIPT_BASE_URL = "https://bigbangtrans.wordpress.com"


def download_kaggle_dataset():
    """
    Download the Big Bang Theory dataset from Kaggle.

    Returns:
        str: Path to the downloaded dataset directory
    """
    print("📥 Downloading Big Bang Theory dataset from Kaggle...")

    try:
        path = kagglehub.dataset_download(
            "thedevastator/big-bang-theory-ratings-viewership"
        )
        print(f"✅ Dataset downloaded to: {path}")
        return path
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        return None


def load_bbt_data(dataset_path):
    """
    Load the Big Bang Theory IMDB CSV file from the downloaded dataset.

    Args:
        dataset_path (str): Path to the downloaded dataset directory

    Returns:
        pd.DataFrame: Loaded DataFrame with episode data
    """
    if not dataset_path:
        print("❌ No dataset path provided")
        return None

    dataset_dir = Path(dataset_path)
    target_file = dataset_dir / "Big Bang Theory_IMDB.csv"

    if not target_file.exists():
        print(f"❌ Big Bang Theory_IMDB.csv file not found at {target_file}")
        return None

    try:
        df = pd.read_csv(target_file)
        if "Unnamed: 0" in df.columns:
            df = df.drop(columns=["Unnamed: 0"])
        # Transcript for episode 0 is not available
        df = df[df["Episode Number"] != 0].copy()
        print(f"✅ Loaded {len(df)} episodes from Big Bang Theory_IMDB.csv")

        return df
    except Exception as e:
        print(f"❌ Error loading CSV file: {e}")
        return None


def save_raw_data(df, output_path="data/raw/bbt_ratings.csv"):
    """
    Save the raw episode data to the specified path.

    Args:
        df (pd.DataFrame): DataFrame containing episode data
        output_path (str): Path where to save the CSV file
    """
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    try:
        df.to_csv(output_path, index=False)
        print(f"✅ Raw data saved to: {output_path}")
    except Exception as e:
        print(f"❌ Error saving raw data: {e}")


def scrape_episode_links():
    """
    Scrape the actual episode links from the homepage.

    Returns:
        dict: Dictionary mapping (season, episode_num) to URL
    """
    print("🔗 Scraping episode links from homepage...")

    base_url = TRANSCRIPT_BASE_URL
    episode_links = {}

    try:
        response = requests.get(base_url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        # Find the pages widget containing episode links
        pages_widget = soup.find("div", {"id": "pages-2"})
        if not pages_widget:
            print("❌ Could not find pages widget on homepage")
            return episode_links

        # Extract all episode links
        links = pages_widget.find_all("a")

        for link in links:
            href = link.get("href", "")
            text = link.get_text(strip=True)

            # Skip non-episode links
            if not href or "series-" not in href or "episode-" not in href:
                continue

            # Extract season and episode number from text
            # Format: "Series XX Episode XX – Title"
            match = re.search(r"Series\s+(\d+)\s+Episode\s+(\d+)", text)
            if match:
                season = int(match.group(1))
                episode_num = int(match.group(2))
                episode_links[(season, episode_num)] = href

        print(f"✅ Scraped {len(episode_links)} episode links from homepage")
        return episode_links

    except Exception as e:
        print(f"❌ Error scraping episode links: {e}")
        return episode_links


def get_episode_url(season, episode_num, episode_links):
    """
    Get the URL for a specific episode from the scraped links.

    Args:
        season (int): Season number
        episode_num (int): Episode number
        episode_links (dict): Dictionary of episode links

    Returns:
        str: URL for the episode transcript or None if not found
    """
    return episode_links.get((season, episode_num))


def clean_transcript_text(text):
    """
    Clean the transcript text by removing HTML artifacts and formatting.

    Args:
        text (str): Raw transcript text

    Returns:
        str: Cleaned transcript text
    """
    # Remove HTML tags
    text = re.sub(r"<[^>]+>", "", text)

    # Clean up extra whitespace
    text = re.sub(r"\n\s*\n", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    # Remove empty lines
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    return "\n".join(lines)


def scrape_episode_transcript(
    season, episode_num, title, episode_links, delay=1.0
):
    """
    Scrape the transcript for a specific episode.

    Args:
        season (int): Season number
        episode_num (int): Episode number
        title (str): Episode title
        episode_links (dict): Dictionary of episode links
        delay (float): Delay between requests in seconds

    Returns:
        str: Episode transcript text or None if failed
    """
    url = get_episode_url(season, episode_num, episode_links)
    if not url:
        print(f"❌ No URL found for S{season:02d}E{episode_num:02d}: {title}")
        return None

    print(
        f"📄 Scraping transcript for S{season:02d}E{episode_num:02d}: {title}"
    )

    try:
        # Add delay to be respectful to the website
        time.sleep(delay)

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")

        content_div = soup.find("div", class_="entrytext")
        if not content_div:
            print(f"❌ Could not find transcript content for {title}")
            return None

        # Extract text and clean it
        transcript_text = content_div.get_text()
        cleaned_text = clean_transcript_text(transcript_text)

        if (
            len(cleaned_text.strip()) < 100
        ):  # Check if we got meaningful content
            print(f"⚠️  Very short transcript for {title}, might be incomplete")

        print(
            f"✅ Successfully scraped transcript for {title} ({len(cleaned_text)} chars)"
        )
        return cleaned_text

    except requests.exceptions.RequestException as e:
        print(f"❌ Network error scraping {title}: {e}")
        return None
    except Exception as e:
        print(f"❌ Error scraping {title}: {e}")
        return None


def process_single_episode(row, episode_links, humor_preference, delay=1.0):
    """
    Process a single episode: fetch transcript and analyze humor in one go.

    Args:
        row (pd.Series): Episode data row
        episode_links (dict): Dictionary of episode links
        humor_preference (str): User's humor preference
        delay (float): Delay between requests in seconds

    Returns:
        dict: Episode data with transcript and analysis results
    """
    season = int(row["Season"])
    episode_num = int(row["Episode Number"])
    title = row["Title"]

    print(f"📺 Processing S{season:02d}E{episode_num:02d}: {title}")

    # Step 1: Fetch transcript
    transcript = scrape_episode_transcript(
        season, episode_num, title, episode_links, delay
    )

    # Step 2: Analyze humor if transcript is available
    bazinga_score = None
    funniest_moment = None

    if transcript:
        print(
            f"🤖 Analyzing humor for S{season:02d}E{episode_num:02d}: {title}"
        )
        result = analyze_episode_humor(transcript, humor_preference)
        bazinga_score = result["bazinga_score"]
        funniest_moment = result["funniest_moment"]
    else:
        print(
            f"⏭️  No transcript available for S{season:02d}E{episode_num:02d}: {title}"
        )

    # Return episode data with results
    episode_data = row.to_dict()
    episode_data["transcript"] = transcript
    episode_data["bazinga_score"] = bazinga_score
    episode_data["funniest_moment"] = funniest_moment

    return episode_data


def process_episodes_parallel(df, humor_preference, delay=1.0, max_workers=3):
    """
    Process episodes in parallel: fetch transcript and analyze humor for each episode.

    Args:
        df (pd.DataFrame): DataFrame containing episode data
        humor_preference (str): User's humor preference
        delay (float): Delay between requests in seconds
        max_workers (int): Maximum number of parallel workers

    Returns:
        pd.DataFrame: DataFrame with added transcript, bazinga_score, and funniest_moment columns
    """
    print(f"🕷️  Starting parallel processing for {len(df)} episodes...")
    print(f"⏱️  Using {delay}s delay between requests to be respectful")
    print(f"🔄 Using {max_workers} parallel workers")

    # First, scrape the episode links from the homepage
    episode_links = scrape_episode_links()
    if not episode_links:
        print("❌ Failed to scrape episode links, cannot proceed")
        return df

    # Process episodes in parallel
    processed_episodes = []
    successful_count = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_episode = {
            executor.submit(
                process_single_episode,
                row,
                episode_links,
                humor_preference,
                delay,
            ): idx
            for idx, row in df.iterrows()
        }

        # Process completed tasks
        for future in as_completed(future_to_episode):
            try:
                episode_data = future.result()
                processed_episodes.append(episode_data)

                if episode_data["transcript"] is not None:
                    successful_count += 1

                # Progress indicator
                if len(processed_episodes) % 5 == 0:
                    print(
                        f"📊 Progress: {len(processed_episodes)}/{len(df)} episodes processed"
                    )

            except Exception as e:
                idx = future_to_episode[future]
                print(f"❌ Error processing episode {idx}: {e}")
                # Add failed episode with None values
                failed_episode = df.iloc[idx].to_dict()
                failed_episode["transcript"] = None
                failed_episode["bazinga_score"] = None
                failed_episode["funniest_moment"] = None
                processed_episodes.append(failed_episode)

    # Convert to DataFrame and sort by original index
    df_processed = pd.DataFrame(processed_episodes)
    df_processed = df_processed.sort_values("index")

    # Count successful analyses
    successful_analyses = sum(
        1 for score in df_processed["bazinga_score"] if score is not None
    )

    print("✅ Parallel processing complete:")
    print(f"   - Episodes with transcripts: {successful_count}/{len(df)}")
    print(f"   - Episodes with AI analysis: {successful_analyses}/{len(df)}")

    return df_processed


def save_transcripts(df, output_dir="data/raw/transcripts"):
    """
    Save individual transcript files and the combined data.

    Args:
        df (pd.DataFrame): DataFrame with transcript data
        output_dir (str): Directory to save transcript files
    """
    os.makedirs(output_dir, exist_ok=True)

    # Save individual transcript files
    for _, row in df.iterrows():
        if row["transcript"] is not None:
            season = int(row["Season"])
            episode_num = int(row["Episode Number"])
            filename = f"s{season:02d}e{episode_num:02d}_transcript.txt"
            filepath = os.path.join(output_dir, filename)

            try:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(row["transcript"])
            except Exception as e:
                print(f"❌ Error saving transcript {filename}: {e}")

    combined_path = "data/raw/bbt_episodes_with_transcripts.csv"
    try:
        df.to_csv(combined_path, index=False)
        print(f"✅ Combined data saved to: {combined_path}")
    except Exception as e:
        print(f"❌ Error saving combined data: {e}")


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="The Bazinga-Meter - Analyze Big Bang Theory episodes for humor"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Process all episodes (default: only first 3 episodes)",
    )
    return parser.parse_args()


def main():
    """Main function to orchestrate the Bazinga-Meter pipeline."""
    # Parse command line arguments
    args = parse_arguments()

    print("🚀 Welcome to The Bazinga-Meter!")
    print("Analyzing The Big Bang Theory episodes for humor...")

    if args.all:
        print("📺 Processing ALL episodes (--all flag detected)")
    else:
        print(
            "📺 Processing first 3 episodes only (use --all for all episodes)"
        )

    # Step 1: Download dataset from Kaggle
    dataset_path = download_kaggle_dataset()

    if not dataset_path:
        print("❌ Failed to download dataset")
        return

    # Step 2: Load the Big Bang Theory IMDB data
    df = load_bbt_data(dataset_path)

    if df is None:
        print("❌ Failed to load dataset")
        return

    # Step 3: Save raw data
    save_raw_data(df)

    # Step 3.5: Filter episodes based on --all flag
    if not args.all:
        # Process only first 3 episodes of season 1 (excluding episode 0)
        df_filtered = df[
            (df["Season"] == 1) & (df["Episode Number"] <= 3)
        ].copy()
        print(
            f"\n🔍 Filtered to first 3 episodes of Season 1: {len(df_filtered)} episodes"
        )
    else:
        df_filtered = df.copy()
        print(f"\n🔍 Processing all episodes: {len(df_filtered)} episodes")

    # Display basic info about the dataset
    print("\n📊 Dataset Overview:")
    print(f"   - Total episodes: {len(df_filtered)}")
    print(f"   - Columns: {list(df_filtered.columns)}")
    print("   - First few rows:")
    print(df_filtered.head())

    # Get user's humor preference first
    print("\n" + "=" * 60)
    print("🎭 HUMOR PREFERENCE SETUP")
    print("=" * 60)
    print("What kind of humor do you enjoy?")
    print(
        "Examples: 'physics jokes', 'sarcasm', 'awkward social situations', 'Sheldon's quirks'"
    )
    print("Press Enter for general analysis of all humor types")
    print("=" * 60)

    user_humor_preference = input("\nYour humor preference: ").strip()

    if not user_humor_preference:
        print("🎭 Using general humor analysis")
    else:
        print(f"🎭 Focusing on: '{user_humor_preference}'")

    # Step 4: Process episodes in parallel (transcript + humor analysis)
    print("\n🕷️  Starting parallel episode processing...")
    df_enriched = process_episodes_parallel(
        df_filtered, user_humor_preference, delay=1.0, max_workers=3
    )

    # Step 5: Save transcripts and enriched data
    save_transcripts(df_enriched)

    # Step 7: Save final enriched data (excluding transcript column)
    final_output_path = "data/enriched/bbt_bazinga_scores.csv"
    os.makedirs(os.path.dirname(final_output_path), exist_ok=True)

    try:
        # Create a copy without the transcript column for the final output
        df_final = df_enriched.drop(columns=["transcript"])
        # Sort by index field before saving
        df_final = df_final.sort_values("index")
        df_final.to_csv(final_output_path, index=False)
        print(f"✅ Final enriched data saved to: {final_output_path}")
        print("   (Transcript column excluded from final output)")
    except Exception as e:
        print(f"❌ Error saving final data: {e}")

    # Display final info
    successful_transcripts = sum(
        1 for t in df_enriched["transcript"] if t is not None
    )
    successful_analyses = sum(
        1 for score in df_enriched["bazinga_score"] if score is not None
    )

    print("\n📊 Final Results:")
    print(
        f"   - Episodes analysed: {successful_transcripts}/{len(df_filtered)}"
    )
    print("   - Individual transcript files saved to: data/raw/transcripts/")
    print(
        "   - Combined data saved to: data/raw/bbt_episodes_with_transcripts.csv"
    )
    print(f"   - Final enriched data saved to: {final_output_path}")

    # Show sample results
    if successful_analyses > 0:
        print("\n🎯 Sample Bazinga Scores:")
        sample_data = df_enriched[df_enriched["bazinga_score"].notna()].head(3)
        for _, row in sample_data.iterrows():
            season_ep = f"S{row['Season']:02d}E{row['Episode Number']:02d}"
            title_score = f"{row['Title']} - Score: {row['bazinga_score']}"
            print(f"   {season_ep}: {title_score}")
            print(f"      Funniest: {row['funniest_moment'][:100]}...")


if __name__ == "__main__":
    main()

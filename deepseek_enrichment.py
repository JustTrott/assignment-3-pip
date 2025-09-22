# DeepSeek AI Enhancement Module
"""
AI enhancement module for The Bazinga-Meter project.
This module handles the DeepSeek AI integration for humor analysis.
It analyses the episode transcript and provides a bazinga score (how funny the episode is) and the funniest moment.
"""

import json
import os
import time
from openai import OpenAI


def create_deepseek_client():
    """
    Create and configure the DeepSeek OpenAI client.

    Returns:
        OpenAI: Configured client for DeepSeek API
    """
    # Get API key from environment variable
    api_key = os.getenv("DEEPSEEK_API_KEY")

    if not api_key:
        raise ValueError(
            "DEEPSEEK_API_KEY environment variable not set. "
            "Please set it in your .env file or environment."
        )

    if not api_key.startswith("sk-"):
        raise ValueError(
            "Invalid API key format. DeepSeek API keys should start with 'sk-'"
        )

    # DeepSeek API endpoint
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com",
    )
    return client


def build_humor_analysis_prompt(transcript, humor_preference=""):
    """
    Build the prompt for humor analysis based on user preference.

    Args:
        transcript (str): The cleaned episode transcript
        humor_preference (str): User's humor preference

    Returns:
        str: Formatted prompt for the AI
    """
    if humor_preference.strip():
        preference_text = (
            "based on a user's specific sense of humor. "
            + f"The user's preferred type of humor is: **`{humor_preference}`**."
        )
        analysis_focus = "representing the quality and quantity of humor related to the user's preference"
        funniest_moment_text = "that matches the user's preference."
    else:
        preference_text = "for its overall comedic value."
        analysis_focus = (
            "based on overall humor quality, timing, and comedic value"
        )
        funniest_moment_text = "in the episode"

    prompt = f"""You are a comedy analyst specializing in sitcoms. Your task is to analyze the episode {preference_text}

Analyze the following 'The Big Bang Theory' transcript with that preference in mind. Your task is to:
1.  Generate a **bazinga_score**, an integer from 1 (not funny) to 10 (hilarious), {analysis_focus}.
This is the 'Bazinga Score'.
2.  Identify the **funniest_moment**, a concise, one-sentence description of
the single best joke or exchange {funniest_moment_text}.

Provide the output ONLY as a JSON object with two keys: "bazinga_score" (an integer) and "funniest_moment" (a string).

Transcript:
"""
    prompt += transcript

    return prompt


def analyze_episode_humor(transcript, humor_preference="", max_retries=3):
    """
    Analyze episode transcript for humor using DeepSeek AI.

    Args:
        transcript (str): The cleaned episode transcript
        humor_preference (str): User's humor preference (e.g., 'physics jokes', 'sarcasm')
        max_retries (int): Maximum number of retry attempts

    Returns:
        dict: Dictionary containing 'bazinga_score' and 'funniest_moment'
    """
    if not transcript or len(transcript.strip()) < 100:
        print("⚠️  Skipping episode with insufficient transcript content")
        return {"bazinga_score": None, "funniest_moment": None}

    client = create_deepseek_client()
    prompt = build_humor_analysis_prompt(transcript, humor_preference)

    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "user", "content": prompt}],
                temperature=1.2,
                max_tokens=500,
            )

            # Extract the response content
            response_text = response.choices[0].message.content.strip()

            # Try to parse JSON response
            try:
                # Look for JSON in the response (it might be wrapped in markdown)
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif "```" in response_text:
                    json_start = response_text.find("```") + 3
                    json_end = response_text.find("```", json_start)
                    json_text = response_text[json_start:json_end].strip()
                else:
                    json_text = response_text

                result = json.loads(json_text)

                # Validate the response structure
                if "bazinga_score" in result and "funniest_moment" in result:
                    # Ensure bazinga_score is an integer between 1-10
                    score = int(result["bazinga_score"])
                    if 1 <= score <= 10:
                        print(f"✅ Analysis complete: Bazinga Score = {score}")
                        return {
                            "bazinga_score": score,
                            "funniest_moment": str(result["funniest_moment"]),
                        }
                    else:
                        print(f"⚠️  Invalid score {score}, retrying...")
                        continue
                else:
                    print(
                        "⚠️  Missing required fields in response, retrying..."
                    )
                    continue

            except json.JSONDecodeError as e:
                print(f"⚠️  JSON parsing error: {e}, retrying...")
                continue

        except Exception as e:
            print(f"❌ API error (attempt {attempt + 1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2**attempt)  # Exponential backoff
            continue

    print("❌ Failed to analyze episode after all retries")
    return {"bazinga_score": None, "funniest_moment": None}


def enrich_episodes_dataframe(df, humor_preference="", delay=0.4):
    """
    Enrich the episodes DataFrame with AI-generated humor analysis.

    Args:
        df (pandas.DataFrame): DataFrame containing episode data and transcripts
        humor_preference (str): User's humor preference
        delay (float): Delay between API calls in seconds

    Returns:
        pandas.DataFrame: Enriched DataFrame with bazinga_score and funniest_moment columns
    """
    print(f"🤖 Starting AI enrichment for {len(df)} episodes...")
    print(
        f"🎭 Humor preference: '{humor_preference}' (general analysis if empty)"
    )
    print(f"⏱️  Using {delay}s delay between API calls")

    bazinga_scores = []
    funniest_moments = []

    for idx, row in df.iterrows():
        season = int(row["Season"])
        episode_num = int(row["Episode Number"])
        title = row["Title"]
        transcript = row.get("transcript", "")

        print(f"\n📺 Analyzing S{season:02d}E{episode_num:02d}: {title}")

        if not transcript:
            print("⏭️  No transcript available, skipping...")
            bazinga_scores.append(None)
            funniest_moments.append(None)
            continue

        # Analyze the episode
        result = analyze_episode_humor(transcript, humor_preference)
        bazinga_scores.append(result["bazinga_score"])
        funniest_moments.append(result["funniest_moment"])

        # Add delay to be respectful to the API
        if idx < len(df) - 1:  # Don't delay after the last episode
            time.sleep(delay)

        # Progress indicator
        if (idx + 1) % 5 == 0:
            print(f"📊 Progress: {idx + 1}/{len(df)} episodes analyzed")

    # Add the new columns to the DataFrame
    df_enriched = df.copy()
    df_enriched["bazinga_score"] = bazinga_scores
    df_enriched["funniest_moment"] = funniest_moments

    # Count successful analyses
    successful_analyses = sum(
        1 for score in bazinga_scores if score is not None
    )
    print(
        f"\n✅ AI enrichment complete: {successful_analyses}/{len(df)} episodes analyzed"
    )

    return df_enriched

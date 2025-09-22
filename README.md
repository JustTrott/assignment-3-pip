# 🚀 The Bazinga-Meter

An AI pipeline that analyzes *The Big Bang Theory* episodes to generate humor ratings and identify the funniest moments, tailored to your personal humor preferences.

## Overview

The Bazinga-Meter uses DeepSeek AI to analyze episode transcripts and provide:
- **Bazinga Score**: A humor rating from 1-100 based on your preferences
- **Funniest Moment**: The single funniest moment or exchange in each episode

## Project Structure

```
project-name/
├── main.py                    # Main orchestration script
├── deepseek_enrichment.py    # AI enhancement module
├── data/
│   ├── raw/                  # Original data files
│   └── enriched/             # AI-enhanced data
├── examples/                 # Before/after comparisons
├── requirements.txt          # Python dependencies
├── README.md                 # This file
├── DEEPSEEK_USAGE.md         # DeepSeek API usage documentation
├── AI_USAGE.md              # AI usage logging
└── .gitignore               # Git ignore rules
```

## Features

- **Data Extraction**: Reads episode data from CSV and scrapes transcripts from bigbangtrans.wordpress.com
- **Data Transformation**: Cleans and merges episode data with transcript text
- **AI Enhancement**: Uses DeepSeek AI to analyze humor based on user preferences
- **Personalized Analysis**: Tailors humor analysis to your specific preferences (e.g., physics jokes, sarcasm, awkward situations)

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python main.py
```

The script will prompt you for your humor preferences and then analyze all episodes accordingly.

## Example Output

**Before (from `data/raw/`):**

| Title     | Season | Rating | Plot                              |
| :-------- | :----- | :----- | :-------------------------------- |
| The Pilot | 1      | 8.2    | A pair of brilliant physicists... |

**After (in `data/enriched/`):**

| Title     | Season | Rating | Plot                              | bazinga_score | funniest_moment                                                                                               |
| :-------- | :----- | :----- | :-------------------------------- | :------------- | :------------------------------------------------------------------------------------------------------------- |
| The Pilot | 1      | 8.2    | A pair of brilliant physicists... | 88             | Sheldon's attempt to calculate his share of the new couch results in a hilariously complex physics equation. |

## Requirements

- Python 3.8+
- DeepSeek API access
- Internet connection for web scraping

## License

This project is for educational purposes as part of the PIPADS assignment.

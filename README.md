# 🚀 The Bazinga-Meter: AI-Enhanced Big Bang Theory Episode Analyzer

An intelligent data pipeline that analyzes *The Big Bang Theory* episodes using web scraping, data processing, and AI-powered humor analysis to generate personalized "Bazinga Scores" and identify the funniest moments in each episode.

## Important!
This pipeline only analyses 231/279 of the episodes of the show, because the last few seasons' transcriptions are not on the transcription datasource. When I realised that they were missing, I was already in too deep.

## 📊 Project Overview

The Bazinga-Meter is an AI-enhanced ETL pipeline that:
- **Extracts** data from Kaggle datasets and web-scraped episode transcripts
- **Transforms** raw data using pandas for cleaning and processing
- **Enriches** episodes with AI-generated humor analysis using DeepSeek API
- **Loads** both raw and enriched data for analysis

## 🎯 Data Sources

### 1. **Kaggle Dataset** (API)
- **Source**: [Big Bang Theory Ratings & Viewership](https://www.kaggle.com/datasets/thedevastator/big-bang-theory-ratings-viewership)
- **Data**: Episode metadata including titles, ratings, air dates, plots, and IMDB scores
- **Extraction**: Automated download using `kagglehub` library

### 2. **Web Scraping** (Website)
- **Source**: [Big Bang Theory Transcripts](https://bigbangtrans.wordpress.com)
- **Data**: Full episode transcripts for humor analysis
- **Extraction**: BeautifulSoup-based web scraping with respectful rate limiting

### 3. **DeepSeek AI** (API)
- **Source**: DeepSeek API for intelligent humor analysis
- **Enhancement**: Generates personalized Bazinga Scores and identifies funniest moments

## 🤖 AI Enhancements

The project leverages DeepSeek AI to provide intelligent data enrichment:

### **Intelligent Humor Analysis**
- **Bazinga Score**: AI-generated humor rating (1-10 scale) based on user preferences
- **Funniest Moment**: AI-identified most humorous exchange or joke in each episode
- **Personalization**: Adapts analysis to user's specific humor preferences (e.g., "physics jokes", "sarcasm", "awkward social situations")

## 📁 Repository Structure

```
assignment-3-pip/
├── main.py                     # Main orchestration script
├── deepseek_enrichment.py      # AI enhancement module
├── data/
│   ├── raw/                    # Original data
│   │   ├── bbt_ratings.csv
│   │   ├── bbt_episodes_with_transcripts.csv
│   │   └── transcripts/        # Individual transcript files
│   └── enriched/               # AI-enhanced data
│       └── bbt_bazinga_scores.csv
├── examples/                   # Before/after comparisons
│   ├── bbt_bazinga_scores.csv
│   └── bbt_ratings_raw.csv
├── requirements.txt
├── README.md
├── DEEPSEEK_USAGE.md
├── AI_USAGE.md
└── .gitignore
```

## 🚀 Installation & Usage

### Prerequisites
- Python 3.8+
- Kaggle API credentials
- DeepSeek API key

### Setup
1. **Clone the repository**
   ```bash
   git clone https://github.com/JustTrott/assignment-3-pip.git
   cd assignment-3-pip
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   Create a `.env` file in the project root:
   ```env
   DEEPSEEK_API_KEY=your_deepseek_api_key_here
   ```

5. **Run the pipeline**
   ```bash
   # Process first 3 episodes (default)
   python main.py
   
   # Process all episodes
   python main.py --all
   ```

## 📈 Before vs. After Examples

### **Before (Raw Data, some fields omitted for clarity)**
| Title | Season | Rating | Plot |
|-------|--------|--------|------|
| Pilot | 1 | 8.3 | A pair of socially awkward theoretical physicists meet their new neighbor Penny... |

### **After (AI-Enhanced Data)**
| Title | Season | Rating | Plot | bazinga_score | funniest_moment |
|-------|--------|--------|------|---------------|-----------------|
| Pilot | 1 | 8.3 | A pair of socially awkward theoretical physicists meet their new neighbor Penny... | 9 | Sheldon explains the double-slit experiment to Leonard at the sperm bank, then reveals his only point is that 'it's a good idea for a tee-shirt.' |

## 🔧 Technical Features

### **Data Processing**
- **Parallel Processing**: Multi-threaded transcript scraping and AI analysis
- **Error Handling**: Robust error handling with retry mechanisms
- **Rate Limiting**: Respectful API usage with configurable delays
- **Data Validation**: Comprehensive data quality checks

### **AI Integration**
- **JSON Response Parsing**: Structured AI responses for reliable data extraction
- **Retry Logic**: Exponential backoff for failed API calls
- **Response Validation**: Ensures AI responses meet expected format
- **Cost Optimization**: Efficient API usage with minimal token consumption

## 📝 Output Files

### **Raw Data** (`data/raw/`)
- `bbt_ratings.csv`: Original episode metadata
- `bbt_episodes_with_transcripts.csv`: Combined data with transcripts
- `transcripts/`: Individual transcript files (s01e01_transcript.txt, etc.)

### **Enriched Data** (`data/enriched/`)
- `bbt_bazinga_scores.csv`: Final output with AI-generated humor analysis

### **Examples** (`examples/`)
- Sample data files for demonstration and comparison

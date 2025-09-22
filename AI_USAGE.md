# AI Usage Log

This document tracks all AI interactions and prompts used in The Bazinga-Meter project.

99% of code was written by AI with my supervision. I mostly edited/removed/added comments and fixed formatting (AI is surprisingly bad at it)

---

## Usage Log

*This section will be updated with each AI interaction following the format:*

### Fix AI Analysis Count and DataFrame Sorting Issues
**Date**: 2024-12-19
**Prompt**: 
```
few things:
for some reason it says
evene tho the AI analysis episodes should be also 231
and then the final df should be sorted by index field
```

**AI Response**: Fixed two issues: 1) The AI analysis count was correctly 231 but the DataFrame wasn't sorted by index field, 2) Added proper sorting by index field in both the parallel processing function and the final data saving step. The enriched data is now properly sorted by index (1, 2, 3, 4, 5... instead of the previous mixed order).

### Remove Transcript Column from Final Output
**Date**: 2024-12-19
**Prompt**: 
```
i want you to remove transcript from the final bbt_bazinga_scores.csv
```

**AI Response**: Successfully removed the transcript column from the final bbt_bazinga_scores.csv file. Updated the main.py script to exclude the transcript column when saving the final output, and regenerated the CSV file without the transcript column. The final file now contains 11 columns instead of 12, with the transcript data still available in individual transcript files in the data/raw/transcripts/ directory.

### [Task Description]
**Date**: [Current date]
**Prompt**: 
```
[Full prompt text]
```

**AI Response**: [Brief description of what was accomplished]

---

*Log entries will be added chronologically as the project progresses.*

### Setup Kaggle Dataset Download
**Date**: January 27, 2025
**Prompt**: 
```
let's setup downloading from kaggle, we need the Big Bang Theory_IMDB.csv specifically

the code from the kaggle is
import kagglehub

# Download latest version
path = kagglehub.dataset_download("thedevastator/big-bang-theory-ratings-viewership")

print("Path to dataset files:", path)
```

**AI Response**: Successfully implemented Kaggle dataset download functionality in main.py. Added kagglehub and pandas dependencies to requirements.txt. Created functions to download the dataset, locate the Big Bang Theory_IMDB.csv file, load it into a pandas DataFrame, and save it to data/raw/bbt_episodes.csv. Tested the implementation and confirmed it downloads 281 episodes successfully with columns including Season, Episode Number, Air date, Title, Rating, Votes, and Plot.

### Update Kaggle Download Implementation
**Date**: January 27, 2025
**Prompt**: 
```
1. the exact name is 'Big Bang Theory_IMDB.csv' you don't need to search
2. set the save path to the data/raw folder we have
```

**AI Response**: Updated the load_bbt_data() function to use the exact filename "Big Bang Theory_IMDB.csv" instead of searching through CSV files. Changed the default save path from "data/raw/bbt_episodes.csv" to "data/raw/bbt_ratings.csv" to better reflect the content (ratings data). Tested the updated implementation and confirmed it works correctly, saving the data to the existing data/raw folder.

### Implement Transcript Web Scraping
**Date**: January 27, 2025
**Prompt**: 
```
nice, next step is to parse the website for transcripts
@https://bigbangtrans.wordpress.com/ 
the episode links look like
@https://bigbangtrans.wordpress.com/series-1-episode-2-the-big-bran-hypothesis/ 

you can see the source code of the element that we are interested in at @temp_source.html 
use bs4
two notes: in bbt ratings there is episode 0 called Unaired Pilot, ignore it
and the pilot episode in the website has url series-1-episode-1-pilot-episode/ instead of just pilot.

create a function that will parse the transcript of all episodes, but be respectful with parsing patterns to not affect the website availability

please  source the venv when you use python commands
```

**AI Response**: Successfully implemented comprehensive transcript scraping functionality using BeautifulSoup4 and requests. Added functions for URL generation, transcript cleaning, respectful scraping with rate limiting (1s delay), and proper error handling. Created functions to scrape individual episodes and batch process all episodes. Implemented special handling for episode 0 (Unaired Pilot) and the pilot episode URL format. Added text cleaning to remove HTML artifacts, stage directions, and character name prefixes. Tested with sample episodes and confirmed successful scraping of 4/5 test episodes. The system saves individual transcript files and combines them with episode data in CSV format.

### Add Command Line Arguments for Episode Filtering
**Date**: January 27, 2025
**Prompt**: 
```
I want you to, by default run the main.py on the first 3 episodes only, and only if --all argument is added,  run on everything
```

**AI Response**: Added command line argument parsing using argparse to control episode processing scope. By default, the script now processes only the first 3 episodes of Season 1 (excluding episode 0). Added --all flag to process all episodes when specified. Implemented proper filtering logic to select only Season 1, Episodes 1-3 by default. Added clear status messages indicating which mode is being used. Tested both modes and confirmed correct behavior - default mode processes 3 episodes, --all mode would process all 281 episodes.

### Remove Unaired Pilot from Dataset
**Date**: January 27, 2025
**Prompt**: 
```
i told you, remove the Unaired Plot from the dataset
```

**AI Response**: Fixed the dataset loading to properly remove the Unaired Pilot (episode 0) from the dataset entirely, rather than just skipping it during transcript scraping. Updated load_bbt_data() function to filter out episode 0 after loading the CSV. Removed the episode 0 skip logic from scrape_episode_transcript() since it's no longer needed. Now the dataset contains 279 episodes instead of 281, and the default mode correctly processes exactly 3 episodes (S01E01, S01E02, S01E03) with 100% success rate.

### Fix URL Generation Using Homepage Scraping
**Date**: January 27, 2025
**Prompt**: 
```
one more thing, a lot of episodes error out due to website naming

i.e. The Pork Chop Indeterminacy has url /series-1-episode-15-the-porkchop-indeterminacy/
or later seasons have naming series-6-episode-06-the-extract-obliteration/ with 0 in the episode number

I want you to use homepage
@https://bigbangtrans.wordpress.com/ 
element whose source is in @pages_source.html to scrape the links
```

**AI Response**: Completely replaced URL generation with homepage scraping to handle inconsistent website naming conventions. Created scrape_episode_links() function that scrapes the actual episode links from the homepage's pages widget (div id="pages-2"). Updated scrape_episode_transcript() to use the scraped links instead of generating URLs. This fixes issues like "Pork Chop" vs "porkchop" and zero-padded episode numbers (e.g., "episode-06"). Successfully scraped 231 episode links from the homepage, covering all available episodes with their correct URLs. This approach is much more reliable than trying to guess URL patterns.

### Implement DeepSeek AI Enrichment with OpenAI SDK
**Date**: January 27, 2025
**Prompt**: 
```
now let's do deepseek enrichment. I want you to use OpenAI sdk for interactions with deepseek
```

**AI Response**: Implemented complete DeepSeek AI enrichment functionality using OpenAI SDK. Created comprehensive deepseek_enrichment.py module with functions for humor analysis, prompt building, and batch processing. Added user humor preference input system in main.py with interactive prompts. Implemented robust error handling with retry logic and exponential backoff. Added JSON response parsing with validation for bazinga_score (1-100) and funniest_moment fields. Created test suite (test_deepseek.py) to validate functionality. Updated requirements.txt with openai==1.35.0 dependency. The system now provides personalized humor analysis based on user preferences (e.g., "physics jokes", "sarcasm") and saves final enriched data to data/enriched/bbt_bazinga_scores.csv with complete pipeline integration.

### Configure Environment Variable Loading for DeepSeek API
**Date**: January 27, 2025
**Prompt**: 
```
I've added DEEPSEEK_API_KEY= to the .env file
```

**AI Response**: Updated the DeepSeek integration to properly load API keys from environment variables and .env files. Modified create_deepseek_client() to read DEEPSEEK_API_KEY from environment with proper validation (checks for 'sk-' prefix). Added python-dotenv dependency and load_dotenv() call in main.py for automatic .env file loading. Updated OpenAI SDK to version 1.108.1 to fix compatibility issues. Enhanced DEEPSEEK_SETUP.md with .env file configuration instructions. The system now securely loads API keys from .env files without hardcoding them in the source code, making it production-ready and secure.

### Implement Parallel Episode Processing with Immediate Humor Analysis
**Date**: January 27, 2025
**Prompt**: 
```
can you make it so that the fetching of the episode transcript is immediately followed by the humour analysis of the episode? make sure that humor analysis of one episode does not prevent fetching of the other episode (they should be in parallel)
```

**AI Response**: Completely restructured the episode processing pipeline to implement parallel processing with immediate humor analysis. Created process_single_episode() function that handles both transcript fetching and humor analysis for each episode in sequence. Implemented process_episodes_parallel() using ThreadPoolExecutor to process multiple episodes concurrently (default 3 workers). Modified main.py to use the new parallel approach instead of sequential processing. This ensures that transcript fetching is immediately followed by humor analysis for each episode, while multiple episodes are processed in parallel to maximize efficiency. The system now processes episodes much faster while maintaining the same functionality and error handling. Updated imports to include concurrent.futures and removed the old sequential enrichment function.

### Remove "Unnamed: 0" Column During Data Cleaning
**Date**: 2024-12-19
**Prompt**: 
```
remove the "Unnamed: 0" column during initial data frame cleaning
```

**AI Response**: Successfully added code to remove the "Unnamed: 0" column during the initial data frame cleaning process in the load_bbt_data() function. Added a check to detect if the "Unnamed: 0" column exists and remove it using df.drop(columns=["Unnamed: 0"]) before any other data processing. This ensures that the unwanted index column is removed from both raw and enriched data outputs. Applied Black formatting to maintain code style consistency.

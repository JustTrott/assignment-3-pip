# DeepSeek API Usage Documentation

## Overview

This document tracks the usage of DeepSeek AI API for The Bazinga-Meter project.

## API Configuration

- **Service**: DeepSeek AI
- **Purpose**: Humor analysis of The Big Bang Theory episode transcripts
- **Model**: [To be specified based on DeepSeek documentation]

## Usage Patterns

### Request Format

Each episode analysis request includes:
- Episode transcript (cleaned text)
- User humor preference
- Structured prompt for JSON response

### Response Format

Expected JSON response:
```json
{
    "bazinga_score": 85,
    "funniest_moment": "Description of the funniest moment in one sentence"
}
```

## Cost Tracking

- **Cost per request**: [To be documented]
- **Total requests**: [To be tracked]
- **Total cost**: [To be calculated]

## Rate Limits

- **Requests per minute**: [To be documented]
- **Daily limit**: [To be documented]

## Error Handling

Common error scenarios and handling strategies:
- API rate limit exceeded
- Invalid response format
- Network connectivity issues
- Authentication failures

## Logging

All API requests and responses are logged for debugging and cost tracking purposes.

---

*This document will be updated as the project progresses and actual usage data becomes available.*

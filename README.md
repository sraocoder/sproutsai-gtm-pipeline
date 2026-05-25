# SproutsAI Cold Outbound Email Automation

## Overview
This Python pipeline automates a cold outbound email workflow for SproutsAI. It reads a list of leads from a CSV, uses the OpenAI API (`gpt-4o-mini`) to generate highly personalized 1-2 sentence email hooks based on the lead's attributes (funding, open roles, ATS, etc.), and merges these hooks into a static email template. Finally, it outputs a new CSV containing the fully generated emails. This is built as part of a GTM intern take-home for SproutsAI.

## Installation

1. Ensure you have Python 3.8+ installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

1. Create a `.env` file in the root directory by copying the example file:
   ```bash
   cp .env.example .env
   ```
2. Add your OpenAI API key to the `.env` file:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key
   ```

## Usage

Run the pipeline using:
```bash
python main.py
```

## Output
The script reads from `sample_leads.csv` and generates `output_emails.csv`. The output file will contain:
- `first_name`
- `company_name`
- `subject_line`
- `email_body` (The full merged email)
- `generated_hook` (The LLM-generated personalization)

A summary report will also be printed to the terminal showing success/failure metrics and token usage.

import csv
import time
from dotenv import load_dotenv
from openai import OpenAI

from prompt import SYSTEM_PROMPT
from email_template import EMAIL_TEMPLATE

# Load environment variables
load_dotenv()

def main():
    # Initialize the modern OpenAI client
    # This automatically uses the OPENAI_API_KEY environment variable
    client = OpenAI()

    input_file = "sample_leads.csv"
    output_file = "output_emails.csv"

    # Metrics for the summary
    total_leads = 0
    successful_leads = 0
    failed_leads = 0
    total_tokens_used = 0

    results = []

    print(f"Loading leads from {input_file}...")
    
    try:
        with open(input_file, mode="r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            leads = list(reader)
    except FileNotFoundError:
        print(f"Error: {input_file} not found.")
        return

    total_leads = len(leads)
    print(f"Found {total_leads} leads. Starting processing...\n")

    for index, lead in enumerate(leads):
        first_name = lead.get("first_name", "")
        company_name = lead.get("company_name", "")
        
        print(f"[{index + 1}/{total_leads}] Processing {first_name} at {company_name}...")

        # Construct the user message data payload
        user_message = "\n".join([f"{k}: {v}" for k, v in lead.items() if v])

        try:
            # Call OpenAI API using modern syntax
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=200
            )

            # Extract the hook and token usage
            generated_hook = response.choices[0].message.content.strip().strip('"').strip("'").strip()
            tokens = response.usage.total_tokens
            total_tokens_used += tokens

            # Merge tokens into the template
            subject_line = f"Quick question about recruiting at {company_name}"
            email_body = EMAIL_TEMPLATE.replace("{{first_name}}", first_name)
            email_body = email_body.replace("{{company_name}}", company_name)
            email_body = email_body.replace("{{dynamic_llm_hook}}", generated_hook)

            # Store the result
            results.append({
                "first_name": first_name,
                "company_name": company_name,
                "subject_line": subject_line,
                "email_body": email_body,
                "generated_hook": generated_hook
            })

            successful_leads += 1
            print(f"  -> Success! Generated hook ({tokens} tokens) - {generated_hook}")

        except Exception as e:
            print(f"  -> Failed to process {first_name}: {e}")
            failed_leads += 1

        # Rate limit protection: 1.5 second sleep between calls
        time.sleep(1.5)

    print(f"\nSaving results to {output_file}...")
    
    # Save the output to a new CSV
    if results:
        fieldnames = ["first_name", "company_name", "subject_line", "email_body", "generated_hook"]
        with open(output_file, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

    # Print Summary Report
    avg_tokens = total_tokens_used / successful_leads if successful_leads > 0 else 0
    print("\n" + "="*40)
    print("PIPELINE SUMMARY")
    print("="*40)
    print(f"Total Leads Processed: {total_leads}")
    print(f"Successful Calls:      {successful_leads}")
    print(f"Failed Calls:          {failed_leads}")
    print(f"Avg Tokens/Call:       {avg_tokens:.1f}")
    print("="*40)

if __name__ == "__main__":
    main()

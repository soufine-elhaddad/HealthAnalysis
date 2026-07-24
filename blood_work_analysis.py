#!/usr/bin/env python3
import os
import argparse
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

def main():
    # Load environment variables from .env file
    load_dotenv()

    # Verify API key is present
    if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
        print("Warning: Neither GOOGLE_API_KEY nor GEMINI_API_KEY environment variable is set.")
        print("Please configure your Gemini API key in a .env file or export it to your environment.")

    # Parse arguments
    parser = argparse.ArgumentParser(description="Analyze a blood work report using Gemini.")
    parser.add_argument(
        "--file", 
        type=str, 
        default="blood_work.txt", 
        help="Path to the blood work text file (default: blood_work.txt)"
    )
    parser.add_argument(
        "--output", 
        type=str, 
        default="report.md", 
        help="Path to the output Markdown report file (default: report.md)"
    )
    parser.add_argument(
        "--model", 
        type=str, 
        default="gemini-2.5-flash", 
        help="Google Gemini model to use (default: gemini-2.5-flash)"
    )
    args = parser.parse_args()

    # Read the blood report
    if not os.path.exists(args.file):
        print(f"Error: Blood report file '{args.file}' not found.")
        return

    print(f"Reading blood report from: {args.file}...")
    with open(args.file, "r") as f:
        blood_report = f.read()

    # Initialize LangChain Gemini model
    print(f"Initializing model '{args.model}'...")
    llm = ChatGoogleGenerativeAI(model=args.model)

    # --- Stage 1: Extraction & Classification ---
    print("\n--- STAGE 1: Extracting and Classifying Test Values ---")
    extraction_prompt = f"""
You are a medical data extraction assistant.

From the blood report below, extract ALL test values and classify each one as HIGH, LOW, or NORMAL 
based on the reference ranges provided in the report.

Format your response as a markdown bullet list:
- Test Name: value | Status: HIGH/LOW/NORMAL | Reference: range

Blood Report:
{blood_report}
"""
    try:
        extraction_response = llm.invoke(extraction_prompt)
        extracted_values = extraction_response.content
        print(extracted_values)
    except Exception as e:
        print(f"Error during Stage 1 extraction: {e}")
        return

    # --- Stage 2: Health Summary & Universal Diet Plan ---
    print("\n--- STAGE 2: Generating Health Summary and Diet Plan ---")
    diet_prompt = f"""
You are a clinical nutritionist and health counselor.

Based on the blood work analysis below, write:
1. A short health summary in 4-5 lines explaining the patient's condition in simple language. Highlight any values that are flagged as HIGH or LOW.
2. A short, practical, and healthy diet plan tailored to improve their flagged values (if any) or maintain general health. Organize it into exactly two sections:
   - Foods to Avoid
   - Foods to Eat More Of

Blood Work Analysis:
{extracted_values}
"""
    try:
        diet_response = llm.invoke(diet_prompt)
        full_analysis = diet_response.content
        print(full_analysis)
    except Exception as e:
        print(f"Error during Stage 2 analysis: {e}")
        return

    # Compile the final report in Markdown
    report_content = f"""# Health Analysis & Diet Plan
**Source File:** `{args.file}`
**Model Used:** `{args.model}`

---

## 📊 Stage 1: Extracted & Classified Biomarkers
{extracted_values}

---

## 🥗 Stage 2: Health Summary & Recommendations
{full_analysis}
"""

    # Write report content to output file
    print(f"\nWriting final analysis report to: {args.output}...")
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(report_content)
    print("Done! Analysis completed successfully.")

if __name__ == "__main__":
    main()

"""
UC-0A — Complaint Classifier
Implemented using rule-based logic guided by agents.md and skills.md.
"""
import argparse
import csv
import re
import os

# Configuration based on agents.md
CATEGORY_KEYWORDS = {
    "Pothole": ["pothole", "crater", "road hole", "pit"],
    "Flooding": ["flood", "waterlogging", "submerged", "water accumulation", "rain water"],
    "Streetlight": ["streetlight", "dark", "lamp", "bulb out", "street light", "lighting"],
    "Waste": ["garbage", "trash", "waste", "dump", "litter", "refuse"],
    "Noise": ["noise", "loud", "sound", "music", "construction sound", "blaring"],
    "Road Damage": ["crack", "road divider", "uneven surface", "tar peeling", "asphalt"],
    "Heritage Damage": ["statue", "monument", "heritage", "ancient", "historical", "temple", "statue"],
    "Heat Hazard": ["heat", "sun", "shade", "dehydration", "temperature", "scorch"],
    "Drain Blockage": ["drain", "gutter", "sewage", "overflow", "blockage", "clogged"],
}

URGENT_KEYWORDS = [
    "injury", "child", "school", "hospital", "ambulance", 
    "fire", "hazard", "fell", "collapse"
]

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row based on description.
    Returns: dict with original keys + category, priority, reason, flag
    """
    description = row.get("description", "").lower()
    
    # Initialize fields
    category = "Other"
    priority = "Standard"
    reason = ""
    flag = ""
    
    # 1. Determine Category
    matched_keyword = None
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in description:
                category = cat
                matched_keyword = kw
                break
        if matched_keyword:
            break
            
    # 2. Determine Priority
    urgent_found = []
    for kw in URGENT_KEYWORDS:
        if kw in description:
            priority = "Urgent"
            urgent_found.append(kw)
            
    # 3. Generate Reason
    if matched_keyword:
        reason = f"Classified as {category} because the description mentions '{matched_keyword}'."
    else:
        reason = "Classified as Other because no specific category keywords were identified in the description."
        
    # 4. Set Flag for ambiguity
    if category == "Other":
        flag = "NEEDS_REVIEW"
        
    # Update row with results
    result = row.copy()
    result.update({
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag
    })
    
    return result


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    """
    if not os.path.exists(input_path):
        print(f"Error: Input file {input_path} not found.")
        return

    try:
        with open(input_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            fieldnames = reader.fieldnames + ["category", "priority", "reason", "flag"]
            
            classified_rows = []
            for row in reader:
                try:
                    classified_row = classify_complaint(row)
                    classified_rows.append(classified_row)
                except Exception as e:
                    print(f"Warning: Failed to classify row {row.get('complaint_id')}: {e}")
                    # Still keep the row, just marked as Other/NEEDS_REVIEW
                    row.update({"category": "Other", "priority": "Standard", "reason": f"Error: {e}", "flag": "NEEDS_REVIEW"})
                    classified_rows.append(row)

        with open(output_path, mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(classified_rows)
            
    except Exception as e:
        print(f"Critical Error during batch processing: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")

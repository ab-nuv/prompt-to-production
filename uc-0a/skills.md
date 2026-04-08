skills:
  - name: classify_complaint
    description: Classifies a single citizen complaint row into category, priority, reason, and flag based on predefined schema.
    input: A string or dictionary representing a complaint description or row.
    output: A JSON object containing category, priority, reason, and flag.
    error_handling: If category is ambiguous, set category to 'Other' and flag to 'NEEDS_REVIEW'.

  - name: batch_classify
    description: Processes a CSV file of complaints, applies individual classification to each row, and writes the results to an output CSV.
    input: An input CSV file path and an output CSV file path.
    output: A CSV file with classified results at the specified output path.
    error_handling: Handle file access errors or malformed CSV rows by logging errors and continuing if possible.

# OneCredit Data Scientist Take-Home Assessment

## 1. What a Good Summary Is for This Team, and Why

A good company summary should provide a concise, accurate and useful overview of a company's business profile, ownership structure, financial performance and potential risk indicators.

For a business and credit assessment team, the summary should help analysts understand a company's background and identify important information without manually reviewing every field in the original dataset.

The summaries should:

- Present important company information clearly and accurately.
- Distinguish directors from shareholders.
- Identify the largest shareholder and ownership percentage where available.
- Highlight changes in revenue, profitability and cash flow.
- Mention negative free cash flow where relevant.
- Report audit opinions and litigation records accurately.
- Avoid inventing information when data is missing.

The target length is between 120 and 180 words, with approximately 150 words preferred. Accuracy is more important than making a company sound positive or negative.

## 2. What I Built

I developed a Python-based company summary generation system using the supplied dataset of 50 Malaysian companies.

### Technology Used

- Python: Main programming language.
- Google Gemini API: Generates company summaries.
- Gemini model: gemini-3.5-flash-lite.
- python-dotenv: Loads the API key from an environment file.
- JSONL: Stores company records and generated summaries.
- UV: Python project and dependency management.
- VS Code: Development environment.

### Data Processing

The system reads company records from `data/companies.jsonl`.

The dataset contains company profiles, registration numbers, directors, shareholders, financial information, audit opinions and litigation records.

The program checks that the dataset exists, that each record contains a registration number, and that registration numbers are not duplicated.

Each company record is converted into JSON text and supplied to Gemini as part of a structured prompt.

### Prompt Engineering

I designed a prompt that instructs Gemini to act as a professional Malaysian corporate research analyst.

The prompt requires the model to:

- Use only the supplied company data.
- Avoid inventing facts or explanations.
- Distinguish directors from shareholders.
- Use RM for Malaysian Ringgit.
- Compare the earliest and latest available financial years.
- Mention negative free cash flow when relevant.
- Handle missing information appropriately.
- Avoid treating an unqualified audit opinion as proof that a company has no financial risks.

Each summary must contain four headings:

1. Company Profile
2. Ownership
3. Financial Performance
4. Risk Indicators

The summaries must contain between 120 and 180 words.

### Generation and Error Handling

I implemented API retry handling to manage temporary generation failures.

The system allows up to three API attempts for a generation request. It also checks whether the generated summary meets the word-count and heading requirements.

If a summary fails validation, the system attempts to generate it again.

Each successful summary is saved immediately to `summaries/v4.jsonl`. This reduces the risk of losing completed work if generation is interrupted.

The program also supports resuming. When executed again, it reads the existing output and skips companies that have already been processed.

This helped me complete all 50 company summaries despite encountering generation failures during earlier runs.

## 3. How I Know Whether It Is Good

I used automated validation and manual sample inspection to evaluate the generated summaries.

### Automated Evaluation

I developed `data/scripts/evaluate_summaries.py` to compare the generated output against the original company dataset.

The evaluation checks:

- Total number of input companies.
- Total number of generated summaries.
- Duplicate registration numbers.
- Missing summaries.
- Unexpected summaries.
- Empty summaries.
- Word-count compliance.
- Presence of all four required headings.

### Evaluation Results

The final evaluation of `summaries/v4.jsonl` produced these results:

| Evaluation | Result |
|---|---:|
| Input companies | 50 |
| Generated summaries | 50 |
| Duplicate summaries | 0 |
| Missing summaries | 0 |
| Unexpected summaries | 0 |
| Empty summaries | 0 |
| Word-count checks passed | 50/50 |
| Required headings passed | 50/50 |
| Shortest summary | 126 words |
| Longest summary | 176 words |
| Average summary length | 158.7 words |

All 50 summaries passed the implemented structural validation checks.

### Manual Sample Inspection

I also compared five generated summaries against their original company records.

The sample included companies with and without recorded litigation, declining financial performance and different audit opinions.

This review helped me examine whether the generated summaries reflected the information in the original records.

It also identified a formatting improvement: some financial margin values were expressed as decimal fractions instead of percentages. For example, 0.0933 would be more readable as 9.33%.

This demonstrates why manual inspection is important in addition to automated validation.

### Evaluation Limitations

The automated evaluation primarily checks structural requirements. Passing these checks does not guarantee that every financial figure or factual statement is correct.

The manual inspection covered only five samples, not all 50 companies. Therefore, I cannot claim that every generated statement has been independently verified.

Further factual validation would be necessary before using these summaries for actual credit assessment decisions.

## 4. What I'd Do Next, and How I'd Keep Improving It

There are several improvements I would implement to make the system more reliable and useful.

### 1. Improve Financial Formatting

I would improve the prompt and post-processing logic to ensure percentage-based financial margins are displayed consistently with two decimal places.

For example:

- 0.0933 becomes 9.33%.
- -0.0933 becomes -9.33%.

Non-percentage ratios, such as quick ratios and leverage ratios, should remain in their appropriate numerical format.

### 2. Introduce Factual Validation

I would develop additional validation checks to compare generated facts against the original dataset.

These checks could cover:

- Company names and registration numbers.
- Director and shareholder counts.
- Ownership percentages.
- Revenue and profit figures.
- Financial years.
- Audit opinions.
- Litigation case details.

This would help identify incorrect or unsupported statements.

### 3. Expand Manual Evaluation

I would review more summaries using a representative sample of companies from different industries, financial conditions, audit opinions, litigation situations and data availability levels.

A structured evaluation rubric could assess factual accuracy, completeness, relevance, readability and consistency.

### 4. Improve Prompt Engineering

I would experiment with prompt instructions to improve financial interpretation and reduce unsupported statements.

Different prompt versions could be tested using the same sample companies and compared before selecting the best approach.

### 5. Monitor Performance and Reliability

I would introduce logging and monitoring for:

- API response time.
- Token usage and generation cost.
- API failures.
- Validation failures.
- Retry frequency.
- Total processing time.

I would also consider exponential backoff and better handling of API rate limits.

### 6. Consider Structured Output

I would explore structured output for important company facts.

Financial figures and audit opinions could first be extracted into structured fields and validated against the original dataset before being included in the final summary.

This could improve consistency and make factual verification easier.

## Conclusion

This assessment allowed me to build an end-to-end company summary generation system using Python and the Google Gemini API.

The system successfully generated 50 company summaries and passed all implemented structural validation checks.

Through the development and evaluation process, I learned the importance of prompt engineering, error handling, data validation and manual quality review when building an AI-powered text generation system.

Although the current implementation provides a working foundation, further factual validation, financial formatting improvements and broader evaluation would be necessary before using it in a real business and credit assessment workflow.

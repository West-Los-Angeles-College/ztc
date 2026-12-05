# WLAC ZTC Pathway Discovery — December 2026 update
Deploy all files to the existing pathways folder in GitHub Pages. Preview with `python -m http.server 8000` from this directory. No server-side Python is required.

Source: oer-data.xlsx, 6,609 rows, 6,073 distinct term/course/section/credit-status keys after deduplication (2,876 credit degree-applicable). Inclusion is assumed to indicate ZTC; no explicit ZTC field. Noncredit records are retained in course_sections.csv but excluded from degree matching. The CCN crosswalk is retained from the prior catalog screening. The 2026–2027 terms are reported offerings, not verified live availability. Enrollment is not used to infer cancellation or ZTC status. First record retained for duplicate keys.

The catalog extraction and four draft maps are retained; course evidence and optimization are recomputed. The optimization is an extracted-option proxy, not a complete degree audit; selected major alternatives for two degrees are retained. No prerequisite, GE, elective-rule or counselor validation is implied. Historical availability does not guarantee future availability.

To refresh with another export of the same column layout: `pip install openpyxl scipy numpy` then `python update_data.py /path/to/oer-data.xlsx`. The script replaces JSON and CSV data using the retained catalog requirements and maps. The source spreadsheet is not included in the public package. Review whether the section-level export is appropriate for public release before deploying.

# Offline draft review

This optional check is deliberately independent of the native renderer's review gates. In the installed skill run:

    python -B -X utf8 scripts/review_offline.py /path/to/draft-review.json

Make the review packet from the actual draft and independently verified, local source evidence. Keep it outside the repository. Input is an object with language (en or zh), evidence (verified source IDs mapped to objects), and sections. Each section has kind (education, work, project, skills), title and items. Each item has heading, heading_source, date, date_source and bullets as applicable. A bullet has text and source_ids. Use a compact bold lead (for example, **Data checks:**). An additional-information item may set additional to true. Missing dates should be left empty and separately reviewed. Render labels against the user's confirmed template.

Source-backed AI skills: prompt_design plus prompt_iteration can support Prompt Engineering; prompt_design plus prompt_evaluation can support Prompt Design & Evaluation. The action labels are asserted only after checking the original evidence. Do not infer these skills from casual tool use. For a verified English Gaokao ranking, a bullet may specify gaokao with verified_rank, verified_cohort and source_id; that evidence record needs rank_cohort [rank, cohort]. Present a conservatively rounded percentile, followed by the exact rank and cohort in parentheses. Never invent a denominator. The numeric check is limited to this structured field; other claims still need review.

A nonzero exit reports errors or unreadable input. A zero exit is not proof of semantic accuracy, good layout, or permission to submit. Separately compare all material claims to originals and inspect every rendered page: one A4 page when requested and feasible; same-line right-aligned dates; stable fonts and margins; no clipping or excess blank space. When applying the default tight layout policy, measure each bullet's final line against its usable width. Accept 50%–100% inclusive, including single-line bullets. Use truthful, relevant details or reselect, not padding, faked data, forced line breaks or font shrinking.

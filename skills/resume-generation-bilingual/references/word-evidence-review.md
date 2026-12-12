# Optional Word evidence and reflow checks

These local tools accept explicit audit inputs; invoke each script with --help for its arguments. Start with the main host workflow first. The tools do not issue Word receipts, call an API or replace native rendering.

1. preflight_word_candidate binds the verified profile name; verify_word_exports checks receipts from actual Word runs. Never hand-build a receipt.
2. bind_word_bullet_evidence and check_project_scope match exact printed text to frozen source passages from the correct experience. Quotes establish provenance, not claim accuracy.
3. choose_word_project_mix, prepare_reflow_brief and plan_word_reflow compare role-relevant groups and measured alternatives separately for each language. Use each claim once and remeasure the full page after changes.
4. reconcile_fact_reviews and rank_word_candidates require matching artifact/source hashes and independent fact assessments before treating a candidate as ready. Disagreement, partial support or missing evidence stays unresolved.

These are optional diagnostics, not automatic hooks in native.py. Keep inputs and generated files in a private directory.

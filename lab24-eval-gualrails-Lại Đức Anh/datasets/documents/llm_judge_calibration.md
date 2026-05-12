# LLM Judge Calibration

LLM-as-judge is useful when RAGAS metrics are not enough. A pairwise judge compares two answers to the same question and chooses A, B, or tie. To reduce position bias, the system should run the comparison twice with the answer order swapped, then aggregate the result.

Absolute scoring uses a rubric with dimensions such as factual accuracy, relevance, conciseness, and helpfulness. The overall score should be computed from the individual dimensions rather than trusted blindly from the model.

Human calibration is still required. A reviewer labels a sample of pairs, and Cohen's kappa compares human labels against judge labels. Kappa below 0.6 means the judge should not be trusted for production decisions without further tuning.

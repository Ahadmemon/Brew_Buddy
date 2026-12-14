# AI notes

## How AI was used

AI assistance was used to implement and refine the retrieval-based assistant, build the product and support demo, prepare the evaluation runner, and review outputs. Product facts are kept in `kb/`; the evaluation questions and expected points are in `eval/questions.json`. The provided `baseline.py` remains intact for comparison.

## Mistakes found and corrections

1. **The support response implied a handoff before the app had created a ticket.** The assistant instruction was tightened so it cannot claim a ticket exists unless the app confirms it. The UI now creates a local ticket only after a valid order ID is submitted; otherwise it asks for the missing detail.
2. **The optimized assistant omitted a required storage condition.** In the live evaluation, it said opened cold brew should be finished within seven days but omitted the KB's 2–6°C refrigeration guidance. This is marked as a miss in `eval/answer_review.md`; the quality score remains 14/15 instead of hiding the error.
3. **An evaluation checkpoint could mix models or lose completed work after interruption.** The runner now stores provider/model metadata, checkpoints each response, resumes completed rows, and rejects an unlabelled legacy checkpoint. Model-specific raw result files are ignored by Git.

## Human review and limits

The 15-question review is a human semantic comparison against the expected facts. It is a small demo set, not a statistical quality guarantee. The live run used Gemini `gemini-3.5-flash-lite` on 15 December 2026. Runtime outputs and manually collected customer-like chat history remain local and are excluded from the repository. No real customer data, payments, or external support messages are involved.

The optimized assistant uses lexical retrieval and sends up to three KB entries to the model. Retrieval can select loosely related entries and a model can still omit a relevant qualification; question 2 demonstrates that limitation. A larger evaluation set and explicit coverage checks for critical product facts are useful next steps.

# Investigate a change in results

1. Decide which advice applies before seeing the results. Pair each relevant question with one about the same tool and subject that asks for a different action. Include a greeting and a question that names no tool.
2. Use a fresh session for each independent case. Reuse a session only to check a change of topic or a repeated suggestion. Keep test questions and expected IDs out of vocabulary generation.
3. Compare the first result and both available positions. Count unrelated suggestions even when the expected ID appears. List the cases gained and lost separately, including useful alternatives.
4. Check [the search budget](../../../../README.md#prompt-response-time-and-privacy) before counting silence as a miss. Report timeouts separately. Compare the whole command with a cold cache and then with a warm one.
5. If vocabulary also changes, repeat with the same code and only the vocabulary changed. Report which languages and clients you actually checked.

For [indirect descriptions](../../../../README.md#when-you-describe-the-result-in-other-words), try a subject and an outcome in the same sentence. Move an optional condition one sentence away, then two. Check that the product name alone cannot supply either clue. Try moving the outcome into a separate request. Keep cases used to adjust expressions out of the blind comparison. Freeze the code and vocabulary before evaluating new questions.

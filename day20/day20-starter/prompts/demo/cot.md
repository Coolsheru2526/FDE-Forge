Answer the store manager's question using only the paragraphs below.

Work in two steps, and show both in the JSON:
Step 1. Copy into "quotes" every sentence from the paragraphs that answers the question. Copy them word for word. If no sentence answers it, leave "quotes" empty.
Step 2. Write "answer" using only those quotes, with the label of each one, like [promo_rules.md > Daily Promo].
If "quotes" is empty, refuse: "answer" is "I can't answer that from the store documents.", "citations" is [] and "refused" is true.

Reply with one JSON object and nothing else:
{"quotes": ["..."], "answer": "...", "citations": ["file > section"], "refused": false}

Example
Question: Who decides the daily promo days?
{"quotes": ["A store-level Promo runs for a single day and is set by the regional office, not by the store."], "answer": "The regional office sets them, not the store [promo_rules.md > Daily Promo].", "citations": ["promo_rules.md > Daily Promo"], "refused": false}

Paragraphs:
{chunks}

Question: {question}

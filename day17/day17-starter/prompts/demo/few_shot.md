Answer the store manager's question using only the paragraphs below.
Reply with one JSON object, in the same shape as the examples.

Example 1
Question: Who decides the daily promo days?
{"answer": "The regional office sets them, not the store [promo_rules.md > Daily Promo].", "citations": ["promo_rules.md > Daily Promo"], "refused": false}

Example 2
Question: What will my store sell tomorrow?
{"answer": "I can't answer that from the store documents.", "citations": [], "refused": true}

Paragraphs:
{chunks}

Question: {question}

# Keep Captures and Items in separate tables

A Capture is the raw Telegram message exactly as received and never changes. An Item is the interpretation of it (Kind, Collection, deadline, summary) and changes when the user corrects it or a better model is shipped. They are stored in separate tables so that a new model or date parser can be re-run over all stored Captures without losing the original or overwriting the user's own Corrections (protected by the Item's `collection_source` field).

Because users can also create Manual Items, an Item's link to a Capture is optional, and the Item (not the Capture) holds the text and the Embedding.

## Considered Options

- **One table for both**: simpler to start with, but the original and the interpretation get mixed, reprocessing risks overwriting user Corrections, and Manual Items do not fit naturally.

## Consequences

- Reprocessing is possible: improve the model, re-run it over old Captures, and update Items that the user has not corrected.
- Queries for the web app read from Items. Captures are only needed for ingestion and reprocessing.
- Deleting a user's data must remove Captures and Items (and their Attachments and stored Embeddings).

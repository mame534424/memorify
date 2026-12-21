# Memorify Glossary

The shared vocabulary for Memorify. Use these terms exactly in code, docs and conversation.

## Things the user saves

**Capture**
A raw message from the user's Telegram Saved Messages, exactly as Telegram gave it, before any processing.
_Avoid_: post, saved message (when you mean the processed result)

**Item**
The structured result of processing a Capture: it has a Kind, usually a Collection, a title, a summary, and sometimes a deadline.
_Avoid_: note, entry, memory, task

**Kind**
What the app should do with an Item. A small fixed list controlled by Memorify: Deadline, Reading, Quote, Link, Video. Each Kind has its own behaviour (for example, a Deadline gets a calendar event and reminders).
_Avoid_: intent, type

**Collection**
The subject an Item belongs to. Presets (Scholarships, Hackathons, Jobs, Books) plus user-created ones with a name and a description, such as "Football stats". One Collection can hold Items of many Kinds.
_Avoid_: category, group, classifiable, topic

## Getting Captures in

**Backfill**
The first, one-time reading of old Saved Messages, starting from a start date the user chooses (default: the last 30 days). It runs oldest to newest in small batches.

**Sync**
The repeating check, every few minutes, for Saved Messages newer than the Bookmark.

**Bookmark**
The ID of the last Capture already processed. Lets Backfill and Sync resume where they stopped instead of starting over.

## Accounts and access

**Telegram Login**
Signing in to Memorify through Telegram's login button. It proves who the user is. It gives no access to their messages.

**Scanner Connection**
The separate Telethon login (phone, code, optional 2FA password) that lets Memorify read the user's Saved Messages. The Telegram account must be the same one used for Telegram Login.

**Session**
The stored, encrypted credential from the Scanner Connection. Revocable by the user in Memorify or in Telegram's Devices settings.

## Machine learning

**Embedding**
A list of numbers (for example 384) that represents the meaning of a text. Texts with similar meaning get similar numbers. Computed once per Capture and stored.

**Decider**
A small trained model that reads an Embedding and chooses a label. There are two: the Kind decider (one for everyone) and the Collection decider (one per user).
_Avoid_: classifier head (use only when discussing ML theory)

**Example**
An Item the user has confirmed belongs to a Collection. Its Embedding helps the Collection decider place future Captures. Removing an Example is how the decider "unlearns".

**Correction**
A user action that sets or changes an Item's Collection (moving it, or assigning a None). Every Correction creates or removes an Example.

**None**
The result when the Collection decider is not confident enough to place a Capture. The Item has no Collection until the user assigns one. The AI never creates a Collection.

**Cutoff**
The similarity score below which the Collection decider answers None. Tuned by measurement.

**Needs Review**
The list of Items that are None or low-confidence, shown in the web app with the best guess pre-filled.

## Files and manual content

**Manual Item**
An Item the user creates in the web app (a deadline, a note, a link, an uploaded image or video). It has no Capture behind it, but it still gets an Embedding so it can be searched and used as an Example.

**Attachment**
A file belonging to an Item. Its storage is either `telegram` (the file stays on Telegram and we keep a reference and a small thumbnail) or `bucket` (uploaded in the web app and kept in our own file storage).

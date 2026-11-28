---
name: database-recovery
description: Inspect supplied local database files and document schemas while protecting sensitive data.
---
# Database Recovery
Confirm the database file exists within INPUT. For SQLite, use the built-in read-only inspector to report schema objects, columns and foreign-key metadata. Do not export row contents by default. Require separate owner approval for data export and redact personal data/secrets. Do not connect to remote databases or assume API strings prove database access. This release supports local SQLite schema inspection only.

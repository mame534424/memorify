# Backend stays stateless; all state in Supabase

Status: Proposed.

The `api` and `worker` containers keep no state that cannot be rebuilt. Relational data, Embeddings, Sessions and files live in Supabase (Postgres with pgvector, and Supabase Storage). The backend host is still Open (InstaBox, Azure, or another VM), and InstaBox carries risks around staying awake and its outbound network policy, so a host change must cost a redeploy, not a data migration.

## Consequences

- No local disk volumes for data in production. The embedding model file may be cached on disk, because it can be downloaded again.
- Supabase is a single point of dependency. Backups and the delete-my-data path (Phase 11) are handled there.

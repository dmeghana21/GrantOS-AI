-- Week1 schema for GrantOS AI (Supabase-ready)

CREATE TABLE organizations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  created_at timestamptz DEFAULT now()
);

CREATE TABLE users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email text UNIQUE NOT NULL,
  organization_id uuid REFERENCES organizations(id),
  created_at timestamptz DEFAULT now()
);

CREATE TABLE documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid REFERENCES organizations(id),
  filename text NOT NULL,
  storage_path text,
  uploaded_by uuid REFERENCES users(id),
  uploaded_at timestamptz DEFAULT now()
);

CREATE TABLE document_chunks (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  document_id uuid REFERENCES documents(id) ON DELETE CASCADE,
  organization_id uuid REFERENCES organizations(id),
  page_number integer,
  chunk_index integer,
  text text,
  embedding vector(384), -- Postgres vector extension (pgvector) in production
  created_at timestamptz DEFAULT now()
);

CREATE INDEX ON document_chunks (organization_id);
CREATE INDEX ON document_chunks (document_id);

CREATE TABLE knowledge_queries (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  organization_id uuid REFERENCES organizations(id),
  question text,
  response text,
  created_at timestamptz DEFAULT now()
);

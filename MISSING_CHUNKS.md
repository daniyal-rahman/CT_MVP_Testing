# Amendment Copilot - Missing Chunks & Issues

## Documented but Incomplete

### Phase 4: Impact Mapping Engine
**Status:** Only title exists in guide
**Needs:** Full implementation based on architecture
- Impact mapping service
- Rules engine for change-to-system mapping
- System mapper implementation
- Severity calculation logic
- API endpoints for impact analysis

### Phase 5: Instruction Generation System
**Status:** Only title exists in guide
**Needs:** Full implementation based on architecture
- Template engine (Jinja2)
- Instruction templates for different systems
- Instruction service
- Copy-pasteable content generation
- Validation logic

### Phase 6: User Interface & Dashboard
**Status:** Only title exists in guide
**Needs:** Full UI implementation
- Dashboard page
- Amendment list view
- Amendment detail view
- Impact visualization
- Instruction display components
- Status indicators

### Phase 7: Progress Tracking & State Management
**Status:** Only title exists in guide
**Needs:** Full implementation
- Zustand store setup
- Progress tracking logic
- Status update mechanisms
- Completion tracking

### Phase 8: Testing & Validation
**Status:** Only title exists in guide
**Needs:** Test suite
- Backend unit tests
- Frontend component tests
- Integration tests
- E2E tests

## Questions to Resolve

1. **LLM API Keys:** Do we have OpenAI/Anthropic API keys set up? Should we use .env.example?
2. **Database:** Should we use Docker Compose or local PostgreSQL?
3. **Authentication:** Phase 1 mentions NextAuth.js but it's not in Phase 1. Should we skip auth for MVP?
4. **Impact Mapping Rules:** What are the specific rules for mapping changes to systems? Need to define these.
5. **Instruction Templates:** What systems need templates? (Medidata Rave, Veeva Vault, Suvoda IRT, etc.)
6. **File Storage:** Development uses local filesystem - should uploads/ be gitignored?

## Implementation Decisions Made

- Will use Docker Compose for PostgreSQL (easier setup)
- Will create .env.example (not .env per user rules)
- Will skip authentication for MVP (focus on core functionality)
- Will implement phases 4-8 based on architecture and file structure shown
- Will use snake_case for backend, camelCase for frontend (per guide)

## Blockers

None currently



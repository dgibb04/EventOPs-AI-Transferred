# API and Framework Workshop Syllabus Template

## Document ID: SYLLABUS-API-001
## Version: 1.2
## Category: Syllabus Template

### Overview
Template for workshops focused on teaching a specific API or framework (e.g., REST API design, GraphQL, Flask, FastAPI, Spring Boot). Designed for audiences with basic programming experience in the relevant language.

### Recommended Duration: 4-6 hours (half-day to full-day)

### Target Audience
- Developers wanting to learn a new framework or API technology
- Students with programming experience exploring backend development
- Recommended prerequisite: Proficiency in the workshop's primary language (Python, JavaScript, Java, etc.)

### Module Breakdown

#### Module 1: Introduction and Environment Setup (45-60 minutes)
- **Objectives**: Understand the framework's purpose, set up development environment
- **Content**: Framework overview and use cases, installation, project scaffolding, "hello world" endpoint
- **Setup Requirements**: Language runtime + package manager + framework installation
- **Typical Bandwidth**: 50-200MB depending on framework and dependencies
- **Verification Step**: Every attendee should have a running "hello world" endpoint before proceeding

#### Module 2: Core Concepts (60-75 minutes)
- **Objectives**: Learn fundamental framework concepts
- **Content**: Routing, request handling, response formatting, middleware/decorators
- **Hands-on**: Build 3-4 basic endpoints with different HTTP methods
- **Pacing**: Alternate between 10-minute explanations and 10-minute coding exercises

#### Module 3: Break (15 minutes)

#### Module 4: Data Persistence (60-75 minutes)
- **Objectives**: Connect to a database, implement CRUD operations
- **Content**: ORM/database driver setup, model definition, create/read/update/delete operations
- **Database Choice**: Use SQLite for simplicity (no server setup). Mention production databases (PostgreSQL, MongoDB) as next steps.
- **Dependency**: Requires Module 2 completion
- **Bandwidth**: SQLite requires no additional download. ORM libraries typically 10-30MB.

#### Module 5: Lunch (45 minutes) — if full-day format

#### Module 6: Authentication and Middleware (60 minutes)
- **Objectives**: Implement basic authentication and request middleware
- **Content**: Token-based auth (JWT), request validation, error handling, CORS configuration
- **Complexity Note**: Auth is the hardest module. Provide complete code snippets for reference — attendees should understand the concepts but not get stuck on implementation details.
- **Dependency**: Requires Modules 2-4

#### Module 7: Testing and Documentation (45 minutes)
- **Objectives**: Write basic API tests, generate API documentation
- **Content**: Unit testing endpoints, integration testing, auto-generated docs (Swagger/OpenAPI)
- **Hands-on**: Write tests for 2-3 existing endpoints
- **Tool**: Use framework-native testing tools when available

#### Module 8: Wrap-Up and Next Steps (30 minutes)
- **Objectives**: Review learning, provide paths for continued learning
- **Content**: Summary of framework capabilities covered, advanced topics to explore, recommended resources, project ideas

### Pacing Guidelines
- **4-Hour Format**: Modules 1-4 + Wrap-Up (skip auth and testing, mention as advanced topics)
- **6-Hour Format**: All modules
- **Hands-on Priority**: Every concept should have an immediate coding exercise. Never present more than 15 minutes of theory without a practical application.
- **Starter Code**: Provide starter/skeleton code for each module to reduce boilerplate typing time
- **Solution Code**: Provide complete solutions for each module so struggling attendees can catch up

### Pre-Workshop Preparation
- **Starter Repository**: Create a GitHub repo with starter code, solution branches, and setup instructions
- **Test Environment**: Include a script that verifies the entire environment is correctly set up
- **Postman/API Collection**: Provide pre-built API test collection for attendees to verify their endpoints
- **Reference Documentation**: Bookmark key framework documentation pages for quick reference during Q&A

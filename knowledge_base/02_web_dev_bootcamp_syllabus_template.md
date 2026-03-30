# Full-Stack Web Development Bootcamp Syllabus Template

## Document ID: SYLLABUS-WEBDEV-001
## Version: 1.3
## Category: Syllabus Template

### Overview
A structured template for a 2-day full-stack web development bootcamp covering frontend (React) and backend (Node.js/Express) development. Designed for participants with basic HTML/CSS/JavaScript knowledge.

### Recommended Duration: 2 days (7 hours each, including breaks)

### Target Audience
- Intermediate web developers familiar with HTML, CSS, and basic JavaScript
- Computer science students with programming experience
- Recommended prerequisite: Comfortable with JavaScript ES6+ syntax

### Day 1: Frontend Development

#### Module 1: Environment Setup and Tooling (60 minutes)
- **Objectives**: Install Node.js, npm, VS Code extensions, and create a React project
- **Content**: Node.js installation, npm basics, create-react-app or Vite scaffolding
- **Bandwidth Requirement**: Node.js installer ~30MB, npm packages for React ~200MB
- **Fallback Strategy**: Provide pre-configured USB drives with Node.js installers and cached npm packages
- **Power Requirements**: All attendees need access to power outlets — laptops under heavy compilation drain battery quickly

#### Module 2: React Fundamentals (90 minutes)
- **Objectives**: Understand components, props, state, and JSX
- **Content**: Functional components, useState hook, event handling, conditional rendering
- **Hands-on**: Build a simple counter app, then a todo list
- **Pacing**: 50% lecture, 50% coding

#### Module 3: Break (15 minutes)

#### Module 4: React Advanced Patterns (75 minutes)
- **Objectives**: useEffect, API calls, component lifecycle
- **Content**: Side effects, fetching data from APIs, loading states, error handling
- **Dependency**: Requires Module 2 completion
- **Network Note**: API calls require internet access. Provide a local mock API server as fallback.

#### Module 5: Lunch (45 minutes)

#### Module 6: Styling and State Management (90 minutes)
- **Objectives**: CSS-in-JS, global state with Context API
- **Content**: Styled-components or Tailwind CSS, React Context, useReducer
- **Hands-on**: Style the todo application, add global theme support

#### Module 7: Day 1 Review and Preview (30 minutes)
- **Content**: Recap key React concepts, preview Day 2 backend topics, homework assignment

### Day 2: Backend Development

#### Module 8: Node.js and Express Setup (60 minutes)
- **Objectives**: Create a REST API with Express.js
- **Content**: Express routing, middleware, request/response cycle
- **Setup**: npm install express cors — minimal bandwidth needed

#### Module 9: Database Integration (75 minutes)
- **Objectives**: Connect to a database and perform CRUD operations
- **Content**: MongoDB with Mongoose or SQLite for simplicity
- **Recommendation**: Use SQLite for workshops to avoid database server setup complexity
- **Bandwidth**: MongoDB requires ~300MB download if using full installation

#### Module 10: Break (15 minutes)

#### Module 11: API Development and Testing (75 minutes)
- **Objectives**: Build complete CRUD API, test with Postman/Thunder Client
- **Content**: RESTful route design, input validation, error handling middleware
- **Dependency**: Requires Modules 8-9

#### Module 12: Lunch (45 minutes)

#### Module 13: Full-Stack Integration (90 minutes)
- **Objectives**: Connect React frontend to Express backend
- **Content**: Axios/fetch API calls, CORS configuration, end-to-end data flow
- **Dependency**: Requires all previous modules

#### Module 14: Deployment and Wrap-Up (60 minutes)
- **Objectives**: Deploy the full-stack application
- **Content**: Deployment to Vercel/Render, environment variables, production considerations
- **Bandwidth Note**: Deployment requires stable internet connection
- **Fallback**: Demo deployment live if attendees can't deploy individually

### Pacing Guidelines
- **Two-Day Format**: Day 1 should feel complete on its own — never leave frontend unfinished
- **Morning Energy**: Schedule the most challenging content (new concepts) in the morning
- **Afternoon Hands-on**: Afternoons should be heavier on project work, lighter on new theory
- **Break Rule**: 15-minute break every 75-90 minutes minimum

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Reference Guides
- [JIRA Field Integration Guide](docs/JIRA-FIELD-INTEGRATION.md) - Custom field handling, ADF formats, and update patterns
- [Forge Development Patterns](docs/FORGE-PATTERNS.md) - React state management, API patterns, and best practices
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md) - Common errors and solutions

## Development Commands

**Linting:**
```bash
cd JIRA-LLM-Description
# Run ESLint for code quality
npm run lint

# Run Forge linter for manifest and app validation
forge lint

# Auto-fix common linting issues
forge lint --fix
```

**Forge Development:**
```bash
# Deploy the app to Forge
forge deploy

# Install app on an Atlassian site
forge install

# Develop locally with live reload
forge tunnel
```

## Project Architecture

This repository contains a **Forge app** for Atlassian JIRA that provides issue details through a Smart Document interface.

### Key Components

**Frontend Component:**
- `src/frontend/issue-details.jsx` - Issue details component that displays JIRA issue details
- React component using `@forge/react` with Text and UI Kit components
- Uses `useProductContext` hook to access issue context and `requestJira` for API calls
- Auto-loads issue data on component mount with loading states and error handling
- Entry point defined in `manifest.yml` resources section

**Backend (`src/resolvers/index.js`):**
- Resolver functions using `@forge/resolver`
- Handles frontend invoke calls
- Currently exports `getText` resolver
- Handler exported via `src/index.js`

**Configuration (`manifest.yml`):**
- Defines single JIRA issue action module:
  - `issue-details` → `issue-details.jsx` 
- Maps frontend resource to component
- Single resolver function handler
- Includes `read:jira-work` permission for accessing JIRA issue data
- Uses Node.js 22.x runtime with ARM64 architecture

### Development Patterns

- **Single Issue Action**: App provides one focused `jira:issueAction` module
- **JIRA API Integration**: Use `useProductContext` to get issue context and `requestJira` to fetch issue data
- **Auto-Loading Pattern**: Component fetches data immediately on mount without user interaction
- **ADF Text Extraction**: Custom function to extract text from Atlassian Document Format
- **Error Handling**: Comprehensive loading states and error handling for API calls
- **Resource Mapping**: Frontend component referenced by key in manifest resources
- **Resolver Export Chain**: `src/index.js` → `src/resolvers/index.js` → individual resolvers

### Tech Stack

- **Runtime**: Node.js 22.x on Forge platform
- **Frontend**: React 18+ with Forge UI components (`@forge/react`)
- **Backend**: Forge Resolver API (`@forge/resolver`)
- **Communication**: Forge Bridge (`@forge/bridge`)
- **Linting**: ESLint with React Hooks plugin

### File Structure

```
JIRA-LLM-Description/
├── manifest.yml           # Forge app configuration
├── package.json           # Dependencies and scripts
├── src/
│   ├── index.js          # Resolver export entry point
│   ├── frontend/
│   │   └── issue-details.jsx # Issue details component
│   └── resolvers/
│       └── index.js      # Backend resolver functions
```

## Important Notes

**Lint Before Deploy**: Always run both `npm run lint` and `forge lint` before deploying. The Forge linter validates manifest structure and catches deployment errors early.

**Direct Component Loading**: The Issue Details component loads issue data automatically without requiring modals or additional user interactions, providing immediate access to issue information.

**JIRA API Access**: To access JIRA issue data, add `read:jira-work` scope to permissions and use `useProductContext` hook to get issue context, then `requestJira` to make API calls.

**ADF Content**: JIRA descriptions are in Atlassian Document Format (ADF). Use recursive text extraction to get plain text from nested content structures.

# During Development
`forge deploy --environment development`

`forge install --upgrade --environment development`

# Pay attention
- Use context7. Check for manifest updates.  Use Forge componenets instead of React components. Don't use HTML syntax. 
  UI Kit 1 has been deprecated on February 28, 2025; Don't use UI Kit 1. Use the latest UI Kit modules.
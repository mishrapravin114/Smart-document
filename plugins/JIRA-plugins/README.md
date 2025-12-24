# Smart Document JIRA Plugin

A Forge-based JIRA plugin that provides enhanced issue viewing capabilities through the Smart Document interface.

## Overview

This Atlassian Forge application adds a "Smart Document Issue Details" action to JIRA issues, allowing users to quickly view comprehensive issue information including key, summary, status, and description in a clean, formatted display.

## Features

- **Single Issue Action**: Clean, focused interface with one menu option
- **Auto-Loading Data**: Issue details load automatically without additional clicks
- **Comprehensive Display**: Shows issue key, summary, status, and full description
- **ADF Support**: Properly extracts and displays text from Atlassian Document Format descriptions
- **Error Handling**: Robust loading states and error handling for API calls

## Requirements

- [Atlassian Forge CLI](https://developer.atlassian.com/platform/forge/set-up-forge/)
- Node.js 18+ (app uses Node.js 22.x runtime)
- Access to a JIRA Cloud instance for development and testing
- Admin permissions on the JIRA site for app installation

## Installation & Setup

### 1. Clone and Setup
```bash
cd JIRA-LLM-Description
npm install
```

### 2. Development Commands
```bash
# Lint code for quality and errors
npm run lint

# Validate manifest and app structure
forge lint

# Auto-fix common linting issues
forge lint --fix
```

### 3. Deployment
```bash
# Deploy app to Forge
forge deploy

# Install on JIRA site (first time)
forge install

# Upgrade existing installation (after manifest changes)
forge install --upgrade
```

### 4. Development Mode
```bash
# Start local development with live reload
forge tunnel
```

## Usage

1. Navigate to any JIRA issue
2. Look for "Smart Document Issue Details" in the issue actions
3. Click to view comprehensive issue information
4. Information loads automatically and displays:
   - Issue Key
   - Summary
   - Current Status
   - Full Description (extracted from ADF format)

## Project Structure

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
├── README.md             # This file
├── Design.md             # Technical design documentation
└── CLAUDE.md             # Claude Code development guide
```

## Permissions

The app requires the following JIRA permissions:
- `read:jira-work` - Access to read JIRA issue data

## Troubleshooting

### Multiple Menu Items Appearing
If you see duplicate menu items after removing actions:
1. Run `forge deploy` to deploy manifest changes
2. Run `forge install --upgrade` to update the installation
3. Clear browser cache and refresh JIRA

### Development Issues
- Always run `forge lint` before deployment to catch errors
- Use `forge tunnel` for live development and debugging
- Check browser console for frontend errors
- Backend logs appear in the tunnel terminal

### API Errors
- Ensure `read:jira-work` permission is in manifest
- Verify the app is installed on the correct JIRA site
- Check that the issue context is available in the current view

## Contributing

1. Follow existing code patterns and conventions
2. Run linting before committing: `npm run lint && forge lint`
3. Test thoroughly in development mode with `forge tunnel`
4. Update documentation for any architectural changes

## Support

- [Forge Documentation](https://developer.atlassian.com/platform/forge/)
- [JIRA REST API Reference](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- [Forge Community](https://community.developer.atlassian.com/c/forge/)
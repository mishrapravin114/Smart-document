# Smart Document JIRA Plugin - Technical Design

## Architecture Overview

The Smart Document JIRA Plugin is built on the Atlassian Forge platform, utilizing a serverless architecture that integrates directly with JIRA Cloud. The application follows Forge's modern patterns for issue actions and JIRA API integration.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   JIRA Cloud    │    │  Forge Runtime  │    │  JIRA REST API  │
│                 │    │                 │    │                 │
│  ┌─────────────┐│    │ ┌─────────────┐ │    │                 │
│  │Issue Actions││◄──►││Document App  │ │◄──►│   Issue Data    │
│  └─────────────┘│    │ └─────────────┘ │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## Component Architecture

### 1. Frontend Layer (`src/frontend/issue-details.jsx`)

**Technology Stack:**
- React 18+ with Hooks
- Forge React UI Kit components
- Bridge API for JIRA integration

**Key Components:**
- **IssueDetailsApp**: Main component that handles issue data display
- **State Management**: Uses React hooks for local state
- **API Integration**: Leverages `useProductContext` and `requestJira`

**Data Flow:**
```
Component Mount → useProductContext → Extract Issue ID → requestJira → Display Data
```

### 2. Backend Layer (`src/resolvers/index.js`)

**Purpose:** Currently minimal, provides resolver framework for future extensions

**Architecture:**
- **Resolver Pattern**: Uses Forge Resolver API
- **Export Chain**: `index.js` → `resolvers/index.js` → `handler`
- **Extensibility**: Ready for additional backend logic if needed

### 3. Manifest Configuration (`manifest.yml`)

**Module Definition:**
```yaml
modules:
  jira:issueAction:
    - key: issue-details
      title: Smart Document Issue Details
      resource: issue-details
```

**Key Design Decisions:**
- Single issue action to avoid UI clutter
- Native rendering for optimal performance
- Minimal permissions with `read:jira-work` scope

## Data Flow Design

### 1. Issue Context Retrieval
```javascript
const context = useProductContext();
const issueId = context?.extension?.issue?.id;
```

**Design Rationale:**
- Leverages Forge's context system for automatic issue identification
- No manual parameter passing required
- Integrates seamlessly with JIRA's navigation

### 2. JIRA API Integration
```javascript
const response = await requestJira(`/rest/api/3/issue/${issueId}`);
```

**API Strategy:**
- Direct REST API calls via Forge Bridge
- Real-time data fetching (no caching for fresh data)
- Standard JIRA v3 REST API endpoints

### 3. ADF Content Processing
```javascript
const extractText = (content) => {
  if (content.type === 'text') return content.text;
  if (content.content) return content.content.map(extractText).join(' ');
  return '';
};
```

**ADF Handling Design:**
- Recursive text extraction from nested ADF structures
- Preserves text content while removing formatting
- Handles edge cases for missing or malformed content

## State Management Design

### Local Component State
```javascript
const [issueData, setIssueData] = useState(null);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);
```

**State Design Principles:**
- **Loading States**: Immediate feedback during API calls
- **Error Handling**: Graceful degradation for API failures
- **Data Separation**: Clear separation between loading, data, and error states

### Effect Management
```javascript
useEffect(() => {
  if (context) {
    fetchIssueData();
  }
}, [context]);
```

**Effect Strategy:**
- Single effect for data loading
- Context-dependent execution
- Automatic cleanup and error recovery

## User Experience Design

### 1. Auto-Loading Pattern
**Rationale:** Eliminates unnecessary user interactions
- Data loads immediately when component mounts
- No intermediate buttons or modal dialogs
- Direct display of issue information

### 2. Progressive Disclosure
**Information Hierarchy:**
1. Issue Key (most important identifier)
2. Summary (primary issue description)
3. Status (current state)
4. Description (detailed information)

### 3. Error Handling UX
```javascript
if (loading) return <Text>Loading issue data...</Text>;
if (error) return <Text>Error: {error}</Text>;
if (!issueData) return <Text>No issue data available</Text>;
```

**Error States:**
- Loading indicators for pending requests
- Clear error messages for failures
- Fallback content for missing data

## Security Design

### 1. Permission Model
```yaml
permissions:
  scopes:
    - read:jira-work
```

**Security Principles:**
- **Minimal Permissions**: Only requests necessary access
- **Scope-Based**: Uses OAuth 2.0 scopes for granular control
- **Read-Only**: No write permissions to prevent data modification

### 2. Data Handling
- **Client-Side Processing**: ADF parsing happens in browser
- **No Storage**: No persistent storage of issue data
- **Real-Time Fetching**: Always retrieves fresh data from JIRA

## Performance Design

### 1. Runtime Optimization
```yaml
app:
  runtime:
    name: nodejs22.x
    memoryMB: 256
    architecture: arm64
```

**Performance Characteristics:**
- **Modern Runtime**: Uses latest Node.js for performance
- **Efficient Architecture**: ARM64 for better performance/cost ratio
- **Minimal Memory**: 256MB sufficient for current functionality

### 2. Frontend Performance
- **Component Optimization**: Single component with minimal re-renders
- **API Efficiency**: Direct API calls without unnecessary middleware
- **Bundle Size**: Minimal dependencies for fast loading

## Extensibility Design

### 1. Component Architecture
The current design allows for easy extension:
```javascript
// Easy to add new display fields
<Text><strong>Priority:</strong> {issueData.fields.priority.name}</Text>
<Text><strong>Assignee:</strong> {issueData.fields.assignee?.displayName}</Text>
```

### 2. Resolver Framework
Backend ready for additional functionality:
```javascript
resolver.define('getIssueAnalysis', (req) => {
  // Future: Add AI analysis, custom processing, etc.
});
```

### 3. Manifest Flexibility
Easy to add new modules or modify existing ones:
```yaml
modules:
  jira:issueAction:
    - key: issue-details
    # Future: Add more actions, different module types
```

## Development & Deployment Design

### 1. Development Workflow
```bash
forge tunnel  # Live development
npm run lint  # Code quality
forge lint    # Manifest validation
```

### 2. Deployment Strategy
```bash
forge deploy              # Deploy changes
forge install --upgrade  # Apply to installations
```

**Deployment Considerations:**
- **Version Management**: Forge handles versioning automatically
- **Rollout**: Gradual deployment to minimize disruption
- **Rollback**: Easy to revert via Forge CLI

## Future Enhancements

### 1. Planned Features
- **Enhanced Issue Analysis**: AI-powered insights
- **Custom Field Display**: Support for custom JIRA fields
- **Bulk Operations**: Actions on multiple issues
- **Theming**: Custom visual themes

### 2. Architecture Evolution
- **Backend Expansion**: More sophisticated resolver logic
- **Caching Layer**: Performance optimization for frequent access
- **Integration Points**: External service connections

### 3. Scalability Considerations
- **Multi-Tenant**: Design supports multiple JIRA instances
- **Performance Monitoring**: Built-in telemetry capabilities
- **Resource Optimization**: Adaptive memory and CPU usage

## Technical Decisions Log

### 1. Why Single Issue Action?
- **User Experience**: Reduces menu complexity
- **Maintenance**: Simpler codebase and testing
- **Performance**: Lower resource usage

### 2. Why Auto-Loading vs Modal?
- **UX Research**: Users prefer immediate information
- **Technical**: Eliminates state management complexity
- **Accessibility**: Better for screen readers and keyboard navigation

### 3. Why Direct JIRA API vs Custom Backend?
- **Simplicity**: Fewer components to maintain
- **Performance**: Direct API calls are faster
- **Security**: Leverages Forge's built-in security model

### 4. Why ADF Text Extraction vs Rich Display?
- **Compatibility**: Works with all ADF content types
- **Performance**: Lightweight text rendering
- **Maintenance**: No complex ADF renderer dependencies
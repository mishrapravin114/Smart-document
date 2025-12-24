# Troubleshooting Guide

Common issues and solutions encountered during Forge JIRA app development.

## Custom Field Issues

### "Cannot read properties of null"
**Error**: `Cannot read properties of null (reading 'customfield_10092')`

**Cause**: Trying to access field definitions before they're loaded due to React's asynchronous state updates.

**Solution**:
```javascript
// ❌ WRONG: State not updated synchronously
const fieldKey = await findField(fields);
const fieldDef = fieldDefinitions[fieldKey]; // fieldDefinitions still null

// ✅ CORRECT: Return data directly
const { fieldKey, definitions } = await findField(fields);
const fieldDef = definitions[fieldKey]; // Use returned data
```

### "Operation value must be an Atlassian Document"
**Error**: `400 - Operation value must be an Atlassian Document (see the Atlassian Document Format)`

**Cause**: Rich text fields require ADF format, not plain text strings.

**Solution**:
```javascript
// ❌ WRONG: Plain text for ADF field
{ [fieldKey]: "plain text" }

// ✅ CORRECT: ADF document structure
{
  [fieldKey]: {
    type: "doc",
    version: 1,
    content: [{
      type: "paragraph",
      content: [{ type: "text", text: "content here" }]
    }]
  }
}
```

### "Field not found" Errors
**Error**: Custom field not found when searching by name.

**Cause**: Searching in field values instead of field definitions.

**Solution**:
```javascript
// ❌ WRONG: Field values don't contain names
const fieldName = issueData.fields[fieldKey].name; // undefined

// ✅ CORRECT: Fetch field definitions first
const fieldDefinitions = await fetchFieldDefinitions();
const fieldName = fieldDefinitions[fieldKey].name;
```

### Field Update 400 Errors
**Symptoms**: Field updates fail with various 400 error messages.

**Common Causes & Solutions**:

1. **Wrong field format**: Check field schema and use appropriate format
2. **Missing permissions**: Ensure `write:jira-work` in manifest.yml
3. **Invalid field value**: Some fields have specific value constraints
4. **Field not on issue type**: Field may not be available for this issue type

**Debug Steps**:
```javascript
// Log field schema to understand expected format
console.log('Field schema:', fieldDefinitions[fieldKey].schema);

// Log request body to verify format
console.log('Update body:', JSON.stringify(updateBody, null, 2));

// Check response for detailed error messages
if (!response.ok) {
  const errorData = await response.json().catch(() => ({}));
  console.error('API error details:', errorData);
}
```

## Permission Issues

### 403 Forbidden Errors
**Error**: API calls fail with 403 status.

**Causes & Solutions**:

1. **Missing scopes in manifest**: Add required permissions
   ```yaml
   permissions:
     scopes:
       - read:jira-work   # For reading data
       - write:jira-work  # For updating fields
   ```

2. **App not installed/upgraded**: After manifest changes:
   ```bash
   forge deploy
   forge install --upgrade
   ```

3. **User lacks permissions**: User may not have permissions on the issue/project

### 404 Not Found Errors
**Causes**:
- Issue doesn't exist or user can't access it
- Custom field doesn't exist on this issue type
- Wrong API endpoint

**Debug**:
```javascript
// Verify issue exists and is accessible
const issue = await requestJira(`/rest/api/3/issue/${issueId}`);

// Check available fields on this issue
console.log('Available fields:', Object.keys(issue.fields));
```

## Context and Loading Issues

### "No issue context available"
**Symptoms**: Context is null or missing issue ID.

**Causes & Solutions**:

1. **App opened outside issue context**: Ensure app is accessed from an issue
2. **Context not loaded yet**: Add proper loading states
   ```javascript
   if (!context) {
     return <Text>Loading context...</Text>;
   }

   if (!context?.extension?.issue?.id) {
     return <Text>No issue context available</Text>;
   }
   ```

3. **Module configuration issue**: Check manifest.yml module definition

### Component Not Loading
**Symptoms**: Forge app doesn't appear or shows blank.

**Debug Steps**:
1. Check browser console for JavaScript errors
2. Verify manifest.yml syntax with `forge lint`
3. Check tunnel/deployment status
4. Verify resource mapping in manifest

## API Integration Issues

### RequestJira Failures
**Common Issues**:

1. **Wrong endpoint**: Verify API endpoint exists and is correct
2. **Missing headers**: Include required headers
   ```javascript
   headers: {
     'Accept': 'application/json',
     'Content-Type': 'application/json'
   }
   ```

3. **Malformed request body**: Ensure JSON is valid
   ```javascript
   body: JSON.stringify(data) // Not just data
   ```

### Rate Limiting
**Symptoms**: Intermittent failures, 429 status codes.

**Solutions**:
- Implement retry logic with exponential backoff
- Cache API responses to reduce calls
- Batch multiple operations when possible

## Development Environment Issues

### Forge Tunnel Issues
**Symptoms**: Changes not reflected, connection errors.

**Solutions**:
1. Restart tunnel: `Ctrl+C` then `forge tunnel`
2. Clear browser cache and hard refresh
3. Check tunnel URL matches installation
4. Verify network connectivity

### Build/Deploy Failures
**Common Issues**:

1. **Linting errors**: Run `npm run lint` and `forge lint`
2. **Manifest validation**: Check manifest.yml syntax
3. **Permission changes**: Upgrade installation after manifest changes
4. **Resource references**: Ensure all referenced files exist

## Performance Issues

### Slow Loading
**Causes & Solutions**:

1. **Too many API calls**: Implement caching
2. **Large data sets**: Implement pagination or filtering
3. **Unnecessary re-renders**: Use useCallback and useMemo

### Memory Issues
**Symptoms**: App becomes unresponsive, browser crashes.

**Solutions**:
- Clear cache periodically
- Avoid storing large objects in state
- Clean up subscriptions and timers

## UI/UX Issues

### Layout Problems
**Common Issues**:
1. **Mixing HTML and Forge components**: Use only Forge UI components
2. **CSS conflicts**: Forge handles styling, avoid custom CSS
3. **Component nesting**: Follow Forge UI Kit patterns

### Button/Interaction Issues
**Problems**:
1. **Missing loading states**: Always show processing state
2. **No error feedback**: Display error messages to users
3. **Double-click handling**: Disable buttons during processing

## Debugging Strategies

### Systematic Debugging
1. **Add logging at each step**:
   ```javascript
   console.log('🔍 Step 1: Context received:', context);
   console.log('🔍 Step 2: Field definitions:', fieldDefinitions);
   console.log('🔍 Step 3: Update body:', updateBody);
   ```

2. **Check browser network tab**: Verify API requests and responses

3. **Use forge tunnel**: See real-time logs during development

4. **Test with minimal data**: Start with simple cases, add complexity

### Common Debug Points
- Context availability and structure
- Field definitions loading and caching
- API request/response format
- Error handling paths
- State update timing

## Quick Fixes Checklist

When encountering issues, check:

- [ ] Manifest permissions include required scopes
- [ ] App deployed and upgraded after changes: `forge deploy && forge install --upgrade`
- [ ] Context properly loaded before API calls
- [ ] Field definitions fetched before field operations
- [ ] Proper error handling with user feedback
- [ ] Loading states implemented for async operations
- [ ] Browser console cleared and checked for errors
- [ ] Forge lint passes: `forge lint`
- [ ] Network tab shows expected API calls

## Getting Help

1. **Check Forge documentation**: https://developer.atlassian.com/platform/forge/
2. **JIRA API reference**: https://developer.atlassian.com/cloud/jira/platform/rest/v3/
3. **Community forums**: https://community.developer.atlassian.com/c/forge/
4. **Enable detailed logging** in development for better debugging
# Forge Development Patterns

This guide contains proven patterns and best practices for Atlassian Forge development, particularly for JIRA integrations.

## React State Management in Forge

### State Declaration Patterns
```javascript
const [issueData, setIssueData] = useState(null);
const [loading, setLoading] = useState(true);
const [error, setError] = useState(null);
const [processing, setProcessing] = useState(false);
const [fieldDefinitions, setFieldDefinitions] = useState(null);
```

### Async State Update Handling
```javascript
// ❌ PROBLEM: React state updates are asynchronous
const handleAction = async () => {
  const newData = await fetchData();
  setData(newData);
  // data is still the old value here!
  processData(data); // Uses stale data
};

// ✅ SOLUTION: Use returned data directly
const handleAction = async () => {
  const newData = await fetchData();
  setData(newData); // Update for next render
  processData(newData); // Use fresh data
};
```

### Loading State Management
```javascript
const handleAsyncAction = async () => {
  setProcessing(true);
  setError(null);

  try {
    const result = await performAction();
    // Handle success
  } catch (error) {
    console.error('Action failed:', error);
    setError(`Failed to perform action: ${error.message}`);
  } finally {
    setProcessing(false);
  }
};
```

## JIRA API Integration Patterns

### Using requestJira for API Calls
```javascript
import { requestJira } from '@forge/bridge';

// GET request
const fetchIssueData = async (issueId) => {
  const response = await requestJira(`/rest/api/3/issue/${issueId}`, {
    headers: {
      'Accept': 'application/json'
    }
  });

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status} ${response.statusText}`);
  }

  return response.json();
};

// PUT request
const updateIssue = async (issueId, updateData) => {
  const response = await requestJira(`/rest/api/3/issue/${issueId}`, {
    method: 'PUT',
    headers: {
      'Accept': 'application/json',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(updateData)
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(`Update failed: ${response.status} ${response.statusText}. ${errorData.errorMessages?.join(', ') || ''}`);
  }
};
```

### Context Access Pattern
```javascript
import { useProductContext } from '@forge/react';

const MyComponent = () => {
  const context = useProductContext();

  useEffect(() => {
    const fetchData = async () => {
      if (!context?.extension?.issue?.id) {
        setError('No issue context available');
        setLoading(false);
        return;
      }

      try {
        const issueId = context.extension.issue.id;
        const data = await fetchIssueData(issueId);
        setIssueData(data);
      } catch (error) {
        setError(`Failed to load data: ${error.message}`);
      } finally {
        setLoading(false);
      }
    };

    if (context?.extension?.issue?.id) {
      fetchData();
    }
  }, [context]);
};
```

## Caching Patterns

### Simple In-Memory Caching
```javascript
const [cache, setCache] = useState({});

const getCachedData = async (key, fetchFunction) => {
  if (cache[key]) {
    console.log(`Using cached data for: ${key}`);
    return cache[key];
  }

  console.log(`Fetching fresh data for: ${key}`);
  const data = await fetchFunction();

  setCache(prev => ({
    ...prev,
    [key]: data
  }));

  return data;
};

// Usage
const fieldDefinitions = await getCachedData('field-definitions', fetchFieldDefinitions);
```

### Component-Level Caching
```javascript
const [fieldDefinitions, setFieldDefinitions] = useState(null);

const getFieldDefinitions = async () => {
  if (fieldDefinitions) {
    return fieldDefinitions;
  }

  const definitions = await fetchFieldDefinitions();
  setFieldDefinitions(definitions);
  return definitions;
};
```

## Error Handling Strategies

### Comprehensive Error Handling
```javascript
const handleApiCall = async () => {
  try {
    const response = await requestJira(apiEndpoint, options);

    if (!response.ok) {
      // Try to get detailed error information
      const errorData = await response.json().catch(() => ({}));

      let errorMessage = `API call failed: ${response.status} ${response.statusText}`;

      if (errorData.errorMessages && errorData.errorMessages.length > 0) {
        errorMessage += '. ' + errorData.errorMessages.join(', ');
      }

      if (errorData.errors && Object.keys(errorData.errors).length > 0) {
        const fieldErrors = Object.entries(errorData.errors)
          .map(([field, error]) => `${field}: ${error}`)
          .join(', ');
        errorMessage += `. Field errors: ${fieldErrors}`;
      }

      throw new Error(errorMessage);
    }

    return response.json();
  } catch (error) {
    console.error('API call failed:', error);

    // Provide user-friendly error messages
    if (error.message.includes('400')) {
      throw new Error('Invalid request data. Please check your input.');
    } else if (error.message.includes('403')) {
      throw new Error('Permission denied. Check app permissions in manifest.yml.');
    } else if (error.message.includes('404')) {
      throw new Error('Resource not found. The issue or field may not exist.');
    }

    throw error;
  }
};
```

### Error Display Pattern
```javascript
if (error) {
  return (
    <>
      <Text weight="bold">Error: {error}</Text>
      <Text>Context available: {context ? 'Yes' : 'No'}</Text>
      <Text>Issue ID: {context?.extension?.issue?.id || 'Not available'}</Text>
    </>
  );
}
```

## Component Lifecycle Patterns

### Data Loading on Mount
```javascript
useEffect(() => {
  const fetchData = async () => {
    if (!context?.extension?.issue?.id) {
      setError('No issue context available');
      setLoading(false);
      return;
    }

    try {
      const issueId = context.extension.issue.id;
      const data = await fetchIssueData(issueId);
      setIssueData(data);
      setError(null);
    } catch (error) {
      setError(`Failed to load data: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  if (context?.extension?.issue?.id) {
    fetchData();
  } else if (context) {
    setError('No issue available in current context');
    setLoading(false);
  }
}, [context]);
```

### Button Interaction Pattern
```javascript
const handleButtonClick = async () => {
  if (!issueData) {
    setError('No issue data available');
    return;
  }

  setProcessing(true);
  setError(null);

  try {
    await performAction(issueData);

    // Refresh data after successful action
    const updatedData = await fetchIssueData(issueData.id);
    setIssueData(updatedData);
  } catch (error) {
    console.error('Action failed:', error);
    setError(`Failed to perform action: ${error.message}`);
  } finally {
    setProcessing(false);
  }
};

// Button with loading state
<Button
  appearance="primary"
  onClick={handleButtonClick}
  isDisabled={processing}
>
  {processing ? 'Processing...' : 'Action Button'}
</Button>
```

## Debugging Patterns

### Console Logging Strategy
```javascript
// Use emojis and consistent prefixes for easy filtering
console.log('🚀 Component initializing...');
console.log('📋 Context received:', context);
console.log('📡 Starting API call...');
console.log('✅ API call successful:', data);
console.error('❌ API call failed:', error);
console.log('🔍 Debug data:', { variable1, variable2 });
console.log('🎨 Rendering state:', { loading, error, hasData: !!data });
```

### Development vs Production Logging
```javascript
const isDevelopment = process.env.NODE_ENV === 'development';

const debugLog = (message, data) => {
  if (isDevelopment) {
    console.log(message, data);
  }
};

debugLog('🔍 Field definitions loaded:', fieldDefinitions);
```

## Performance Patterns

### Avoiding Unnecessary Re-renders
```javascript
// Use useCallback for event handlers
const handleAction = useCallback(async () => {
  // action logic
}, [dependencies]);

// Memoize expensive calculations
const processedData = useMemo(() => {
  return expensiveCalculation(rawData);
}, [rawData]);
```

### Efficient Data Updates
```javascript
// ❌ Avoid: Frequent small updates
fields.forEach(field => {
  setProcessedFields(prev => [...prev, processField(field)]);
});

// ✅ Better: Batch updates
const processed = fields.map(processField);
setProcessedFields(processed);
```

## UI Kit Component Patterns

### Standard Component Usage
```javascript
import ForgeReconciler, { Text, Button } from '@forge/react';

// Always use Forge components, not HTML
<Text weight="bold">Issue Key: {data.key}</Text>  // ✅
<strong>{data.key}</strong>  // ❌

<Button appearance="primary" onClick={handler}>  // ✅
<button onClick={handler}>  // ❌
```

### Modal Patterns (if using modals)
```javascript
import { Modal, ModalHeader, ModalBody, ModalFooter } from '@forge/react';

const [isModalOpen, setIsModalOpen] = useState(false);

<Modal>
  <ModalHeader>
    <ModalTitle>Action Required</ModalTitle>
  </ModalHeader>
  <ModalBody>
    <Text>Content here</Text>
  </ModalBody>
  <ModalFooter>
    <Button appearance="primary" onClick={handleSubmit}>
      Submit
    </Button>
    <Button onClick={() => setIsModalOpen(false)}>
      Cancel
    </Button>
  </ModalFooter>
</Modal>
```

## Best Practices Summary

1. **Always handle async operations properly** - don't rely on React state being immediately updated
2. **Use comprehensive error handling** - provide detailed error messages for debugging
3. **Implement loading states** - show users when operations are in progress
4. **Cache expensive operations** - avoid repeated API calls for the same data
5. **Use Forge UI components** - never mix HTML elements with Forge components
6. **Log strategically** - use consistent prefixes and emojis for easy filtering
7. **Validate context and data** - always check for required data before processing
8. **Provide fallback behaviors** - handle edge cases gracefully
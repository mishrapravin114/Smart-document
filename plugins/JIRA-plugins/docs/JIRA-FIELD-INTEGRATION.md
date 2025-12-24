# JIRA Custom Field Integration Guide

This guide contains essential knowledge for working with JIRA custom fields in Forge applications, based on real implementation experience.

## Critical Concepts

### Field Detection and Metadata
- **CRITICAL**: Custom field values in JIRA issue responses do NOT contain field names or metadata
- Field metadata must be fetched separately via `/rest/api/3/field` to get field names and schemas
- Field definitions should be cached to avoid repeated API calls
- Use `fieldDefinitions[fieldId].name` to match field names, never `issueData.fields[fieldId].name`

### Permissions Required
- **Read Access**: `read:jira-work` - For fetching issue data and field definitions
- **Write Access**: `write:jira-work` - Required for updating any JIRA issue fields
- Both permissions must be declared in `manifest.yml` under `permissions.scopes`

## Field Value Formats

Custom fields require specific value formats based on their schema type:

### Plain Text Fields
**Detection**: `schema.type === 'string'`
```javascript
{ [fieldKey]: "plain text value" }
```

### Rich Text/ADF Fields
**Detection**: `schema.system === 'richtextfield'` or similar indicators
**Error when wrong**: "Operation value must be an Atlassian Document (see the Atlassian Document Format)"

```javascript
{
  [fieldKey]: {
    type: "doc",
    version: 1,
    content: [{
      type: "paragraph",
      content: [{
        type: "text",
        text: "your content here"
      }]
    }]
  }
}
```

### Select Lists
**Detection**: `schema.type === 'option'`
```javascript
{ [fieldKey]: { value: "option text" } }
```

### User Picker
**Detection**: `schema.type === 'user'`
```javascript
{ [fieldKey]: { accountId: "user-account-id" } }
```

### Multi-Value Fields
**Detection**: `schema.type === 'array'`
```javascript
{ [fieldKey]: ["value1", "value2"] }
```

## Implementation Pattern

### Complete Field Update Workflow

```javascript
// 1. Fetch field definitions with caching
const fetchFieldDefinitions = async () => {
  const response = await requestJira('/rest/api/3/field', {
    headers: { 'Accept': 'application/json' }
  });
  const fields = await response.json();

  const fieldMap = {};
  fields.forEach(field => {
    if (field.id && field.name) {
      fieldMap[field.id] = {
        name: field.name,
        custom: field.custom || false,
        schema: field.schema || null,
        clauseNames: field.clauseNames || []
      };
    }
  });

  return fieldMap;
};

// 2. Find field by name in definitions
const findFieldKeyByName = (fieldDefinitions, targetFieldName) => {
  for (const [fieldKey, fieldDef] of Object.entries(fieldDefinitions)) {
    if (fieldKey.startsWith('customfield_') && fieldDef.name) {
      if (fieldDef.name.toLowerCase().includes(targetFieldName.toLowerCase())) {
        return fieldKey;
      }
    }
  }
  return null;
};

// 3. Format value according to field schema
const formatFieldValue = (value, fieldDef) => {
  if (!fieldDef || !fieldDef.schema) {
    return value;
  }

  const schema = fieldDef.schema;

  // ADF/Rich text fields
  if (schema.system === 'richtextfield' ||
      schema.custom?.includes('textarea') ||
      schema.type === 'doc') {
    return createADFDocument(value);
  }

  // Other field types
  if (schema.type === 'option') return { value: value };
  if (schema.type === 'user') return { accountId: value };
  if (schema.type === 'array') return [value];

  return value; // Default to plain text
};

// 4. Update via JIRA REST API
const updateCustomField = async (issueId, fieldKey, value, fieldDefinitions) => {
  const fieldDef = fieldDefinitions[fieldKey];
  const formattedValue = formatFieldValue(value, fieldDef);

  const response = await requestJira(`/rest/api/3/issue/${issueId}`, {
    method: 'PUT',
    headers: {
      'Accept': 'application/json',
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      fields: {
        [fieldKey]: formattedValue
      }
    })
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(`Failed to update field: ${response.status} ${response.statusText}`);
  }
};
```

## ADF Helper Functions

### Create ADF Document from Plain Text
```javascript
const createADFDocument = (text) => ({
  type: "doc",
  version: 1,
  content: [{
    type: "paragraph",
    content: [{
      type: "text",
      text: text || ""
    }]
  }]
});
```

### Extract Plain Text from ADF
```javascript
const extractTextFromADF = (content) => {
  if (!content) return '';

  const extractText = (node) => {
    if (typeof node === 'string') return node;
    if (!node || typeof node !== 'object') return '';

    let text = '';
    if (node.text) text += node.text;
    if (node.content && Array.isArray(node.content)) {
      text += node.content.map(extractText).join('');
    }
    return text;
  };

  if (content.content && Array.isArray(content.content)) {
    return content.content.map(extractText).join(' ').trim();
  }

  return extractText(content).trim();
};
```

## State Management Patterns

### Async State Updates
```javascript
// ❌ WRONG: State not updated synchronously
const findField = async (issueFields) => {
  if (!fieldDefinitions) {
    const newFieldDefinitions = await fetchFieldDefinitions();
    setFieldDefinitions(newFieldDefinitions); // Async update
    // fieldDefinitions still null here!
  }
  return findInDefinitions(issueFields, fieldDefinitions); // Uses null
};

// ✅ CORRECT: Return data directly
const findField = async (issueFields) => {
  let definitions = fieldDefinitions;
  if (!definitions) {
    definitions = await fetchFieldDefinitions();
    setFieldDefinitions(definitions); // Update state for next time
  }
  return {
    fieldKey: findInDefinitions(issueFields, definitions),
    definitions // Return current data
  };
};
```

## Field Schema Examples

### Common Schema Patterns
```javascript
// Plain text field
{
  type: "string",
  system: "textfield"
}

// Rich text field (requires ADF)
{
  type: "doc",
  system: "richtextfield"
}

// Select list
{
  type: "option",
  custom: "com.atlassian.jira.plugin.system.customfieldtypes:select"
}

// User picker
{
  type: "user",
  system: "userpicker"
}

// Multi-line text
{
  type: "string",
  custom: "com.atlassian.jira.plugin.system.customfieldtypes:textarea"
}
```

## Best Practices

1. **Always cache field definitions** to avoid repeated API calls
2. **Handle async state updates properly** - don't rely on React state being immediately updated
3. **Provide detailed error messages** that show available fields when target field not found
4. **Use fallback to ADF format** for unknown field types in case they require structured data
5. **Log field schemas during development** to understand field type detection
6. **Test with various field types** - text, rich text, select lists, user pickers, etc.
import React, { useState, useEffect } from 'react';
import ForgeReconciler, { Text, Button, useProductContext } from '@forge/react';
import { requestJira, view } from '@forge/bridge';

const IssueDetailsApp = () => {
  console.log('🚀 IssueDetailsApp component initializing...');
  
  const [issueData, setIssueData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [fieldDefinitions, setFieldDefinitions] = useState(null);
  const context = useProductContext();

  console.log('📋 Context received:', context);

  const handleCancel = () => {
    console.log('🚫 Cancel button clicked, closing window...');
    view.close();
  };

  const extractTextFromADF = (content) => {
    if (!content) return '';

    const extractText = (node) => {
      if (typeof node === 'string') return node;
      if (!node || typeof node !== 'object') return '';

      let text = '';

      if (node.text) {
        text += node.text;
      }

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

  const fetchFieldDefinitions = async () => {
    try {
      console.log('📋 Fetching field definitions...');
      const response = await requestJira('/rest/api/3/field', {
        headers: {
          'Accept': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error(`Failed to fetch field definitions: ${response.status}`);
      }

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

      console.log('✅ Field definitions loaded:', Object.keys(fieldMap).length, 'fields');
      return fieldMap;
    } catch (error) {
      console.error('❌ Error fetching field definitions:', error);
      throw error;
    }
  };

  const findAIDescriptionField = async (issueFields) => {
    try {
      let definitions = fieldDefinitions;

      if (!definitions) {
        definitions = await fetchFieldDefinitions();
        setFieldDefinitions(definitions);
      }

      const fieldKey = findAIDescriptionFieldInDefinitions(issueFields, definitions);
      return { fieldKey, definitions };
    } catch (error) {
      console.error('❌ Error in findAIDescriptionField:', error);
      return { fieldKey: null, definitions: null };
    }
  };

  const findAIDescriptionFieldInDefinitions = (issueFields, definitions) => {
    const customFieldsInIssue = Object.keys(issueFields).filter(key => key.startsWith('customfield_'));

    for (const fieldKey of customFieldsInIssue) {
      const fieldDef = definitions[fieldKey];
      if (fieldDef && fieldDef.name) {
        const fieldName = fieldDef.name.toLowerCase();
        if (fieldName.includes('ai description')) {
          console.log(`✅ Found AI Description field: ${fieldKey} (${fieldDef.name})`);
          return fieldKey;
        }
      }
    }

    console.log('❌ AI Description field not found. Available custom fields in this issue:');
    customFieldsInIssue.forEach(fieldKey => {
      const fieldDef = definitions[fieldKey];
      const fieldName = fieldDef ? fieldDef.name : 'Unknown';
      console.log(`  - ${fieldKey}: ${fieldName}`);
    });

    return null;
  };

  const createADFDocument = (text) => {
    return {
      type: "doc",
      version: 1,
      content: [
        {
          type: "paragraph",
          content: [
            {
              type: "text",
              text: text || ""
            }
          ]
        }
      ]
    };
  };

  const formatFieldValue = (value, fieldDef) => {
    console.log('🔍 Formatting field value:', {
      value,
      fieldDef,
      schema: fieldDef?.schema
    });

    if (!fieldDef || !fieldDef.schema) {
      console.log('⚠️ No field definition or schema, using plain text');
      return value;
    }

    const schema = fieldDef.schema;

    // Check for ADF/Rich text fields first
    if (schema.system === 'richtextfield' ||
        schema.custom === 'com.atlassian.jira.plugin.system.customfieldtypes:textarea' ||
        schema.custom?.includes('richtextfield') ||
        schema.type === 'doc') {
      console.log('📝 Detected ADF/Rich text field, creating ADF document');
      return createADFDocument(value);
    }

    // Handle other field types based on schema
    if (schema.type === 'string' || schema.type === 'any') {
      console.log('📄 String/any field type');
      return value;
    }

    if (schema.type === 'array' && schema.items === 'string') {
      console.log('📋 Array of strings field type');
      return [value];
    }

    if (schema.type === 'option') {
      console.log('🎯 Option field type');
      return { value: value };
    }

    if (schema.type === 'user') {
      console.log('👤 User field type');
      return { accountId: value };
    }

    // If we get here, we might need ADF format - let's try it for unknown types
    console.log('❓ Unknown field type, trying ADF format as fallback');
    return createADFDocument(value);
  };

  const handleGenerateAI = async () => {
    console.log('🤖 Generate AI Description button clicked');

    if (!issueData) {
      setError('No issue data available');
      return;
    }

    setProcessing(true);
    setError(null);

    try {
      const description = issueData.fields.description;
      const plainTextDescription = extractTextFromADF(description);

      if (!plainTextDescription) {
        setError('No description text found to reverse');
        setProcessing(false);
        return;
      }

      const reversedDescription = plainTextDescription.split('').reverse().join('');

      const fieldResult = await findAIDescriptionField(issueData.fields);
      const { fieldKey: aiDescriptionFieldKey, definitions: currentFieldDefinitions } = fieldResult;

      if (!aiDescriptionFieldKey) {
        const customFieldsInIssue = Object.keys(issueData.fields).filter(key => key.startsWith('customfield_'));
        let errorMessage = 'AI Description field not found on this issue.';

        if (customFieldsInIssue.length > 0 && currentFieldDefinitions) {
          const availableFields = customFieldsInIssue.map(fieldKey => {
            const fieldDef = currentFieldDefinitions[fieldKey];
            const fieldName = fieldDef ? fieldDef.name : 'Unknown';
            return `${fieldName} (${fieldKey})`;
          }).join(', ');
          errorMessage += ` Available custom fields: ${availableFields}`;
        } else if (customFieldsInIssue.length === 0) {
          errorMessage += ' No custom fields found on this issue.';
        }

        setError(errorMessage);
        setProcessing(false);
        return;
      }

      if (!currentFieldDefinitions) {
        setError('Failed to load field definitions. Please try again.');
        setProcessing(false);
        return;
      }

      const issueId = issueData.id;
      const fieldDef = currentFieldDefinitions[aiDescriptionFieldKey];
      const formattedValue = formatFieldValue(reversedDescription, fieldDef);

      console.log('🔍 Field definition:', fieldDef);
      console.log('🔍 Formatted value:', formattedValue);

      const updateBody = {
        fields: {
          [aiDescriptionFieldKey]: formattedValue
        }
      };

      console.log(`🔄 Updating field ${aiDescriptionFieldKey} with reversed description`);

      console.log('🔍 Update body:', JSON.stringify(updateBody, null, 2));

      const response = await requestJira(`/rest/api/3/issue/${issueId}`, {
        method: 'PUT',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(updateBody)
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        console.error('❌ Update failed. Response:', errorData);

        // Try to get more details about the field type
        const fieldDef = fieldDefinitions[aiDescriptionFieldKey];
        console.error('❌ Field definition:', fieldDef);

        let detailedError = `Failed to update AI Description field: ${response.status} ${response.statusText}`;

        if (errorData.errorMessages && errorData.errorMessages.length > 0) {
          detailedError += '. ' + errorData.errorMessages.join(', ');
        }

        if (errorData.errors && errorData.errors[aiDescriptionFieldKey]) {
          detailedError += `. Field error: ${errorData.errors[aiDescriptionFieldKey]}`;
        }

        throw new Error(detailedError);
      }

      console.log('✅ AI Description field updated successfully');

      const updatedIssueResponse = await requestJira(`/rest/api/3/issue/${issueId}`);
      if (updatedIssueResponse.ok) {
        const updatedData = await updatedIssueResponse.json();
        setIssueData(updatedData);
      }

    } catch (error) {
      console.error('❌ Error updating AI Description:', error);
      setError(`Failed to update AI Description: ${error.message}`);
    } finally {
      setProcessing(false);
    }
  };

  useEffect(() => {
    console.log('🔄 useEffect triggered, context:', context);
    
    const fetchIssueData = async () => {
      console.log('📡 Starting to fetch issue data...');
      
      if (!context?.extension?.issue?.id) {
        console.warn('⚠️ No issue context available:', context);
        setError('No issue context available');
        setLoading(false);
        return;
      }
      
      try {
        const issueId = context.extension.issue.id;
        console.log('🎯 Fetching issue data for ID:', issueId);
        
        const response = await requestJira(`/rest/api/3/issue/${issueId}`);
        console.log('📨 API response received:', response.status);
        
        if (!response.ok) {
          throw new Error(`API request failed with status ${response.status}`);
        }
        
        const data = await response.json();
        console.log('✅ Issue data parsed successfully:', data.key);
        
        setIssueData(data);
        setError(null);
      } catch (error) {
        console.error('❌ Error fetching issue data:', error);
        setError(`Failed to load issue data: ${error.message}`);
      } finally {
        console.log('🏁 Fetch operation completed, setting loading to false');
        setLoading(false);
      }
    };

    // Only fetch if we have a valid context with issue ID
    if (context?.extension?.issue?.id) {
      console.log('✨ Valid context found, starting fetch...');
      fetchIssueData();
    } else if (context) {
      // Context exists but no issue ID - this might be expected in some contexts
      console.log('🔍 Context available but no issue ID found');
      setError('No issue available in current context');
      setLoading(false);
    } else {
      // No context yet - still loading
      console.log('⏳ Context not yet available, waiting...');
    }
  }, [context]);

  console.log('🎨 Rendering component - loading:', loading, 'error:', error, 'hasIssueData:', !!issueData);

  if (loading) {
    console.log('⏳ Rendering loading state');
    return <Text>Loading issue data...</Text>;
  }

  if (error) {
    console.log('❌ Rendering error state:', error);
    return (
      <>
        <Text weight="bold">Error: {error}</Text>
        <Text>Context available: {context ? 'Yes' : 'No'}</Text>
        <Text>Issue ID: {context?.extension?.issue?.id || 'Not available'}</Text>
      </>
    );
  }

  if (!issueData) {
    console.log('📭 Rendering no data state');
    return (
      <>
        <Text>No issue data available</Text>
        <Text>Context: {JSON.stringify(context, null, 2)}</Text>
      </>
    );
  }

  console.log('✅ Rendering success state with issue:', issueData.key);

  return (
    <>
      <Text weight="bold">Issue Key: {issueData.key}</Text>
      <Text weight="bold">Summary: {issueData.fields.summary}</Text>
      <Text weight="bold">Status: {issueData.fields.status.name}</Text>
      <Button appearance="primary" onClick={handleGenerateAI} isDisabled={processing}>
        {processing ? 'Processing...' : 'AI Processor'}
      </Button>
      <Button onClick={handleCancel}>
        Cancel
      </Button>
    </>
  );
};

console.log('🎬 Rendering IssueDetailsApp with ForgeReconciler...');

ForgeReconciler.render(
  <React.StrictMode>
    <IssueDetailsApp />
  </React.StrictMode>
);

console.log('🎭 ForgeReconciler.render completed');
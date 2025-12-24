import React, { useState, useEffect } from 'react';
import ForgeReconciler, { Text, Button, Stack, Heading, useProductContext } from '@forge/react';
import { invoke } from '@forge/bridge';

const IssueDetailsApp = () => {
  console.log('🚀 IssueDetailsApp UI Kit component initializing...');

  const [issueData, setIssueData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [message, setMessage] = useState('');
  const context = useProductContext();

  console.log('📋 Context received:', context);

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

      // Call backend resolver to get issue data
      const data = await invoke('getIssueData', { issueId });
      console.log('✅ Issue data retrieved successfully:', data.key);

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

  const handleGenerateAI = async () => {
    console.log('🤖 Generate AI Description button clicked');
    setGenerating(true);
    setMessage('');

    try {
      setMessage('🔄 Generating AI Description...');
      const result = await invoke('generateAIDescription');
      console.log('🔄 Resolver result:', result);

      if (result.success) {
        setMessage(`✅ ${result.message}`);
        // Refresh issue data to show updated field
        await fetchIssueData();
      } else {
        setMessage(`❌ Error: ${result.error}`);
      }
    } catch (error) {
      console.error('❌ Error calling generateAIDescription:', error);
      setMessage(`❌ Error: ${error.message}`);
    } finally {
      setGenerating(false);
    }
  };

  useEffect(() => {
    console.log('🔄 useEffect triggered, context:', context);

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
      <Stack space="space.100">
        <Heading size="medium">Error</Heading>
        <Text>Error: {error}</Text>
        <Text>Context available: {context ? 'Yes' : 'No'}</Text>
        <Text>Issue ID: {context?.extension?.issue?.id || 'Not available'}</Text>
      </Stack>
    );
  }

  if (!issueData) {
    console.log('📭 Rendering no data state');
    return (
      <Stack space="space.100">
        <Text>No issue data available</Text>
        <Text>Context: {JSON.stringify(context, null, 2)}</Text>
      </Stack>
    );
  }

  console.log('✅ Rendering success state with issue:', issueData.key);

  return (
    <Stack space="space.100">
      <Heading size="medium">Smart Document AI Process</Heading>
      <Text>Issue Key: {issueData.key}</Text>
      <Text>Summary: {issueData.fields.summary}</Text>
      <Text>Status: {issueData.fields.status.name}</Text>

      {message && (
        <Text>{message}</Text>
      )}

      <Stack space="space.050">
        <Button
          text={generating ? "Generating..." : "Generate AI Description"}
          onClick={handleGenerateAI}
          disabled={generating}
        />
      </Stack>
    </Stack>
  );
};

console.log('🎬 Rendering IssueDetailsApp with ForgeReconciler...');

ForgeReconciler.render(
  <React.StrictMode>
    <IssueDetailsApp />
  </React.StrictMode>
);

console.log('🎭 ForgeReconciler.render completed');
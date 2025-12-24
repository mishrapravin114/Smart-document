/**
 * Analyse.js - OpenAI integration for retrospective analysis
 */

/**
 * Main function to analyze both worked well and not well data
 */
function analyzeRetroData() {
  const lock = LockService.getScriptLock();
  
  try {
    // Try to acquire lock with 30 second timeout
    lock.waitLock(30000);
    
    SpreadsheetApp.getActiveSpreadsheet().toast('Starting analysis...', 'Analysis', 2);
    
    // Analyze worked well data
    const workedWellData = getSheetData('Worked Well');
    if (workedWellData.length > 0) {
      const workedWellAnalysis = analyzeDataWithOpenAI(workedWellData, 'worked well');
      insertAnalysisResults(workedWellAnalysis, 'Worked Well - Analysis');
    }
    
    // Analyze not well data
    const notWellData = getSheetData('Not Well');
    if (notWellData.length > 0) {
      const notWellAnalysis = analyzeDataWithOpenAI(notWellData, 'not well');
      insertAnalysisResults(notWellAnalysis, 'Not Well - Analysis');
    }
    
    SpreadsheetApp.getActiveSpreadsheet().toast('Analysis completed successfully!', 'Analysis Complete', 3);
    
  } catch (error) {
    console.log('Error during analysis: ' + error.message);
    if (error.message.includes('Could not obtain lock')) {
      SpreadsheetApp.getActiveSpreadsheet().toast('Analysis is already in progress by another user. Please try again later.', 'Analysis Busy', 5);
    } else {
      SpreadsheetApp.getActiveSpreadsheet().toast('Analysis failed: ' + error.message, 'Error', 5);
    }
  } finally {
    // Always release the lock
    lock.releaseLock();
  }
}

/**
 * Gets data from specified sheet
 */
function getSheetData(sheetName) {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = spreadsheet.getSheetByName(sheetName);
  
  if (!sheet || sheet.getLastRow() <= 1) {
    return [];
  }
  
  // Get data starting from row 2 (skip headers)
  const range = sheet.getRange(2, 2, sheet.getLastRow() - 1, 1); // Column B (Description)
  const values = range.getValues();
  
  // Convert to flat array and filter out empty cells
  return values.flat().filter(value => value && value.toString().trim() !== '');
}

/**
 * Analyzes data using OpenAI API
 */
function analyzeDataWithOpenAI(dataList, dataType) {
  const apiKey = getOpenAIKey();
  if (!apiKey) {
    throw new Error('OpenAI API key not found in secret store');
  }
  
  const prompt = `
      Analyze the following ${dataType} retrospective feedback.  
      1. Split the feedback into individual, distinct items. 
      2. Fix grammar, spelling, and punctuation.
      3. Summarize the feedback into a title without missing any important information.
      4. Remove duplicates.  
      5. Categorize each item with a theme. Limit to a max of 5 themes. 
      6. Output as a table with three columns: #, Title, Theme.
      7. Sort the output by Theme and then by Title.

      Here is the list:
      <list>
      ${dataList.map((item, index) => `${index + 1}. ${item}`).join('\n')}
      </list>

      Please respond with a structured format that can be easily parsed, with each row on a new line in the format: number|title|theme
`;

  const response = callOpenAI(apiKey, prompt);
  return parseOpenAIResponse(response);
}

/**
 * Gets OpenAI API key from script properties
 */
function getOpenAIKey() {
  try {
    const scriptProperties = PropertiesService.getScriptProperties();
    const apiKey = scriptProperties.getProperty('OPENAI_KEY');
    
    if (!apiKey || apiKey.trim() === '') {
      throw new Error('OPENAI_KEY not found in script properties. Please set it using PropertiesService.');
    }
    
    return apiKey.trim();
    
  } catch (error) {
    console.log('Error getting OpenAI key: ' + error.message);
    throw error;
  }
}

/**
 * Makes API call to OpenAI
 */
function callOpenAI(apiKey, prompt) {
  const url = 'https://api.openai.com/v1/responses';
  
  const payload = {
    model: 'gpt-4.1-mini',
    input: prompt
  };
  
  const options = {
    method: 'POST',
    headers: {
      'Authorization': 'Bearer ' + apiKey,
      'Content-Type': 'application/json'
    },
    payload: JSON.stringify(payload)
  };
  
  try {
    const response = UrlFetchApp.fetch(url, options);
    const responseCode = response.getResponseCode();
    
    if (responseCode !== 200) {
      throw new Error(`OpenAI API error: ${responseCode} - ${response.getContentText()}`);
    }
    
    const responseData = JSON.parse(response.getContentText());
    
    if (!responseData.output) {
      throw new Error('No response from OpenAI API');
    }
    
    return responseData.output;
    
  } catch (error) {
    console.log('Error calling OpenAI API: ' + error.message);
    throw error;
  }
}

/**
 * Parses OpenAI response into structured data
 */
function parseOpenAIResponse(response) {
  try {
    // Response is an array with a single element
    if (!Array.isArray(response) || response.length === 0) {
      throw new Error('Invalid response format: expected array');
    }
    
    const element = response[0];
    
    // Check if element has type="message" and status="completed"
    if (element.type !== 'message' || element.status !== 'completed') {
      throw new Error(`Invalid response element: type=${element.type}, status=${element.status}`);
    }
    
    // Check for content array
    if (!Array.isArray(element.content)) {
      throw new Error('Invalid response: content is not an array');
    }
    
    // Find content element with type="output_text"
    const outputContent = element.content.find(item => item.type === 'output_text');
    if (!outputContent || !outputContent.text) {
      throw new Error('No output_text content found in response');
    }
    
    // Parse the text content
    const lines = outputContent.text.split('\n').filter(line => line.trim() !== '');
    const parsedData = [];
    
    for (const line of lines) {
      const parts = line.split('|');
      if (parts.length >= 3) {
        parsedData.push([
          parts[0].trim(), // #
          parts[1].trim(), // text
          parts[2].trim()  // theme
        ]);
      }
    }
    
    return parsedData;
    
  } catch (error) {
    console.log('Error parsing OpenAI response: ' + error.message);
    throw new Error('Failed to parse OpenAI response');
  }
}

/**
 * Inserts analysis results into the specified sheet
 */
function insertAnalysisResults(analysisData, sheetName) {
  if (!analysisData || analysisData.length === 0) {
    return;
  }
  
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  
  // Get or create the analysis sheet
  let sheet = spreadsheet.getSheetByName(sheetName);
  if (!sheet) {
    sheet = spreadsheet.insertSheet(sheetName);
  } else {
    // Clear existing content
    sheet.clear();
  }
  
  // Add headers including Votes column
  const headers = ['#', 'Text', 'Theme', 'Votes'];
  sheet.getRange(1, 1, 1, headers.length).setValues([headers]);
  sheet.getRange(1, 1, 1, headers.length).setFontWeight('bold');
  
  // Add analysis data with initial vote counts
  if (analysisData.length > 0) {
    // Add vote column (0 votes initially) to each row
    const dataWithVotes = analysisData.map(row => [...row, 0]);
    sheet.getRange(2, 1, dataWithVotes.length, dataWithVotes[0].length).setValues(dataWithVotes);
  }
  
  // Auto-resize columns
  sheet.autoResizeColumns(1, headers.length);
  
  // Convert to table if there's data
  if (analysisData.length > 0) {
    convertToTable(sheet, headers.length, analysisData.length + 1); // +1 for header row
  }
}

/**
 * Converts a sheet range to a table using Google Sheets native functionality
 */
function convertToTable(sheet, numCols, numRows) {
  try {
    // Get the data range including headers
    const dataRange = sheet.getRange(1, 1, numRows, numCols);
    
    // Apply Google Sheets table equivalent:
    // 1. Create filter (this is the closest to "Convert to Table" functionality)
    dataRange.createFilter();
    
    // 2. Apply banded rows (Google Sheets native alternating colors)
    sheet.getRange(1, 1, numRows, numCols).applyRowBanding();
    
    console.log(`Successfully converted ${sheet.getName()} to table format using native Google Sheets functions`);
    
  } catch (error) {
    console.log(`Error converting ${sheet.getName()} to table: ${error.message}`);
  }
}
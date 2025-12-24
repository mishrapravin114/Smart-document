/**
 * Creates a custom menu when the spreadsheet opens
 */
function onOpen() {
  refreshMenus('onOpen');
}

/**
 * Refreshes the menus based on current Config Mode
 */
function refreshMenus(context) {
  const ui = SpreadsheetApp.getUi();
  const mode = getConfigMode();
  
  // Display status in status bar only when called from onEdit
  if (context !== 'onOpen') {
    SpreadsheetApp.getActiveSpreadsheet().toast(`Retro Tool - Switched to ${mode} mode`, 'Menu Updated', 2);
  }
  
  // Create menu with dynamic label based on mode
  const menuLabel = 'Retro Tool';
  const menu = ui.createMenu(menuLabel);
  
  if (mode === 'Input') {
    menu.addItem('What worked well', 'showWorkedWellDialog')
        .addItem('What did not work well', 'showNotWorkedWellDialog');
  } else if (mode === 'Analyze') {
    menu.addItem('Analyze', 'showAnalyzeDialog');
  } else if (mode === 'Voting') {
    menu.addItem('Vote Up', 'voteUp')
        .addItem('Vote Down', 'voteDown')
        .addItem('Overall Voting Status', 'showVotingStatus')
        .addItem('Item Voting Status', 'showItemVotingStatus');
    
    // Add Clear Votes option for admin users only
    if (isUserAdmin()) {
      menu.addItem('Clear Votes', 'showClearVotesDialog');
    }
  }
  
  menu.addToUi();
}

/**
 * Triggered when any cell is edited
 */
function onEdit(e) {
  const sheet = e.source.getActiveSheet();
  const range = e.range;
  
  // Check if the edit was made in the Config sheet
  if (sheet.getName() === 'Config') {
    // Check if the edited cell could affect the Mode parameter
    const editedRow = range.getRow();
    const editedCol = range.getColumn();
    
    // Get all data to check if Mode parameter was affected
    const data = sheet.getDataRange().getValues();
    
    // Look for Mode parameter row
    for (let i = 0; i < data.length; i++) {
      if (data[i][1] === 'Mode') { // Parameter column
        // If the edit was in the Mode row (parameter or value column)
        if (editedRow === i + 1 && (editedCol === 2 || editedCol === 3)) {
          refreshMenus();
          break;
        }
      }
    }
  }
}

/**
 * Gets the Mode value from the Config table
 */
function getConfigMode() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const configSheet = spreadsheet.getSheetByName('Config');
    
    if (!configSheet) {
      console.log('Config sheet not found');
      return 'Input'; // Default to Input mode
    }
    
    const data = configSheet.getDataRange().getValues();
    
    // Look for the Mode parameter in the Config table
    for (let i = 0; i < data.length; i++) {
      if (data[i][1] === 'Mode') { // Parameter column
        return data[i][2] || 'Input'; // Value column, default to 'Input'
      }
    }
    
    console.log('Mode parameter not found in Config table');
    return 'Input'; // Default to Input mode
    
  } catch (error) {
    console.log('Error reading Config: ' + error.message);
    return 'Input'; // Default to Input mode
  }
}

/**
 * Shows dialog for "What worked well" input
 */
function showWorkedWellDialog() {
  const html = HtmlService.createHtmlOutputFromFile('WorkedWellDialog')
    .setWidth(400)
    .setHeight(300);
  const ui = SpreadsheetApp.getUi();
  ui.showModalDialog(html, 'What worked well?');
}

/**
 * Shows dialog for "What did not work well" input
 */
function showNotWorkedWellDialog() {
  const html = HtmlService.createHtmlOutputFromFile('NotWorkedWellDialog')
    .setWidth(400)
    .setHeight(300);
  const ui = SpreadsheetApp.getUi();
  ui.showModalDialog(html, 'What did not work well?');
}

/**
 * Shows dialog for Analyze functionality
 */
function showAnalyzeDialog() {
  const ui = SpreadsheetApp.getUi();
  
  // Check if there are entries in both sheets
  const entryCounts = getRetroCounts();
  if (entryCounts.workedWell === 0 && entryCounts.notWell === 0) {
    SpreadsheetApp.getActiveSpreadsheet().toast('Please add at least one entry in either "Worked Well" or "Not Well" before analyzing.', 'No Data Found', 3);
    return;
  }
  
  // Start the analysis process
  const response = ui.alert('Ready to Analyze', 
    `Found ${entryCounts.workedWell} "Worked Well" entries and ${entryCounts.notWell} "Not Well" entries.\n\nDo you want to proceed with LLM analysis?`, 
    ui.ButtonSet.YES_NO);
  
  if (response === ui.Button.YES) {
    analyzeRetroData();
  }
}

/**
 * Gets the count of entries in Worked Well and Not Well sheets
 */
function getRetroCounts() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  
  try {
    // Check Worked Well sheet
    const workedWellSheet = spreadsheet.getSheetByName('Worked Well');
    let workedWellCount = 0;
    if (workedWellSheet) {
      const lastRow = workedWellSheet.getLastRow();
      workedWellCount = lastRow > 1 ? lastRow - 1 : 0; // Subtract 1 for header row
    }
    
    // Check Not Well sheet
    const notWellSheet = spreadsheet.getSheetByName('Not Well');
    let notWellCount = 0;
    if (notWellSheet) {
      const lastRow = notWellSheet.getLastRow();
      notWellCount = lastRow > 1 ? lastRow - 1 : 0; // Subtract 1 for header row
    }
    
    return {
      workedWell: workedWellCount,
      notWell: notWellCount
    };
    
  } catch (error) {
    console.log('Error getting retro counts: ' + error.message);
    return {
      workedWell: 0,
      notWell: 0
    };
  }
}

/**
 * Processes the form submission and adds data to appropriate sheet
 */
function processFormSubmission(text, tableType) {
  const lock = LockService.getDocumentLock();
  
  try {
    // Try to acquire lock with 10 second timeout for form submissions
    lock.waitLock(10000);
    
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheetName = tableType === 'worked' ? 'Worked Well' : 'Not Well';
    
    // Get or create the appropriate sheet
    let sheet = getOrCreateSheet(spreadsheet, sheetName);
    
    // Get the next row number for the sheet
    let nextRow = sheet.getLastRow() + 1;
    
    // If sheet is empty, add headers
    if (nextRow === 1) {
      sheet.getRange(1, 1).setValue('#');
      sheet.getRange(1, 2).setValue('Description');
      sheet.getRange(1, 1, 1, 2).setFontWeight('bold');
      nextRow = 2;
    }
    
    // Add the data
    sheet.getRange(nextRow, 1).setValue(nextRow - 1); // Auto-incrementing #
    sheet.getRange(nextRow, 2).setValue(text); // Text content
    
  } catch (error) {
    console.log('Error during form submission: ' + error.message);
    if (error.message.includes('Could not obtain lock')) {
      SpreadsheetApp.getActiveSpreadsheet().toast('Another user is currently updating the sheet. Please try again.', 'Sheet Busy', 3);
    } else {
      SpreadsheetApp.getActiveSpreadsheet().toast('Failed to save entry: ' + error.message, 'Error', 5);
    }
    throw error;
  } finally {
    // Always release the lock
    lock.releaseLock();
  }
}

/**
 * Gets existing sheet or creates a new one
 */
function getOrCreateSheet(spreadsheet, sheetName) {
  let sheet = spreadsheet.getSheetByName(sheetName);
  
  // If sheet doesn't exist, create it
  if (!sheet) {
    sheet = spreadsheet.insertSheet(sheetName);
  }
  
  return sheet;
}

/**
 * Handles Vote Up functionality
 */
function voteUp() {
  processVote(1);
}

/**
 * Handles Vote Down functionality
 */
function voteDown() {
  processVote(-1);
}

/**
 * Shows item voting status for the currently selected row
 */
function showItemVotingStatus() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const activeSheet = spreadsheet.getActiveSheet();
    const activeRange = spreadsheet.getActiveRange();
    
    // Validate sheet name
    const sheetName = activeSheet.getName();
    if (sheetName !== 'Worked Well - Analysis' && sheetName !== 'Not Well - Analysis') {
      SpreadsheetApp.getUi().alert('Invalid Sheet', 
        'Please select a cell in either "Worked Well - Analysis" or "Not Well - Analysis" sheet to view item voting status.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Validate cell selection
    if (!activeRange || activeRange.getNumRows() !== 1 || activeRange.getNumColumns() !== 1) {
      SpreadsheetApp.getUi().alert('Invalid Selection', 
        'Please select a single cell in a data row to view item voting status.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    const row = activeRange.getRow();
    
    // Silently ignore header row selection
    if (row <= 1) {
      SpreadsheetApp.getUi().alert('Invalid Row', 
        'Please select a cell in a data row (not the header row) to view item voting status.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Validate column (must be in #, Text, or Theme column)
    const col = activeRange.getColumn();
    if (col < 1 || col > 3) {
      SpreadsheetApp.getUi().alert('Invalid Column', 
        'Please select a cell in the "#", "Text", or "Theme" column to view item voting status.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Get item details
    const itemNumber = activeSheet.getRange(row, 1).getValue();
    const itemText = activeSheet.getRange(row, 2).getValue();
    const itemTheme = activeSheet.getRange(row, 3).getValue();
    const totalVotes = activeSheet.getRange(row, 4).getValue() || 0;
    
    // Validate cell has content
    if (!itemText || itemText.toString().trim() === '') {
      SpreadsheetApp.getUi().alert('Empty Item', 
        'Please select a row with content to view voting status.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Get current user's votes on this item
    const userEmail = getUserEmail();
    const userVotesOnItem = getUserItemNetVotes(userEmail, sheetName, row);
    
    // Build status message
    let message = `Item Voting Status\n\n`;
    message += `Your Email: ${userEmail}\n`;
    message += `Sheet: ${sheetName}\n`;
    message += `Item #: ${itemNumber}\n`;
    message += `Text: ${itemText}\n`;
    if (itemTheme && itemTheme.toString().trim() !== '') {
      message += `Theme: ${itemTheme}\n`;
    }
    message += `\nItem Total Votes: ${totalVotes}\n`;
    message += `Your Votes on This Item: ${userVotesOnItem}`;
    
    SpreadsheetApp.getUi().alert('Item Voting Status', message, SpreadsheetApp.getUi().ButtonSet.OK);
    
  } catch (error) {
    console.log('Error showing item voting status: ' + error.message);
    SpreadsheetApp.getUi().alert('Error', 'Unable to retrieve item voting status: ' + error.message, SpreadsheetApp.getUi().ButtonSet.OK);
  }
}

/**
 * Shows clear votes confirmation dialog (admin only)
 */
function showClearVotesDialog() {
  try {
    // Double-check admin status
    if (!isUserAdmin()) {
      SpreadsheetApp.getUi().alert('Access Denied', 
        'You do not have administrator privileges to clear votes.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    const ui = SpreadsheetApp.getUi();
    
    // First confirmation
    const response1 = ui.alert('Clear All Votes - Confirmation', 
      'Are you sure you want to clear ALL votes from all users?\n\nThis action will:\n• Reset all vote counts to 0\n• Clear the voting history\n• Cannot be undone\n\nDo you want to continue?', 
      ui.ButtonSet.YES_NO);
    
    if (response1 === ui.Button.YES) {
      // Second confirmation for extra safety
      const response2 = ui.alert('Final Confirmation', 
        'This will permanently delete ALL voting data.\n\nAre you absolutely sure?', 
        ui.ButtonSet.YES_NO);
      
      if (response2 === ui.Button.YES) {
        clearAllVotes();
      } else {
        SpreadsheetApp.getActiveSpreadsheet().toast('Vote clearing cancelled.', 'Cancelled', 2);
      }
    } else {
      SpreadsheetApp.getActiveSpreadsheet().toast('Vote clearing cancelled.', 'Cancelled', 2);
    }
    
  } catch (error) {
    console.log('Error showing clear votes dialog: ' + error.message);
    SpreadsheetApp.getUi().alert('Error', 'Unable to show clear votes dialog: ' + error.message, SpreadsheetApp.getUi().ButtonSet.OK);
  }
}

/**
 * Shows voting status for the current user
 */
function showVotingStatus() {
  try {
    const userEmail = getUserEmail();
    const maxVotes = getMaxVotes();
    const totalVotes = getUserVoteCount(userEmail);
    
    // Get detailed breakdown by sheet
    const votingBreakdown = getVotingBreakdown(userEmail);
    
    // Build status message
    let message = `Voting Status for: ${userEmail}\n\n`;
    message += `Total Votes Cast: ${totalVotes}`;
    
    if (maxVotes > 0) {
      const remaining = maxVotes - totalVotes;
      message += ` of ${maxVotes} allowed\n`;
      message += `Remaining Votes: ${remaining}\n\n`;
    } else {
      message += ` (unlimited voting enabled)\n\n`;
    }
    
    // Add breakdown by sheet
    if (votingBreakdown.workedWell > 0 || votingBreakdown.notWell > 0) {
      message += `Vote Distribution:\n`;
      if (votingBreakdown.workedWell > 0) {
        message += `• Worked Well Analysis: ${votingBreakdown.workedWell} votes\n`;
      }
      if (votingBreakdown.notWell > 0) {
        message += `• Not Well Analysis: ${votingBreakdown.notWell} votes\n`;
      }
    } else {
      message += `No votes cast yet.`;
    }
    
    SpreadsheetApp.getUi().alert('Voting Status', message, SpreadsheetApp.getUi().ButtonSet.OK);
    
  } catch (error) {
    console.log('Error showing voting status: ' + error.message);
    SpreadsheetApp.getUi().alert('Error', 'Unable to retrieve voting status: ' + error.message, SpreadsheetApp.getUi().ButtonSet.OK);
  }
}

/**
 * Processes voting for selected cell
 */
function processVote(voteValue) {
  const lock = LockService.getDocumentLock();
  
  try {
    // Try to acquire lock with 5 second timeout for voting
    lock.waitLock(5000);
    
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const activeSheet = spreadsheet.getActiveSheet();
    const activeRange = spreadsheet.getActiveRange();
    
    // Validate sheet name
    const sheetName = activeSheet.getName();
    if (sheetName !== 'Worked Well - Analysis' && sheetName !== 'Not Well - Analysis') {
      SpreadsheetApp.getUi().alert('Invalid Sheet', 
        'Please select a cell in either "Worked Well - Analysis" or "Not Well - Analysis" sheet to vote.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Validate cell selection
    if (!activeRange || activeRange.getNumRows() !== 1 || activeRange.getNumColumns() !== 1) {
      SpreadsheetApp.getUi().alert('Invalid Selection', 
        'Please select a single cell in a data row to vote.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    const row = activeRange.getRow();
    const col = activeRange.getColumn();
    
    // Silently ignore header row selection
    if (row <= 1) {
      return;
    }
    
    // Validate column (must be in #, Text, or Theme column)
    if (col < 1 || col > 3) {
      SpreadsheetApp.getUi().alert('Invalid Column', 
        'Please select a cell in the "# (ID)", "Text", or "Theme" column to vote.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Validate cell has content
    const cellValue = activeRange.getValue();
    if (!cellValue || cellValue.toString().trim() === '') {
      SpreadsheetApp.getUi().alert('Empty Cell', 
        'Please select a cell with content to vote on.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Get user information for vote tracking
    const userEmail = getUserEmail();
    
    // Get vote counts before making any changes (for accurate remaining count calculation)
    const maxVotes = getMaxVotes();
    const currentUserVotes = getUserVoteCount(userEmail);
    
    // Check Max Votes limit for vote up
    if (voteValue > 0) { // Vote Up
      if (maxVotes > 0) { // Only check limit if Max Votes is set
        if (currentUserVotes >= maxVotes) {
          SpreadsheetApp.getUi().alert('Vote Limit Reached', 
            `You have reached the maximum vote limit (${maxVotes}). Cannot cast more votes.`, 
            SpreadsheetApp.getUi().ButtonSet.OK);
          return;
        }
      }
    }
    
    // Get current net votes for this user+item
    const currentNetVotes = getUserItemNetVotes(userEmail, sheetName, row);
    
    // Check vote down restriction: user can only vote down if they have net positive votes
    if (voteValue < 0) { // Vote Down
      if (currentNetVotes <= 0) {
        SpreadsheetApp.getUi().alert('Cannot Vote Down', 
          `You have no remaining up votes on this item (current: ${currentNetVotes}). You can only vote down on items you have previously voted up.`, 
          SpreadsheetApp.getUi().ButtonSet.OK);
        return;
      }
    }
    
    // Initialize votes column if it doesn't exist
    initializeVotesColumn(activeSheet);
    
    // Get current vote count and update
    const votesCol = 4; // Column D for votes
    const currentVotes = activeSheet.getRange(row, votesCol).getValue() || 0;
    const newVotes = Number(currentVotes) + voteValue;
    
    activeSheet.getRange(row, votesCol).setValue(newVotes);
    
    // Record user vote in tracking sheet
    const voteType = voteValue > 0 ? 'up' : 'down';
    recordUserVote(userEmail, sheetName, row, voteType);
    
    // Get updated net votes for this item after voting
    const updatedNetVotes = getUserItemNetVotes(userEmail, sheetName, row);
    
    // Create success message with vote count info
    let message = `Vote ${voteType} registered! Item total: ${newVotes} | Your votes on this item: ${updatedNetVotes}`;
    
    // Add remaining votes info if Max Votes is configured and it's a vote up
    if (voteValue > 0) {
      if (maxVotes > 0) {
        // Calculate remaining votes based on count before this vote, minus 1 for the current vote
        const remaining = maxVotes - currentUserVotes - 1;
        message += ` | Total remaining: ${remaining}/${maxVotes}`;
      }
    }
    
    SpreadsheetApp.getActiveSpreadsheet().toast(message, 'Vote Recorded', 4);
    
  } catch (error) {
    console.log('Error during voting: ' + error.message);
    if (error.message.includes('Could not obtain lock')) {
      SpreadsheetApp.getActiveSpreadsheet().toast('Another user is currently voting. Please try again.', 'Voting Busy', 3);
    } else {
      SpreadsheetApp.getActiveSpreadsheet().toast('Failed to record vote: ' + error.message, 'Error', 5);
    }
  } finally {
    // Always release the lock
    lock.releaseLock();
  }
}

/**
 * Initializes the Votes column in analysis sheets if it doesn't exist
 */
function initializeVotesColumn(sheet) {
  const headerRange = sheet.getRange(1, 4);
  const headerValue = headerRange.getValue();
  
  if (!headerValue || headerValue !== 'Votes') {
    // Add Votes header
    headerRange.setValue('Votes');
    headerRange.setFontWeight('bold');
    
    // Initialize all existing data rows with 0 votes
    const lastRow = sheet.getLastRow();
    if (lastRow > 1) {
      const votesRange = sheet.getRange(2, 4, lastRow - 1, 1);
      const initialVotes = Array(lastRow - 1).fill([0]);
      votesRange.setValues(initialVotes);
    }
  }
}

/**
 * Gets or creates the Voting sheet for tracking individual votes with net vote tracking
 */
function getOrCreateVotingSheet() {
  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  let votingSheet = spreadsheet.getSheetByName('Voting');
  
  if (!votingSheet) {
    // Create new Voting sheet with simplified structure
    votingSheet = spreadsheet.insertSheet('Voting');
    
    // Add headers without Item ID column
    const headers = ['User Email', 'Sheet Name', 'Row', 'Net Votes', 'Last Vote Type', 'Last Updated'];
    votingSheet.getRange(1, 1, 1, headers.length).setValues([headers]);
    votingSheet.getRange(1, 1, 1, headers.length).setFontWeight('bold');
    
    // Auto-resize columns
    votingSheet.autoResizeColumns(1, headers.length);
  }
  
  return votingSheet;
}

/**
 * Gets the Admin email from the Config table
 */
function getAdminEmail() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const configSheet = spreadsheet.getSheetByName('Config');
    
    if (!configSheet) {
      console.log('Config sheet not found');
      return ''; // Default to no admin
    }
    
    const data = configSheet.getDataRange().getValues();
    
    // Look for the Admin parameter in the Config table
    for (let i = 0; i < data.length; i++) {
      if (data[i][1] === 'Admin') { // Parameter column
        return data[i][2] || ''; // Value column, default to empty
      }
    }
    
    console.log('Admin parameter not found in Config table');
    return ''; // Default to no admin
    
  } catch (error) {
    console.log('Error reading Admin from Config: ' + error.message);
    return ''; // Default to no admin
  }
}

/**
 * Checks if the current user is an admin
 */
function isUserAdmin() {
  try {
    const userEmail = getUserEmail();
    const adminEmail = getAdminEmail();
    
    if (!adminEmail || adminEmail.trim() === '') {
      return false; // No admin configured
    }
    
    return userEmail.toLowerCase() === adminEmail.toLowerCase();
  } catch (error) {
    console.log('Error checking admin status: ' + error.message);
    return false; // Default to non-admin on error
  }
}

/**
 * Gets the Max Votes value from the Config table
 */
function getMaxVotes() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const configSheet = spreadsheet.getSheetByName('Config');
    
    if (!configSheet) {
      console.log('Config sheet not found');
      return 0; // Default to unlimited votes
    }
    
    const data = configSheet.getDataRange().getValues();
    
    // Look for the Max Votes parameter in the Config table
    for (let i = 0; i < data.length; i++) {
      if (data[i][1] === 'Max Votes') { // Parameter column
        const maxVotes = Number(data[i][2]) || 0; // Value column, default to 0 (unlimited)
        return maxVotes;
      }
    }
    
    console.log('Max Votes parameter not found in Config table');
    return 0; // Default to unlimited votes
    
  } catch (error) {
    console.log('Error reading Max Votes from Config: ' + error.message);
    return 0; // Default to unlimited votes
  }
}

/**
 * Gets current user's email with multiple fallback methods
 */
function getUserEmail() {
  try {
    // Method 1: Try Session.getActiveUser() first
    const user = Session.getActiveUser();
    const email = user.getEmail();
    
    console.log('Session.getActiveUser() email:', email);
    
    if (email && email.trim() !== '' && email !== 'unknown@user.com') {
      // Cache successful email for future use
      PropertiesService.getScriptProperties().setProperty('USER_EMAIL', email);
      return email;
    }
    
    console.log('Session.getActiveUser() returned empty or unknown email, trying alternatives...');
    return tryAlternativeUserIdentification();
    
  } catch (error) {
    console.log('Session.getActiveUser() failed:', error.message);
    return tryAlternativeUserIdentification();
  }
}

/**
 * Tries alternative methods to identify the user
 */
function tryAlternativeUserIdentification() {
  try {
    // Method 2: Check cached email from previous sessions
    const cachedEmail = PropertiesService.getScriptProperties().getProperty('USER_EMAIL');
    if (cachedEmail && cachedEmail !== 'unknown@user.com') {
      console.log('Using cached email:', cachedEmail);
      return cachedEmail;
    }
    
    // Method 3: Try Session.getEffectiveUser()
    const effectiveUser = Session.getEffectiveUser();
    const effectiveEmail = effectiveUser.getEmail();
    console.log('Session.getEffectiveUser() email:', effectiveEmail);
    
    if (effectiveEmail && effectiveEmail.trim() !== '' && effectiveEmail !== 'unknown@user.com') {
      PropertiesService.getScriptProperties().setProperty('USER_EMAIL', effectiveEmail);
      return effectiveEmail;
    }
    
    // Method 4: Try to get spreadsheet owner (if user has access)
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const file = DriveApp.getFileById(spreadsheet.getId());
    const ownerEmail = file.getOwner().getEmail();
    console.log('Spreadsheet owner email:', ownerEmail);
    
    if (ownerEmail && ownerEmail.trim() !== '') {
      PropertiesService.getScriptProperties().setProperty('USER_EMAIL', ownerEmail);
      return ownerEmail;
    }
    
  } catch (error) {
    console.log('Alternative identification methods failed:', error.message);
  }
  
  // Method 5: Final fallback - prompt user for email
  return promptUserForEmail();
}

/**
 * Prompts user to enter their email address for identification
 */
function promptUserForEmail() {
  try {
    const ui = SpreadsheetApp.getUi();
    const response = ui.prompt(
      'User Identification Required',
      'The system cannot automatically identify your email address.\nPlease enter your email address for vote tracking:',
      ui.ButtonSet.OK_CANCEL
    );
    
    if (response.getSelectedButton() === ui.Button.OK) {
      const email = response.getResponseText().trim();
      
      // Basic email validation
      if (email.includes('@') && email.includes('.')) {
        console.log('User provided email:', email);
        // Store in script properties for future use
        PropertiesService.getScriptProperties().setProperty('USER_EMAIL', email);
        return email;
      } else {
        ui.alert('Invalid Email', 'Please enter a valid email address.', ui.ButtonSet.OK);
        return promptUserForEmail(); // Try again
      }
    }
    
    console.log('User cancelled email prompt');
    return 'unknown@user.com';
    
  } catch (error) {
    console.log('Error prompting for email:', error.message);
    return 'unknown@user.com';
  }
}

/**
 * Gets the net vote balance for a specific user and item
 */
function getUserItemNetVotes(userEmail, sheetName, row) {
  try {
    const votingSheet = getOrCreateVotingSheet();
    const data = votingSheet.getDataRange().getValues();
    
    // Skip header row, find matching user+item record
    for (let i = 1; i < data.length; i++) {
      const [email, sheet, voteRow, netVotes] = data[i];
      
      // Convert both row numbers to numbers for proper comparison
      const rowNumber = Number(row);
      const voteRowNumber = Number(voteRow);
      
      if (email === userEmail && 
          sheet === sheetName && 
          voteRowNumber === rowNumber) {
        return Number(netVotes) || 0;
      }
    }
    
    return 0; // No previous votes on this item
  } catch (error) {
    console.log('Error getting user item net votes: ' + error.message);
    return 0; // Default to 0 on error
  }
}


/**
 * Gets voting breakdown by sheet for a specific user
 */
function getVotingBreakdown(userEmail) {
  try {
    const votingSheet = getOrCreateVotingSheet();
    const data = votingSheet.getDataRange().getValues();
    
    let workedWellVotes = 0;
    let notWellVotes = 0;
    
    // Skip header row, sum net votes by sheet
    for (let i = 1; i < data.length; i++) {
      const [email, sheetName, , netVotes] = data[i];
      
      if (email === userEmail) {
        const netVoteValue = Number(netVotes) || 0;
        if (netVoteValue > 0) {
          if (sheetName === 'Worked Well - Analysis') {
            workedWellVotes += netVoteValue;
          } else if (sheetName === 'Not Well - Analysis') {
            notWellVotes += netVoteValue;
          }
        }
      }
    }
    
    return {
      workedWell: workedWellVotes,
      notWell: notWellVotes
    };
  } catch (error) {
    console.log('Error getting voting breakdown: ' + error.message);
    return {
      workedWell: 0,
      notWell: 0
    };
  }
}

/**
 * Gets the count of votes a user has cast (only up votes count toward limit)
 */
function getUserVoteCount(userEmail) {
  try {
    const votingSheet = getOrCreateVotingSheet();
    const data = votingSheet.getDataRange().getValues();
    
    let voteCount = 0;
    // Skip header row, sum all positive net votes for this user
    for (let i = 1; i < data.length; i++) {
      const [email, , , netVotes] = data[i];
      
      if (email === userEmail) {
        const netVoteValue = Number(netVotes) || 0;
        if (netVoteValue > 0) {
          voteCount += netVoteValue; // Add positive net votes to total
        }
      }
    }
    
    return voteCount;
  } catch (error) {
    console.log('Error getting user vote count: ' + error.message);
    return 0; // Default to 0 on error
  }
}

/**
 * Utility function to clear cached user email (for testing/debugging)
 * This function can be called manually from the Apps Script editor
 */
function clearCachedUserEmail() {
  try {
    PropertiesService.getScriptProperties().deleteProperty('USER_EMAIL');
    console.log('Cached user email cleared');
    SpreadsheetApp.getActiveSpreadsheet().toast('Cached user email cleared. Next vote will prompt for email identification.', 'Email Cache Cleared', 3);
  } catch (error) {
    console.log('Error clearing cached email: ' + error.message);
  }
}


/**
 * Checks if user has net positive votes on a specific item (can vote down)
 */
function hasUserVotedUp(userEmail, sheetName, row) {
  try {
    // Check if user has net positive votes on this item
    const netVotes = getUserItemNetVotes(userEmail, sheetName, row);
    return netVotes > 0;
  } catch (error) {
    console.log('Error checking user vote history: ' + error.message);
    return false; // Default to false on error
  }
}

/**
 * Updates or inserts user vote record with net vote tracking
 */
function updateUserItemVotes(userEmail, sheetName, row, newNetVotes, lastVoteType) {
  try {
    const votingSheet = getOrCreateVotingSheet();
    const data = votingSheet.getDataRange().getValues();
    const timestamp = new Date();
    
    // Skip header row, find existing record
    for (let i = 1; i < data.length; i++) {
      const [email, sheet, voteRow] = data[i];
      
      // Convert both row numbers to numbers for proper comparison
      const rowNumber = Number(row);
      const voteRowNumber = Number(voteRow);
      
      if (email === userEmail && 
          sheet === sheetName && 
          voteRowNumber === rowNumber) {
        // Update existing record
        const updateRow = i + 1; // Convert to 1-based row number
        votingSheet.getRange(updateRow, 4).setValue(newNetVotes); // Net Votes column
        votingSheet.getRange(updateRow, 5).setValue(lastVoteType); // Last Vote Type column
        votingSheet.getRange(updateRow, 6).setValue(timestamp); // Last Updated column
        return;
      }
    }
    
    
    // No existing record found, insert new one
    const newRowNum = votingSheet.getLastRow() + 1;
    const voteData = [userEmail, sheetName, row, newNetVotes, lastVoteType, timestamp];
    votingSheet.getRange(newRowNum, 1, 1, voteData.length).setValues([voteData]);
    
  } catch (error) {
    console.log('Error updating user item votes: ' + error.message);
    throw error;
  }
}

/**
 * Clears all voting data (admin only)
 */
function clearAllVotes() {
  const lock = LockService.getDocumentLock();
  
  try {
    // Triple-check admin status
    if (!isUserAdmin()) {
      SpreadsheetApp.getUi().alert('Access Denied', 
        'You do not have administrator privileges to clear votes.', 
        SpreadsheetApp.getUi().ButtonSet.OK);
      return;
    }
    
    // Try to acquire lock with 10 second timeout
    lock.waitLock(10000);
    
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    
    // Clear Voting sheet data (keep headers)
    const votingSheet = getOrCreateVotingSheet();
    const lastRow = votingSheet.getLastRow();
    if (lastRow > 1) {
      // Delete all data rows, keeping only the header
      votingSheet.getRange(2, 1, lastRow - 1, 6).clearContent();
    }
    
    // Clear votes column in Worked Well - Analysis sheet
    const workedWellAnalysisSheet = spreadsheet.getSheetByName('Worked Well - Analysis');
    if (workedWellAnalysisSheet) {
      const lastRowWW = workedWellAnalysisSheet.getLastRow();
      if (lastRowWW > 1) {
        // Reset votes column (D) to 0 for all data rows
        const votesRange = workedWellAnalysisSheet.getRange(2, 4, lastRowWW - 1, 1);
        const zeroValues = Array(lastRowWW - 1).fill([0]);
        votesRange.setValues(zeroValues);
      }
    }
    
    // Clear votes column in Not Well - Analysis sheet
    const notWellAnalysisSheet = spreadsheet.getSheetByName('Not Well - Analysis');
    if (notWellAnalysisSheet) {
      const lastRowNW = notWellAnalysisSheet.getLastRow();
      if (lastRowNW > 1) {
        // Reset votes column (D) to 0 for all data rows
        const votesRange = notWellAnalysisSheet.getRange(2, 4, lastRowNW - 1, 1);
        const zeroValues = Array(lastRowNW - 1).fill([0]);
        votesRange.setValues(zeroValues);
      }
    }
    
    SpreadsheetApp.getActiveSpreadsheet().toast('All votes have been successfully cleared.', 'Votes Cleared', 3);
    
  } catch (error) {
    console.log('Error clearing votes: ' + error.message);
    if (error.message.includes('Could not obtain lock')) {
      SpreadsheetApp.getActiveSpreadsheet().toast('Another user is currently using the sheet. Please try again.', 'Sheet Busy', 3);
    } else {
      SpreadsheetApp.getUi().alert('Error', 'Failed to clear votes: ' + error.message, SpreadsheetApp.getUi().ButtonSet.OK);
    }
  } finally {
    // Always release the lock
    lock.releaseLock();
  }
}

/**
 * Records a user's vote in the Voting sheet (legacy function - now uses net vote tracking)
 */
function recordUserVote(userEmail, sheetName, row, voteType) {
  try {
    // Get current net votes for this user+item
    const currentNetVotes = getUserItemNetVotes(userEmail, sheetName, row);
    
    // Calculate new net votes based on vote type
    const voteValue = voteType === 'up' ? 1 : -1;
    const newNetVotes = currentNetVotes + voteValue;
    
    // Update with net vote tracking
    updateUserItemVotes(userEmail, sheetName, row, newNetVotes, voteType);
    
  } catch (error) {
    console.log('Error recording user vote: ' + error.message);
    throw error;
  }
}

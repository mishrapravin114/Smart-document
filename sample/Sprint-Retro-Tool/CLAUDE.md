# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Google Apps Script project that implements a Sprint Retrospective Tool for Google Sheets. The application creates custom menu items in Google Sheets to collect feedback about what worked well and what didn't work well during sprint retrospectives, with OpenAI integration for analysis.

## Architecture

### Core Components

- **Code.js**: Main Google Apps Script file containing core UI and data handling functions
  - `onOpen()` & `onEdit()`: Creates/refreshes custom menu based on config mode changes
  - `getConfigMode()`: Reads mode from Config sheet to determine UI behavior (Input/Analyze/Voting)
  - `processFormSubmission()`: Handles form data with document locking for concurrency
  - `processVote()`: Handles voting functionality with validation and locking
  - `getOrCreateSheet()`: Utility to manage sheet creation and header setup

- **Analyse.js**: OpenAI integration module for retrospective data analysis
  - `analyzeRetroData()`: Main analysis orchestrator with script-level locking
  - `analyzeDataWithOpenAI()`: Constructs prompts and calls OpenAI API
  - `callOpenAI()`: HTTP client for OpenAI API with error handling
  - `parseOpenAIResponse()`: Parses structured analysis results from API response
  - `insertAnalysisResults()`: Creates analysis sheets with voting capabilities

- **HTML Dialog Files**: 
  - `WorkedWellDialog.html`: UI for "What worked well" feedback collection
  - `NotWorkedWellDialog.html`: UI for "What didn't work well" feedback collection
  - `Dialog.html`: Generic dialog template (appears unused)

- **appsscript.json**: Google Apps Script manifest defining permissions and runtime settings

### Data Architecture

The tool operates on Google Sheets with a structured workflow:

**Configuration**:
- **Config Sheet**: Controls application mode (Input/Analyze/Voting) with real-time menu updates

**Data Collection**:
- **Worked Well Sheet**: Positive feedback entries with auto-incrementing IDs
- **Not Well Sheet**: Improvement feedback entries with auto-incrementing IDs

**Analysis Output**:
- **Worked Well - Analysis**: AI-processed themes and categorized feedback with voting
- **Not Well - Analysis**: AI-processed themes and categorized feedback with voting

Sheet structures:
- Input sheets: ID (#) | Description | 
- Analysis sheets: # | Text | Theme | Votes

### Development Workflow

**Local Development using clasp**:
- `clasp push` - Upload code changes to Google Apps Script
- `clasp pull` - Download changes from Google Apps Script web editor
- `clasp open` - Open project in Google Apps Script web editor for testing

**Configuration Requirements**:
- OpenAI API key must be set in script properties: `OPENAI_KEY`
- Project configured with `.clasp.json` for deployment

**Deployment**:
- No traditional build/test process - code runs in Google's cloud environment
- Testing happens directly in Google Sheets environment
- Uses document and script-level locking for multi-user concurrency

### Mode-Based UI Flow

1. **Input Mode**: Collect feedback through HTML dialogs
   - "What worked well" → processes to Worked Well sheet
   - "What didn't work well" → processes to Not Well sheet

2. **Analyze Mode**: AI-powered analysis using OpenAI
   - Validates data availability, calls OpenAI API
   - Creates categorized, themed analysis sheets with voting capability

3. **Voting Mode**: Team voting on analysis results
   - Vote Up/Down on analysis items
   - Validates selection (analysis sheets only, non-empty cells)

### Key Configuration

- **OAuth Scopes**: spreadsheets, container UI, external requests (for OpenAI API)
- **Runtime**: V8 JavaScript engine
- **Timezone**: Asia/Kolkata  
- **Exception Logging**: Google Cloud Stackdriver
- **Concurrency**: Document locks for data operations, script locks for analysis

### OpenAI Integration Details

- **API Endpoint**: Custom endpoint `/v1/responses` (not standard OpenAI)
- **Model**: `gpt-4.1-mini` 
- **Prompt Engineering**: Structured analysis with theme categorization (max 5 themes)
- **Response Format**: Pipe-delimited structured data for sheet insertion
- **Error Handling**: API key validation, response parsing, fallback mechanisms

## Important Development Notes

### Error Handling Patterns
- All user-facing operations use document or script locking for concurrency safety
- Error messages are displayed via `SpreadsheetApp.toast()` for non-blocking notifications
- Critical operations use try-catch blocks with lock.releaseLock() in finally blocks
- API failures show specific error codes and messages to aid debugging

### User Authentication & Security
- Multiple fallback methods for user identification (Session.getActiveUser, cached email, owner fallback, manual prompt)
- Admin privileges controlled via Config sheet Admin parameter
- Vote tracking prevents duplicate voting and enforces business rules
- No sensitive data stored in code - API keys use PropertiesService

### Data Integrity & Concurrency
- Document locks (form submissions, voting): 5-10 second timeouts
- Script locks (analysis operations): 30 second timeout for long-running AI calls
- Net vote tracking prevents inconsistent vote states
- Auto-incrementing IDs ensure data consistency across concurrent users

### HTML Dialog Architecture
- Shared CSS patterns across WorkedWellDialog.html and NotWorkedWellDialog.html
- JavaScript uses google.script.run for server communication
- Success/failure handlers provide immediate user feedback
- Form validation prevents empty submissions
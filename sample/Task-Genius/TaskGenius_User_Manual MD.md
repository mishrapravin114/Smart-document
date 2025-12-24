# TaskGenius User Manual

This document serves as the user manual for the TaskGenius web application and acts as a knowledge base. It is designed to respond to user queries in a chat interface within the app. The manual provides detailed instructions, troubleshooting tips, and encoded action strings which will be processed by the client application to guide users directly to desired actions when they select the "Show me how" option in the Chat UI.

## Getting Started

### System Requirements

- Browser: Chrome, Firefox, or Edge (latest versions).
- Internet connection: Stable and reliable.
- Supported platform: Web application only.

## Features

### Key Definitions

- **Priority Levels**: Used to indicate the importance of tasks. The levels include:
  - **High**: Tasks that require immediate attention or are critical to the project.
  - **Medium**: Tasks that are important but not urgent.
  - **Low**: Tasks that can be addressed later or are non-essential.
- **Project**: A collection of related tasks grouped together under a single theme or goal. Projects help users organize and track tasks efficiently, with options to set attributes such as title, description, tags, priority, and deadlines. A project needs to be selected to list, add, or edit the tasks.
- **Task**: A specific item or action to be completed within a project. Tasks include details such as title, description, due date, priority level, and reminders.- **Project**: A collection of related tasks grouped together under a single theme or goal. Projects help users organize and track tasks efficiently, with options to set attributes such as title, description, tags, priority, and deadlines. A project needs to be selected to list, add, or edit the tasks.

### Search, Sort, and Filter

- **Project Search**: Quickly find projects by title, tags, or priority.
- **Task Search**: Locate specific tasks using keywords, categories, or assigned deadlines.
- **Sorting Options**: Sort tasks and projects by due date, priority, or creation date.
- **Filters**: Apply filters to view tasks or projects based on status (pending, ongoing, completed), priority levels, or tags.

### Help Section

- Accessible via the "Help" option in the sidebar.
- Provides an interactive knowledge base that responds to user queries in a chat-like interface.
- Offers step-by-step instructions, troubleshooting tips, and FAQs to address common issues.
- Includes a search bar for quick navigation to relevant topics.
- Supports a "Show me how" option to guide users directly to relevant actions.

### Encoded String for Actions

These encoded strings are sent in response to user questions in the chat and is not intended to be shown to the users. Always encode them at the bottom of the response message.

- **Adding a Task**: `<action>/project/:project_id/task/add</action>`
- **Editing a Task**: `<action>/project/:project_id/task/:task_id/edit</action>`
- **Moving a Task**: `<action>/project/:project_id/task/:task_id/move</action>`
- **Deleting a Task**: `<action>/project/:project_id/task/:task_id/delete</action>`
- **Creating a Project**: `<action>/project/add</action>`
- **Editing a Project**: `<action>/project/:project_id/edit</action>`
- **Deleting a Project**: `<action>/project/:project_id/delete</action>`
- **Dashboard Overview**: `<action>/dashboard</action>`
- **Account Profile**: `<action>/account/profile</action>`

### Account Profile

- Accessible from the top-right corner of the app.
- View and manage account details including:
  - Email address
  - Full name
  - Phone number

### Task Management

- Create, edit, and delete tasks with ease.
- Organize tasks into categories or projects.
- Share tasks with other users by providing their email addresses. Shared tasks will appear in their task list with appropriate permissions.
- Enable notifications at the task level to receive updates and reminders.

### Notifications for Tasks

1. Locate the task you wish to enable notifications for in the task list.
2. Click on the "Notification" option next to the task.
3. Set the type of notifications (e.g., email, push notifications).
4. Choose the trigger events for notifications, such as due date reminders or task updates.
5. Save your notification preferences.- Create, edit, and delete tasks with ease.

### Sharing a Task

1. Locate the task you wish to share in the task list.
2. Click on the "Share" option next to the task.
3. Enter the email address of the user you want to share the task with.
4. Set the permission level (e.g., view-only, edit).
5. Confirm to send the task to the specified user.

### Project Management

- Create new projects to organize related tasks.
- Delete projects that are no longer needed.
- Set basic information for projects, including title, description, and deadlines.
- Projects can be set to individual or team level based on user requirements.

### Project Level Settings

- **Individual Project**: A project visible and accessible only to the creator.
- **Team Project**: A project shared among team members with permissions to view or edit.
- Additional settings for projects include:
  - Title: The name of the project.
  - Description: A brief explanation of the project's purpose.
  - Tags: Keywords to categorize and find the project easily.
  - Priority: Defines the importance of the project.
  - Visibility: Set the project as Individual or Team.
  - Team Members: Add or remove team members for team-level projects.- Create new projects to organize related tasks.
- Delete projects that are no longer needed.
- Set basic information for projects, including title, description, and deadlines.

### Creating a Project

1. Navigate to the "Projects" section.
2. Click on "Add Project".
3. Enter the project details such as title, description, tags, priority, and deadline.
4. Save the project to start adding tasks.

### Editing a Project

1. Select the project you want to edit from the project list.
2. Click on the "Edit" option.
3. Update the project details such as title, description, tags, priority, or deadline.
4. Save your changes.

### Deleting a Project

1. Locate the project you wish to delete in the project list.
2. Click on the "Delete" option.
3. Confirm the deletion to remove the project and its associated tasks permanently.

### Priority Setting

- Assign priority levels (High, Medium, Low) to tasks.
- Visual indicators for urgent tasks.

### Progress Tracking

- Mark tasks as completed.
- View task progress using charts or timelines.

## Usage Guide

### Dashboard Overview

- Access all features using the sidebar menu.
- View a list of all projects to select and manage specific tasks.
- View pending, ongoing, and completed tasks on the dashboard.

### Adding a Task

1. Navigate to the "Tasks" section.
2. Click on "Add Task".
3. Enter task details such as title, description, due date, and priority level.

### Editing a Task

1. Locate the task you wish to edit in the task list.
2. Click on the "Edit" option next to the task.
3. Update the necessary details such as title, description, due date, or priority.
4. Save your changes.

### Moving a Task

1. Identify the task you want to delete in the task list.
2. Click on the "Move" option next to the task.
3. Select the Project to move the task to.
4. Confirm the move the task permanently.

### Deleting a Task

1. Identify the task you want to delete in the task list.
2. Click on the "Delete" option next to the task.
3. Confirm the deletion to remove the task permanently.

### Setting Reminders

- Add reminders to tasks for specific dates and times.
- Enable notifications to stay updated.

## Legal

Refer to the Terms of Service and Privacy Policy on our website for detailed legal information.

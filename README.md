# Intelligent FAQ Assistant

## Overview

The Intelligent FAQ Assistant is an AI-powered application built using Azure Functions, Azure AI Foundry, and Azure Table Storage. The assistant answers user questions using a predefined FAQ knowledge base, maintains conversation context across multiple interactions, and stores conversation history for future reference.

The application leverages Azure AI Foundry Agents for document retrieval and response generation while using Azure Table Storage to maintain session-based conversation memory.

---

## Features

* Answer questions using a predefined FAQ knowledge base
* AI-powered retrieval and response generation
* Session-based conversation context
* Conversation history storage using Azure Table Storage
* Source document attribution
* Managed Identity authentication
* Application Insights telemetry and monitoring
* Serverless Azure Functions architecture

---

## API Endpoint

```http
POST /api/triggerforFAQ
```

---

## Request Format

```json
{
    "session_id": "user123",
    "question": "What is the minimum attendance requirement?"
}
```

### Parameters

| Parameter  | Type   | Description                                             |
| ---------- | ------ | ------------------------------------------------------- |
| session_id | String | Unique identifier used to maintain conversation context |
| question   | String | User question to be answered                            |

---

## Sample Response

```json
{
    "response": "The minimum attendance requirement is 75% in each registered course. Attendance is calculated separately for every subject."
}
```

---

## Conversation Context

The assistant maintains context using the provided session ID.

Example:

### Request 1

```json
{
    "session_id": "user123",
    "question": "What is the attendance requirement?"
}
```

### Request 2

```json
{
    "session_id": "user123",
    "question": "Can I get an exemption?"
}
```

The assistant can use previous conversation history associated with the same session ID to provide context-aware responses.

---

## Error Responses

### Missing Session ID

```json
{
    "error": "No session_id provided"
}
```

### Missing Question

```json
{
    "error": "No question provided"
}
```

### Invalid JSON

```json
{
    "error": "INVALID JSON"
}
```

### Internal Server Error

```json
{
    "error": "Error in generating response due to server issues."
}
```

---

## Testing with Postman

1. Create a new POST request.
2. Enter the deployed API endpoint URL.
3. Set Content-Type to application/json.
4. Provide a valid session ID and question.
5. Send the request and review the generated response.
6. Reuse the same session ID to test conversation context.

---

## Architecture

```text
Client
   ↓
Azure Function
   ↓
Load Conversation History
   ↓
Azure Table Storage
   ↓
Azure AI Foundry Agent
   ↓
Knowledge Base Retrieval
   ↓
Generate Answer
   ↓
Store Conversation History
   ↓
Return Response
```

---

## Technologies Used

* Azure Functions
* Azure AI Foundry Agent
* Azure AI Foundry Knowledge Base
* Azure OpenAI
* Azure Table Storage
* Azure Application Insights
* Managed Identity
* Python
* Visual Studio Code
* Postman

---

## Monitoring

Application telemetry is collected using Azure Application Insights, enabling monitoring of:

* Function executions
* API requests
* Response times
* Errors and exceptions
* Application performance metrics

---

## Deployment

The application is deployed as an Azure Function App and can be accessed through the deployed HTTP endpoint.


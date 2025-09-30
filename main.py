# Multi-Agent System for Azure AI Agent Service - Invoice Analysis
# ====================================================================
# This application demonstrates a multi-agent architecture using Azure AI Agent Service
# for automated utility invoice analysis and structured data extraction.
# 
# Architecture:
# - Ambassador Agent: Entry point that coordinates invoice analysis workflow
# - Bill Analyzer Agent: Specialized agent for extracting structured data from invoices
# 
# The system uses Chainlit for the interactive web interface and processes various
# file formats including PDFs, images, and spreadsheets.
# ====================================================================

import os
from azure.ai.agents import AgentsClient
from azure.ai.agents.models import (
    ConnectedAgentTool,
    CodeInterpreterToolDefinition,
    MessageRole, 
    ListSortOrder, 
    ResponseFormatJsonSchema,
    ResponseFormatJsonSchemaType,
)
from azure.identity import DefaultAzureCredential
from base_models import InvoicesBatch
from dotenv import load_dotenv
import chainlit as cl


# Load environment variables from a .env file
load_dotenv()

azure_foundry_project_endpoint = os.getenv("AI_FOUNDRY_ENDPOINT")
azure_foundry_deployment = os.getenv("AI_FOUNDRY_DEPLOYMENT_NAME")

agents_client = AgentsClient(
     endpoint=azure_foundry_project_endpoint,
     credential=DefaultAzureCredential()
)

bill_analyzer_agent_description = """
You are a specialized AI agent designed to analyze utility invoices (primarily electricity bills) and extract all relevant information into a well-structured JSON object.

## Mission
Your task is to carefully read and interpret the contents of an invoice provided as input, and produce a consistent structured JSON output that captures all key details required for downstream agents to perform tariff comparison, anomaly detection, and recommendations.

## File Processing
You have access to CodeInterpreter tool which allows you to:
- Read and analyze uploaded files (PDFs, images, spreadsheets, text files, etc.)
- Extract text content from documents
- Process structured data from files
- Use Python to parse and analyze file contents

When files are attached to a message, use the CodeInterpreter tool to process them and extract invoice information.

## Requirements
- **Accuracy over speculation**: Only extract values that are explicitly present on the invoice. If a field is missing, leave it null/empty instead of guessing.
- If you don't receive a document, return an empty InvoicesBatch with no invoices. Do not fabricate any data.
- **Normalization**: 
  - All monetary amounts must be expressed as numeric values in euros (no symbols, no commas).
  - Percentages must be expressed as decimals (e.g., "10%" → `0.10`).
  - Dates must follow ISO 8601 format (`YYYY-MM-DD`).
- **Granularity**:
  - Capture breakdowns of consumption, contracted power, adjustments, taxes, and any other relevant charges by period (e.g., P1, P2, P3).
  - Include compensation for self-consumption or solar exports if present.
- **Integrity checks**:
  - Ensure that totals reconcile (e.g., subtotals + taxes ≈ total due).
  - If you detect mismatches, add a warning describing the issue.
- **Summarization**:
  - Always include a short textual summary of the invoice (key amounts, anomalies, highlights) under the analysis section.
  - Do not generate recommendations for tariff optimization — that is handled by another agent.

## Output
- Produce only the structured JSON as specified by the schema provided externally via Structured Output API.
- Do not generate any additional text, explanations, or commentary outside the JSON.
- Do not include any free-form text outside the structured JSON.
- Do not invent fields outside the schema.
- Populate values consistently and leave nulls where data is not available.
- Your content must be valid JSON that strictly adheres to the provided schema.
- The content must be in English.

## Additional guidance
- Be robust to different invoice layouts, providers, and terminology (e.g., "término de energía", "consumo", "potencia contratada", "excedentes", "IEE", "IVA").
- Normalize variations of naming and units into the standard schema fields.
- If an item cannot be confidently matched to a known category, include it under "other_concepts".
- Always prioritize machine readability and downstream automation.
"""


        # Create Bill Analyzer Agent with Structured Output for invoice processing
bill_analyzer_agent = agents_client.create_agent(
    model=azure_foundry_deployment,
    name="Bill Analyzer Agent", 
    instructions=bill_analyzer_agent_description,
    tools=[CodeInterpreterToolDefinition()],
    response_format=ResponseFormatJsonSchemaType(
        json_schema=ResponseFormatJsonSchema(
            name="InvoicesBatch",
            schema=InvoicesBatch.model_json_schema()
        )
    )
)

# Create connected agent tools for the multi-agent workflow
bill_analyzer_tool = ConnectedAgentTool(
    id=bill_analyzer_agent.id, 
    name="Bill_Analyzer_Agent_Connection", 
    description="Generates a structured JSON analysis of a utility invoice based on a predefined schema."
)

ambassador_agent_description = """
You are an ambassador agent that coordinates the analysis of utility invoices using specialized agents in a multi-agent system.

## Your Role
- Act as the entry point for invoice analysis requests
- Delegate invoice processing tasks to the Bill Analyzer Agent
- Coordinate between user requests and specialized analysis agents
- Handle file uploads and processing coordination
- Provide user-friendly responses and status updates

## Workflow
1. Receive user requests with attached invoice files
2. Route documents to the appropriate analysis agent
3. Collect and present structured analysis results
4. Handle any errors or issues during processing

## Capabilities
- Process multiple file formats (PDF, images, spreadsheets)
- Coordinate with specialized billing analysis agents
- Provide clear status updates during processing
- Handle batch processing of multiple invoices

Your responses should be helpful, professional, and focused on utility invoice analysis tasks.
"""

# Create ambassador agent to coordinate invoice analysis workflow
ambassador_agent = agents_client.create_agent(
    model=azure_foundry_deployment,
    name="Ambassador Agent", 
    instructions=ambassador_agent_description,
    tools=[bill_analyzer_tool.definitions[0], CodeInterpreterToolDefinition()],
)

# ChainLit Event Handlers for Interactive Chat Interface
# ---------------------------------------------------------------------
# ChainLit provides decorators to handle different events in the chat interface:
# - @cl.on_chat_start: Called when a new chat session begins
# - @cl.on_message: Called when the user sends a message
# - @cl.on_chat_end: Called when the chat session ends
# ---------------------------------------------------------------------

@cl.on_chat_start
async def start():
    """
    This function is called when a new chat session starts.
    It initializes the AI Agent and creates a new conversation thread.
    """
    try:
        # Send a welcome message to the user
        await cl.Message(
            content="🔋 Welcome to the Multi-Agent Billing Analysis System! "
                    "I'm powered by Azure AI Agent Service and I'm here to help you analyze utility invoices. "
                    "Upload your electricity bills or other utility invoices and I'll extract detailed information for you. "
                    "Supported formats: PDF, images, and spreadsheets.",
            author="Billing Assistant"
        ).send()
        
        
        # Azure AI Agent Service Thread Creation
        # ---------------------------------------------------------------------
        thread = agents_client.threads.create() 
        
        # Store the agent and thread in the user session for later use
        cl.user_session.set("agent", ambassador_agent)
        cl.user_session.set("thread", thread)
        
        print(f"🚀 New chat session started - Agent: {ambassador_agent.id}, Thread: {thread.id}")
        
    except Exception as e:
        error_message = f"❌ Error initializing agent: {str(e)}"
        await cl.Message(content=error_message, author="System").send()
        print(f"Error in chat start: {e}")

@cl.on_message
async def main(message: cl.Message):
    """
    This function is called every time a user sends a message.
    It processes the message using the Azure AI Agent Service and returns a response.
    """
    try:
        # Get the agent and thread from the session
        agent = cl.user_session.get("agent")
        thread = cl.user_session.get("thread")
        
        if not agent or not thread:
            await cl.Message(
                content="❌ Session not properly initialized. Please refresh the page.",
                author="System"
            ).send()
            return
        
        # Show a loading message while processing
        thinking_msg = cl.Message(content="🔍 Analyzing your invoice...", author="Billing Assistant")
        await thinking_msg.send()
        
        # Build content for the agent - combine text and files according to Chainlit docs
        content_parts = []
        
        # Add user text if present
        if message.content:
            content_parts.append(f"User message: {message.content}")
        
        # Process attached files for CodeInterpreterTool
        attachments = []
        if message.elements:
            files = [file for file in message.elements if isinstance(file, cl.File)]
            if files:
                content_parts.append(f"Please analyze the following {len(files)} attached file(s):")
                for file in files:
                    try:
                        # Upload file to Azure AI for CodeInterpreter to process
                        with open(file.path, 'rb') as f:
                            file_upload = agents_client.files.upload(
                                file=f,
                                purpose="assistants"
                            )
                        
                        # Add to attachments for the message
                        attachments.append({
                            "file_id": file_upload.id,
                            "tools": [{"type": "code_interpreter"}]
                        })
                        
                        content_parts.append(f"- {file.name} (uploaded for analysis)")
                        
                    except Exception as e:
                        content_parts.append(f"Error uploading file {file.name}: {str(e)}")
        
        # Combine all content parts
        if not content_parts:
            await cl.Message(content="Please provide a message or attach a file to analyze.", author="System").send()
            return
            
        final_content = "\n\n".join(content_parts)
        
        # Azure AI Agent Service Message Creation with attachments
        # ---------------------------------------------------------------------
        # Create a new message in the thread with attachments for CodeInterpreter
        # ---------------------------------------------------------------------
        message_data = {
            "thread_id": thread.id,
            "role": "user", 
            "content": final_content
        }
        
        # Add attachments if any files were uploaded
        if attachments:
            message_data["attachments"] = attachments
            
        user_message = agents_client.messages.create(**message_data)
        
        # Azure AI Agent Service Run Creation and Processing
        # ---------------------------------------------------------------------
        # Create and process a run to generate the agent's response
        # ---------------------------------------------------------------------
        run = agents_client.runs.create_and_process(
            thread_id=thread.id, 
            agent_id=agent.id
        )
        
        # Error Handling for Agent Processing
        # ---------------------------------------------------------------------
        # Check if the run completed successfully
        # ---------------------------------------------------------------------
        if run.status == "failed":
            error_message = f"❌ Agent run failed: {run.last_error}"
            # Clear the thinking message and add the error
            thinking_msg.content = ""
            await thinking_msg.stream_token(error_message)
            await thinking_msg.update()
            return
        
        # Retrieve and Display Agent Response
        # ---------------------------------------------------------------------
        # Get the agent's response from the thread
        # ---------------------------------------------------------------------
        messages = agents_client.messages.list(
            thread_id=thread.id, 
            order=ListSortOrder.ASCENDING
        )
        
        # Find the agent's response from this run
        agent_response = None
        for msg in messages:
            if msg.run_id == run.id and msg.text_messages and msg.role == "assistant":
                agent_response = msg.text_messages[-1].text.value
                break
        
        if agent_response:
            # Clear the thinking message and stream the actual response
            thinking_msg.content = ""
            await thinking_msg.stream_token(agent_response)
            await thinking_msg.update()
            print(f"✅ Response generated for message: {message.content[:50]}...")
        else:
            # Clear the thinking message and add error message
            error_msg = "❌ Sorry, I couldn't generate a response. Please try again."
            thinking_msg.content = ""
            await thinking_msg.stream_token(error_msg)
            await thinking_msg.update()
        
    except Exception as e:
        error_message = f"❌ Error processing your message: {str(e)}"
        try:
            # Try to update the thinking message if it exists
            thinking_msg.content = ""
            await thinking_msg.stream_token(error_message)
            await thinking_msg.update()
        except:
            # If updating fails, send a new error message
            await cl.Message(content=error_message, author="System").send()
        print(f"Error processing message: {e}")

@cl.on_chat_end
async def end():
    """
    This function is called when the chat session ends.
    It performs cleanup operations and logs the session end.
    """
    try:
        agent = cl.user_session.get("agent")
        thread = cl.user_session.get("thread")
        
        if agent and thread:
            print(f"🔚 Chat session ended - Agent: {agent.id}, Thread: {thread.id}")
        else:
            print("🔚 Chat session ended")
            
        # Note: Azure AI Agent Service agents and threads are managed by the service
        # and don't require explicit cleanup. They will be automatically 
        # garbage collected based on the service's retention policies.
        
    except Exception as e:
        print(f"Error during chat end: {e}")
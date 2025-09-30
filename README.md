# Multi-Agent Billing Analysis System

A proof of concept (POC) demonstrating a multi-agent system built with Azure AI Agent Service for automated utility invoice analysis a## 🔒 Security Best Practices

⚠️ **Important Security Notes:**

- **Never commit `.env` files**: The `.env` file contains sensitive credentials and is **automatically excluded** from the repository via `.gitignore`
- **Use `.env.fake` as template**: Copy `.env.fake` to `.env` and replace with your actual credentials
- **Protect your credentials**: Keep your Azure AI keys and endpoints secure and never share them publicly
- **Use DefaultAzureCredential**: This project uses Azure's recommended authentication method for better security
- **Regular credential rotation**: Consider rotating your Azure credentials periodically
- **Environment isolation**: Use different credentials for development, staging, and production environments

💡 **Pro tip**: The `.gitignore` file already includes `.env` to prevent accidental commits of sensitive data.ssing.

## 🎯 Project Overview

This project showcases the implementation of a multi-agent architecture using Azure AI Agent Service to analyze utility invoices (primarily electricity bills) and extract structured information. The system consists of two specialized agents working in coordination to process invoice documents and provide detailed analysis.

## 🏗️ Architecture

The system implements a **multi-agent pattern** with the following components:

### Agents

1. **Ambassador Agent** - Entry point that receives requests and delegates tasks
   - Orchestrates the invoice analysis workflow
   - Manages communication between user and specialized agents
   - Handles file processing and routing

2. **Bill Analyzer Agent** - Specialized invoice analysis agent
   - Extracts structured data from utility invoices
   - Processes various file formats (PDF, images, spreadsheets)
   - Returns JSON-formatted analysis following predefined schemas
   - Supports multiple invoice layouts and formats

### Tech Stack

- **Azure AI Agent Service** - Core agent framework
- **Azure AI Foundry** - AI model deployment and management
- **Chainlit** - Interactive web-based chat interface
- **Python** - Backend implementation
- **Pydantic** - Data validation and schema definition

## 🚀 Features

- **Multi-format Support**: Process PDFs, images, and spreadsheet files
- **Structured Output**: Extract invoice data into standardized JSON format
- **Interactive Interface**: Web-based chat interface for document upload and analysis
- **Comprehensive Analysis**: Extract detailed billing information including:
  - Customer and supplier details
  - Billing periods and invoice metadata
  - Consumption and power terms
  - Tax calculations and VAT breakdowns
  - Itemized costs and adjustments
  - Self-consumption compensation

## 📋 Prerequisites

### Option 1: Local Installation
- Python 3.12+
- Azure subscription with AI services enabled
- Azure AI Foundry project configured
- Valid Azure credentials

### Option 2: Development Container (Recommended)
- [Docker](https://www.docker.com/get-started) installed and running
- [Visual Studio Code](https://code.visualstudio.com/) with [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
- Azure subscription with AI services enabled
- Azure AI Foundry project configured

*The Development Container option provides a pre-configured environment and eliminates local setup requirements.*

## ⚡ Quick Start

1. **Clone and Setup**:
   ```bash
   git clone <repository-url>
   cd billingAgent
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   ```bash
   cp .env.fake .env
   # Edit .env with your Azure AI Foundry settings
   ```

3. **Authenticate with Azure**:
   ```bash
   az login  # For development
   ```

4. **Run the Application**:
   ```bash
   chainlit run main.py
   ```

5. **Access the Interface**: Open `http://localhost:8000` in your browser

## � Development Container (Alternative Setup)

This project includes a **Development Container** configuration that provides a pre-configured environment with all dependencies and tools already installed. This is an excellent option if you prefer not to install everything locally or want a consistent development environment.

### Using the Development Container

**Prerequisites:**
- [Docker](https://www.docker.com/get-started) installed and running
- [Visual Studio Code](https://code.visualstudio.com/) with the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

**Setup Steps:**

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd billingAgent
   ```

2. **Open in VS Code**:
   ```bash
   code .
   ```

3. **Reopen in Container**:
   - VS Code will detect the `.devcontainer` configuration
   - Click "Reopen in Container" when prompted, or
   - Use Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`) → "Dev Containers: Reopen in Container"

4. **Configure Environment**:
   ```bash
   cp .env.fake .env
   # Edit .env with your Azure AI Foundry settings
   ```

5. **Authenticate with Azure** (inside the container):
   ```bash
   az login
   ```

6. **Run the Application**:
   ```bash
   chainlit run main.py
   ```

### Development Container Features

The devContainer includes:
- **Python 3.12** with all project dependencies pre-installed
- **Azure CLI** for authentication and Azure resource management
- **Automatic dependency installation** via `postCreateCommand`
- **Consistent environment** across different development machines
- **Pre-configured development tools** and extensions

This approach ensures that all developers work with the same environment, eliminating "works on my machine" issues.

## �🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd billingAgent
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**:
   
   Copy the example environment file and configure your Azure AI settings:
   ```bash
   cp .env.fake .env
   ```
   
   Edit the `.env` file and replace the placeholder values with your actual Azure AI Foundry configuration:
   ```env
   AI_FOUNDRY_ENDPOINT=https://your-project-name.cognitiveservices.azure.com/
   AI_FOUNDRY_DEPLOYMENT_NAME=gpt-4
   ```
   
   See `.env.fake` for detailed configuration instructions and authentication options.

4. **Azure Authentication**:
   Ensure you have Azure credentials configured (Azure CLI, Service Principal, or Managed Identity)

## � Security Best Practices

⚠️ **Important Security Notes:**

- **Never commit `.env` files**: The `.env` file contains sensitive credentials and is excluded from the repository via `.gitignore`
- **Use `.env.fake` as template**: Copy `.env.fake` to `.env` and replace with your actual credentials
- **Protect your credentials**: Keep your Azure AI keys and endpoints secure and never share them publicly
- **Use DefaultAzureCredential**: This project uses Azure's recommended authentication method for better security

## �🚀 Usage

### Starting the Application

Run the Chainlit interface:
```bash
chainlit run main.py
```

The application will be available at `http://localhost:8000`

### Using the System

1. **Upload Invoice**: Attach invoice files (PDF, images, or spreadsheets) through the chat interface
2. **Analysis Request**: Send a message requesting invoice analysis
3. **Structured Output**: Receive detailed JSON analysis of the invoice data
4. **Review Results**: Examine extracted information including billing details, costs, and taxes

### Example Usage

```
User: Please analyze the attached electricity bill
[Attach invoice PDF]

System: [Returns structured JSON with extracted invoice data]
```

## 📊 Data Models

The system uses comprehensive Pydantic models to ensure data quality:

### Core Models

- **InvoicesBatch**: Container for multiple invoice analyses
- **Invoice**: Complete invoice structure with all details
- **BillingSummary**: Financial totals and key amounts
- **ItemizedCosts**: Detailed breakdown of charges
- **CustomerDetails**: Customer information and billing address
- **SupplyDetails**: Utility supply point information

### Specialized Components

- **ConsumptionTerm**: Energy consumption analysis
- **PowerTerm**: Power capacity charges
- **TaxesAndVat**: Tax calculations and VAT details
- **MeteringDetails**: Meter reading information

## 🏃‍♂️ Development

### Project Structure

```
billingAgent/
├── main.py                 # Main application entry point
├── requirements.txt        # Python dependencies
├── chainlit.md            # Chainlit welcome page
├── .env.fake              # Environment variables template
├── .gitignore             # Git ignore file (excludes .env)
├── base_models/           # Data models and schemas
│   ├── __init__.py
│   └── billing_analysis.py
├── .devcontainer/         # Development container configuration
│   └── devcontainer.json
└── __pycache__/          # Python cache files
```



### Key Components

- **Agent Configuration**: Agents are configured with specific instructions and tools
- **Structured Output**: Uses JSON Schema for consistent response formatting
- **File Processing**: Leverages Azure AI Code Interpreter for document analysis
- **Error Handling**: Comprehensive error handling and user feedback

### Development Container

The project includes a dev container configuration for consistent development environment:
- Python 3.12 with Azure CLI
- Automatic dependency installation
- Pre-configured development tools

## 🔧 Configuration

### Agent Customization

Agents can be customized by modifying their instruction prompts and capabilities:

- **Bill Analyzer Agent**: Specialized for invoice data extraction
- **Ambassador Agent**: Orchestrates workflow and user interaction

### Response Format

The system uses structured output with JSON Schema validation to ensure consistent results.

## 📝 API Reference

### Environment Variables

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| `AI_FOUNDRY_ENDPOINT` | Azure AI Foundry endpoint URL | Yes | `https://your-project.cognitiveservices.azure.com/` |
| `AI_FOUNDRY_DEPLOYMENT_NAME` | Deployment model name | Yes | `gpt-4` |

**Authentication**: This application uses Azure DefaultAzureCredential. See `.env.fake` for authentication setup options.

### Key Functions

- `create_agent()`: Creates new Azure AI agents
- `create_and_process()`: Executes agent workflows
- Chainlit handlers: `@cl.on_chat_start`, `@cl.on_message`, `@cl.on_chat_end`

## 🧪 Testing

The system processes various invoice formats and layouts. Test with:
- PDF invoices from different utility providers
- Scanned invoice images
- Excel/CSV billing data
- Multi-page documents

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is a proof of concept for demonstration purposes.

## 🔮 Future Enhancements

- **Additional Agents**: Tariff comparison and recommendation agents
- **Multi-language Support**: Support for invoices in multiple languages
- **Advanced Analytics**: Trend analysis and anomaly detection
- **Integration APIs**: REST API endpoints for programmatic access
- **Batch Processing**: Bulk invoice processing capabilities

## 📞 Support

For questions or issues:
1. Review the documentation
2. Check existing issues
3. Create a new issue with detailed information

---

*This is a proof of concept demonstrating multi-agent systems with Azure AI Agent Service for automated document processing and analysis.*
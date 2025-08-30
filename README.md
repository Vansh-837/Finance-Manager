# Finance Bot 🤖💰

An intelligent AI-powered personal finance assistant built with FastAPI that helps you track expenses, analyze spending patterns, and make informed financial decisions. The bot uses Google's Gemini AI to understand natural language queries and automatically categorize transactions.

## Features

- **Natural Language Processing**: Chat with your finance bot in plain English
- **Automatic Transaction Recording**: Simply tell the bot about your expenses or income
- **Smart Categorization**: AI automatically categorizes transactions with categories and subcategories  
- **Financial Reports**: Get detailed spending analysis and financial summaries
- **Balance Inquiries**: Check your current balance and spending by category
- **Conversation Memory**: Maintains context across conversations for better understanding
- **Time-aware Analysis**: Understands relative dates like "yesterday", "last month", etc.

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- MySQL Database
- Google Gemini API Key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://gitlab.multiqos.com/demo-multiqos/finance-bot.git
   cd finance-bot
   ```

2. **Install dependencies**
   ```bash
   pip install fastapi uvicorn sqlalchemy pymysql python-dotenv google-generativeai
   ```

3. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   DB_URL=mysql+pymysql://username:password@localhost/finance_db
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Set up the database**
   Create a MySQL database with the following table structure:
   ```sql
   CREATE TABLE Transactions (
       ID INT AUTO_INCREMENT PRIMARY KEY,
       UserID VARCHAR(100),
       Type ENUM('credit','debit'),
       amount INT,
       Category VARCHAR(100),
       Subcategory VARCHAR(100),
       TransactionDate DATE,
       CreatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       Message VARCHAR(255)
   );
   ```

5. **Run the application**
   ```bash
   uvicorn main:app --reload
   ```

The API will be available at `http://localhost:8000`

## 📖 Usage

### API Endpoint

**POST** `/analyze-finance/`

**Request Body:**
```json
{
  "message": "I spent $50 on groceries yesterday"
}
```

**Response:**
```json
{
  "status": true,
  "message": "Transaction(s) successfully stored.",
  "result": {
    "intent": "Transaction",
    "answer": "Your $50 expense on groceries has been noted 🛒"
  }
}
```

### Example Interactions

#### Recording Transactions
```
User: "I spent $25 on lunch today"
Bot: "Your $25 expense on lunch has been noted 🍽️"

User: "Got paid $2000 from my job yesterday"
Bot: "Great! Your $2000 income from salary has been recorded 💰"
```

#### Getting Information
```
User: "What's my current balance?"
Bot: "Your current balance is $1,450 (Total income: $3,200, Total expenses: $1,750)"

User: "How much did I spend on food last month?"
Bot: "You spent $320 on food in the last month across 15 transactions."
```

#### Financial Reports
```
User: "Give me a spending report for this month"
Bot: "Here is your financial report for August 2025..."
[Detailed markdown report with spending analysis and recommendations]
```

## 🏗️ Architecture

### Project Structure

```
finance-bot/
├── main.py              # FastAPI application and main bot logic
├── config.py            # Database and Gemini AI configuration
├── models.py            # Pydantic models for API requests
├── prompts.py           # AI prompts and intent classification logic
├── dataprocessor.py     # Transaction data processing and storage
├── dbhandler.py         # Database query execution utilities
├── databaseschema.txt   # Database schema documentation
└── README.md           # Project documentation
```

### Key Components

- **Intent Classification**: The bot classifies user messages into 5 categories:
  - `GREETING`: Simple greetings and acknowledgments
  - `TRANSACTION`: Recording new expenses or income
  - `INFORMATION`: Querying specific data points or balances
  - `REPORT`: Generating comprehensive financial summaries
  - `OUT_OF_CONTENT`: Non-finance related queries

- **Conversation Memory**: Maintains conversation history for context-aware responses

- **Smart Date Processing**: Understands relative dates and time periods

## 🔧 Technologies Used

- **FastAPI**: Modern Python web framework for building APIs
- **Google Gemini AI**: Advanced language model for natural language understanding
- **SQLAlchemy**: Python SQL toolkit and Object-Relational Mapping (ORM) library
- **MySQL**: Relational database for storing transaction data
- **Pydantic**: Data validation using Python type hints

## 📊 Database Schema

The application uses a single `Transactions` table:

| Column | Type | Description |
|--------|------|-------------|
| ID | INT (Auto-increment) | Primary key |
| UserID | VARCHAR(100) | User identifier |
| Type | ENUM('credit','debit') | Transaction type |
| amount | INT | Transaction amount |
| Category | VARCHAR(100) | Main category (e.g., Food, Transport) |
| Subcategory | VARCHAR(100) | Subcategory (e.g., Groceries, Uber) |
| TransactionDate | DATE | Date of the transaction |
| CreatedAt | TIMESTAMP | Record creation timestamp |
| Message | VARCHAR(255) | Original user message |

## 🤖 AI Features

- **Intelligent Categorization**: Automatically categorizes expenses and income into appropriate categories
- **Natural Language Understanding**: Processes complex queries like "How much did I spend on food excluding groceries last month?"
- **Date Recognition**: Understands various date formats and relative time expressions
- **Context Awareness**: Uses conversation history to resolve ambiguous queries
- **Financial Advice**: Provides personalized recommendations based on spending patterns

## 📈 Supported Categories

The bot automatically categorizes transactions into common categories such as:
- **Food**: Groceries, Restaurants, Fast Food
- **Transport**: Fuel, Public Transport, Taxi
- **Entertainment**: Movies, Games, Subscriptions
- **Shopping**: Clothing, Electronics, General
- **Bills**: Utilities, Rent, Insurance
- **Healthcare**: Medical, Pharmacy, Fitness
- And many more...

## 🔐 Environment Variables

Create a `.env` file with the following variables:

```env
# Database Configuration
DB_URL=mysql+pymysql://username:password@localhost/database_name

# Google Gemini AI Configuration  
GEMINI_API_KEY=your_gemini_api_key_here
```

## 🚀 Development

### Running in Development Mode

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request




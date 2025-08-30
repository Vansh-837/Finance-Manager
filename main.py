from fastapi import FastAPI
from fastapi.encoders import jsonable_encoder
from config import gemini_model as model
from prompts import FINANCE_PROMPT_TEMPLATE
from models import FinanceRequest
from dataprocessor import store_transactions
from dbhandler import run_sql_and_get_result
import json
import re
import ast
from datetime import datetime
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 FastAPI app starting up...")
    yield
    print("🧹 Shutting down... clearing conversation history.")
    conversation_history.clear()

app = FastAPI(lifespan=lifespan)

conversation_history = {}
MAX_HISTORY_TURNS = 10 

# ---------- Utility for safe JSON parsing ----------
def safe_json_loads(raw_text):
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        try:
            # Try evaluating as Python dict, then back to JSON
            parsed = ast.literal_eval(raw_text)
            return json.loads(json.dumps(parsed))
        except Exception as e:
            raise ValueError(f"Failed to parse intent JSON even after cleanup: {e}\nRaw text: {raw_text}")

# ---------- LLM CALLER ----------
def call_llm(prompt):
    try:
        response = model.generate_content(prompt)
        raw_text = response.candidates[0].content.parts[0].text.strip()
        cleaned_text = re.sub(r"^```?(json)?\s*|\s*```?$", "", raw_text.strip(), flags=re.IGNORECASE)
        return cleaned_text.strip()
    except Exception as e:
        print("LLM call failed:", e)
        return ""

# ---------- BOT HANDLER ----------
def handle_finance_bot(user_message, user_id, history):
    today = datetime.now().strftime("%Y-%m-%d")

    category_query = "SELECT DISTINCT Category, Subcategory FROM Transactions;"
    raw_pairs = run_sql_and_get_result(category_query)

    categories_str = ", ".join(
        f"{row['Category']} > {row['Subcategory']}" for row in raw_pairs
        if row.get('Category') and row.get('Subcategory')
    ) or "No categories found in the database."



    history_str = ""
    if history:
        history_str += "Here is the recent conversation history:\n"
        for turn in history:
            role = "User" if turn["role"] == "user" else "Assistant"
            history_str += f"{role}: {turn['content']}\n"



    # Step 1: Generate intent
    intent_prompt = FINANCE_PROMPT_TEMPLATE.format(
        text=user_message,
        today=today,
        categories_str=categories_str,
        history=history_str
    )
    intent_response_text = call_llm(intent_prompt)
    if not intent_response_text:
        raise ValueError("LLM returned empty response.")

    intent_json = safe_json_loads(intent_response_text)
    intent_type = intent_json.get("intent", "").lower()
    sql_query = intent_json.get("response")

    # Step 2: Information intent
    if intent_type == "information":
        if not sql_query:
            return {
                "intent": "Information",
                "answer": "Sorry, I couldn't find relevant data for your request."
            }

        sql_result = run_sql_and_get_result(sql_query)
        final_prompt = f"The user asked: '{user_message}'. The database result is: {sql_result}. Please provide a natural language answer based on this data."
        final_response = model.generate_content(final_prompt)

        return {
            "intent": "Information",
            "answer": final_response.text.strip()
        }

    # Step 3: Report intent
    if intent_type == "report":
        if not sql_query:
            return {
                "intent": "Report",
                "answer": "Sorry, I couldn't generate a financial report from your message."
            }

        sql_result = run_sql_and_get_result(sql_query)
        final_prompt = f"The user asked: '{user_message}'. The database result is: {sql_result}. Generate a financial summary report in markdown format, with subheadings, human-like tone, simple vocabulary. Do not include newline (/n) strictly at all in the response. Include all numbers, expense and income categories and amounts, highlighting significant trends or anomalies. write only <hr> and <br>. do not include newline strictly at all in the response. Also include suggestions on where we could save or improve, or where we could invest more or which categories are doing well. Start with saying 'Here is your financial report for.' If asked a question, include suggestions based only on that question (like investing, buying a car, etc)."

        final_response = model.generate_content(final_prompt)
        clean = final_response.text.replace('\n', ' ')

        return {
            "intent": "Report",
            "answer": clean
        }

    # All other intents
    return {
        "intent_response": intent_json
    }


# ---------- FASTAPI ROUTE ----------
@app.post("/analyze-finance/")
async def analyze_finance(data: FinanceRequest):
    try:
        user_id = 1  # Replace with actual user logic

        # ---------- HIGHLIGHT START: HISTORY MANAGEMENT IN ENDPOINT ----------
        # Retrieve or initialize conversation history for the user
        history = conversation_history.get(user_id, [])
        history.append({"role": "user", "content": data.message})
        if len(history) > MAX_HISTORY_TURNS * 2:
            history = history[-(MAX_HISTORY_TURNS * 2):]
        # Call the bot handler with the current message and history
        result = handle_finance_bot(data.message, user_id, history)

        # Create the response to be sent to the user
        response_to_user = {}

        intent_response = result.get("intent_response", {})
        has_transactions = (
            intent_response.get("Data of expenses") or intent_response.get("Data of earnings")
        )

        if has_transactions:
            store_transactions(user_id=user_id, extracted_data=intent_response, original_message=data.message)
            extracted_data_json = json.dumps(intent_response, indent=2)
            confirmation_prompt = f"""You are a helpful and friendly personal finance assistant. The user has just submitted the following transaction data:\n{extracted_data_json}\n\nGenerate a warm, human-like confirmation message that summarizes the transaction(s) briefly and clearly. Be casual but professional. Use emojis only if it fits. Examples: "Your ₹300 expense on pizza has been noted 🍕" or "Got it! Your ₹500 income from freelance work is now saved." Avoid repeating exact numbers for multiple transactions unless useful. If there's only one transaction, be specific."""
            friendly_message = call_llm(confirmation_prompt)
            
            
            
            
            response_to_user = {
                "status": True,
                "message": "Transaction(s) successfully stored.",
                "result": {
                    "intent": "Transaction",
                    "answer": friendly_message
                }
            }
        elif result.get("intent") in ["Information", "Report"]:
            response_to_user = {
                "status": True,
                "message": "Success",
                "result": {
                    "intent": result.get("intent"),
                    "answer": result.get("answer")
                }
            }
        elif "intent_response" in result:
            if "clarification_needed" in intent_response:
                response_to_user = {
                    "status": True,
                    "message": "Clarification needed",
                    "result": {
                        "intent": "Clarification",
                        "answer": intent_response["clarification_needed"]
                    }
                }
            else:
                response_to_user = {
                    "status": True,
                    "message": "Success",
                    "result": {
                        "intent": intent_response.get("intent", "Unknown"),
                        "answer": intent_response.get("answer", "No answer provided.")
                    }
                }
        else:
            # Fallback
            response_to_user = {
                "status": True,
                "message": "Success",
                "result": result
            }


        # Update conversation history
        
        if response_to_user.get("result", {}).get("answer"):
            history.append({"role": "assistant", "content": response_to_user["result"]["answer"]})

        # Trim history to the last MAX_HISTORY_TURNS
        if len(history) > MAX_HISTORY_TURNS * 2:
            history = history[-(MAX_HISTORY_TURNS * 2):]

        conversation_history[user_id] = history
        # ---------- HIGHLIGHT END: HISTORY MANAGEMENT IN ENDPOINT ----------

        return response_to_user

    except Exception as e:
        return {
            "status": False,
            "message": f"Unhandled exception: {e}",
            "result": None
        }
    

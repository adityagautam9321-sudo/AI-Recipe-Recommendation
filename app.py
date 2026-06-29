import os
import json
import time
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai.errors import APIError  # Used to catch the 503 error safely
from pydantic import BaseModel, Field
from typing import List

load_dotenv()

client = genai.Client()

app = Flask(__name__)

# Define the structured output format
class IngredientItem(BaseModel):
    name: str = Field(description="Name of the ingredient")
    amount: str = Field(description="Quantity with unit, e.g., 200g, 1 tsp")

class RecipeResponse(BaseModel):
    title: str = Field(description="Recipe name")
    servings: int = Field(description="Number of servings")
    ingredients: List[IngredientItem]
    steps: List[str] = Field(description="Step-by-step cooking instructions")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/recipe", methods=["POST"])
def recipe():
    data = request.get_json()
    ingredients = data.get("ingredients", "").strip()
    servings = data.get("servings", 2)

    if not ingredients:
        return jsonify({"error": "Please enter some ingredients or a dish name."}), 400

    prompt = f"""You are a cooking assistant. The user has these ingredients or wants this dish: "{ingredients}".
They want a recipe for {servings} servings. Keep amounts realistic and scaled correctly for {servings} servings."""

    # Define our tier of models to try in order
    models_to_try = ['gemini-2.5-flash', 'gemini-2.5-flash-lite']
    max_retries = 3
    
    for model_name in models_to_try:
        delay = 2  # Reset delay for each model tier
        
        for attempt in range(max_retries):
            try:
                print(f"Attempting generation with {model_name} (Try {attempt + 1}/{max_retries})...")
                
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config={
                        'response_mime_type': 'application/json',
                        'response_schema': RecipeResponse,
                    }
                )
                
                # If successful, parse and return immediately
                recipe_data = json.loads(response.text)
                return jsonify(recipe_data)
                
            except APIError as e:
                # If it's a 503 (Server Busy) error, retry with backoff up to max_retries
                if e.code == 503 and attempt < max_retries - 1:
                    print(f"{model_name} Busy (503). Retrying in {delay} seconds...")
                    time.sleep(delay)
                    delay *= 2  # Exponential backoff
                    continue
                else:
                    # Out of retries for this specific model, break loop to fall back to the next model
                    print(f"{model_name} failed permanently or exhausted retries. Error: {e.message}")
                    break
                    
            except Exception as e:
                # If it's a structural or code logic error, fall back or fail
                print(f"Unexpected error with {model_name}: {str(e)}")
                break

    # If the code reaches this point, both models failed all 3 attempts
    return jsonify({
        "error": "All AI generation tiers are currently busy. Please wait a few seconds and try again."
    }), 503


if __name__ == "__main__":
    app.run(debug=True)
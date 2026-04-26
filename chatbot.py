#!/usr/bin/env python3
"""
Simple CLI Chatbot with Vertex AI Gemini
Conversation history saved to local JSON file
"""

import json
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from google import genai

# Configuration
HISTORY_FILE = "conversation_history.json"
MODEL = "gemini-3-flash-preview"


def load_history():
    """Load conversation history from JSON file"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load history file: {e}")
            return []
    return []


def save_history(history):
    """Save conversation history to JSON file"""
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except IOError as e:
        print(f"Error: Could not save history file: {e}")


def format_for_model(history):
    """Format conversation history for the Gemini model"""
    formatted = []
    for msg in history:
        role = msg['role']
        content = msg['content']
        formatted.append({
            'role': role,
            'parts': [{'text': content}]
        })
    return formatted


def main():
    """Main chatbot loop"""
    # Load environment variables from .env file
    load_dotenv()

    print("=" * 60)
    print("Vertex AI Gemini Chatbot")
    print("=" * 60)
    print(f"Model: {MODEL}")
    print(f"History file: {HISTORY_FILE}")
    print("Type 'quit', 'exit', or 'bye' to end the conversation")
    print("Type 'clear' to clear conversation history")
    print("=" * 60)
    print()

    # Initialize Vertex AI client
    try:
        client = genai.Client()
    except Exception as e:
        print(f"Error initializing client: {e}")
        print("\nMake sure you have set these environment variables in .env file:")
        print("  GOOGLE_CLOUD_PROJECT=your-project-id")
        print("  GOOGLE_CLOUD_LOCATION=global")
        print("  GOOGLE_GENAI_USE_VERTEXAI=true")
        print("\nOr copy .env.example to .env and fill in your values.")
        sys.exit(1)

    # Load conversation history
    history = load_history()

    # Print conversation summary if history exists
    if history:
        print(f"Loaded {len(history)} messages from previous conversation")
        print()

    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()

            # Handle commands
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\nGoodbye!")
                break
            elif user_input.lower() == 'clear':
                history = []
                save_history(history)
                print("Conversation history cleared.")
                continue
            elif not user_input:
                continue

            # Add user message to history
            history.append({
                'role': 'user',
                'content': user_input,
                'timestamp': datetime.now().isoformat()
            })

            # Format history for model
            formatted_history = format_for_model(history)

            # Generate response
            print("AI: ", end='', flush=True)
            response = client.models.generate_content(
                model=MODEL,
                contents=formatted_history
            )
            print(response.text)

            # Add AI response to history
            history.append({
                'role': 'model',
                'content': response.text,
                'timestamp': datetime.now().isoformat()
            })

            # Save history to file
            save_history(history)

            print()

        except KeyboardInterrupt:
            print("\n\nInterrupted. Saving conversation history...")
            save_history(history)
            print("Goodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")
            print("Your message was not processed. Please try again.")
            # Remove the last user message since it failed
            if history and history[-1]['role'] == 'user':
                history.pop()


if __name__ == "__main__":
    main()


import os
import time
import random
import webbrowser
import speech_recognition as sr
from gtts import gTTS
import openai  # Import the full module for exceptions
from openai import OpenAI  # For the client
import pygame  # For better audio playback; pip install pygame (replaces playsound3)

# Initialize OpenAI client (hardcoded for convenience—replace with your key if needed, but use env vars for security)
client = OpenAI(
    api_key="_________________")

# Initialize pygame mixer for audio playback
pygame.mixer.init()


def speak(text):
    """Convert text to speech and play it using pygame for better compatibility"""
    try:
        tts = gTTS(text=text, lang='en')
        filename = "voice.mp3"
        tts.save(filename)
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)  # Wait for playback to finish
        pygame.mixer.music.unload()
        os.remove(filename)  # Clean up after speaking
    except Exception as e:
        print(f"Error in speak: {e}")


def get_audio():
    """Listen for microphone input and return recognized text"""
    r = sr.Recognizer()
    said = ""
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)  # Adjust for noise
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)  # Add timeouts for better UX
            said = r.recognize_google(audio).lower()
            print(f"You said: {said}")
        except sr.WaitTimeoutError:
            # Handle timeout silently - return empty for retry
            pass
        except sr.UnknownValueError:
            # Handle unknown speech silently - return empty for retry
            pass
        except sr.RequestError as e:
            print(f"Recognition error: {e}")
            # Return empty for retry
        except Exception as e:
            print(f"Unexpected error: {e}")
            # Return empty for retry

    return said


def tell_joke():
    """Return a random joke"""
    jokes = [
        "Why don’t scientists trust atoms? Because they make up everything!",
        "I told my computer I needed a break, and it said no problem — it needed one too!",
        "Why was the math book sad? Because it had too many problems."
    ]
    return random.choice(jokes)


def ask_ai(question):
    """Send user question to AI model and return response, with error handling"""
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant called JIM."},
                {"role": "user", "content": question}
            ],
            max_tokens=150,  # Limit response length to save tokens/quota
            temperature=0.7
        )
        return response.choices[0].message.content.strip()
    except openai.RateLimitError:
        return "Sorry, I'm at my usage limit right now. Please try again later or check your OpenAI quota."
    except openai.APIError as e:
        print(f"OpenAI API error: {e}")
        return "Sorry, there was an issue connecting to the AI service. Let me know if you'd like to try something else."
    except Exception as e:
        print(f"Unexpected error in ask_ai: {e}")
        return "Sorry, I encountered an unexpected error. How else can I help?"


def main():
    speak("hello tonny , how can i help you today?")  # Fixed name consistency

    while True:
        # Inner loop to retry until valid input is recognized
        text = ""
        while not text:  # Keep trying until we get non-empty text
            text = get_audio()
            if not text:
                speak("Please, I did not hear anything. Please say again.")
                # Loop back to listen without processing

        # Now process the valid text
        if "hello" in text:
            speak("Hello, how are you?")

        elif "your name" in text:
            speak("My name is JIM, at your service.")

        elif "time" in text:
            now = time.strftime("%I:%M %p")  # 12-hour format for natural speech
            speak(f"The time is {now}")

        elif "date" in text:
            today = time.strftime("%A, %B %d, %Y")  # More natural format
            speak(f"Today's date is {today}")

        elif "joke" in text:
            joke = tell_joke()
            speak(joke)

        elif "open notepad" in text:
            speak("Opening Notepad")
            os.system("notepad.exe")

        elif "open calculator" in text:
            speak("Opening Calculator")
            os.system("calc.exe")

        elif "open browser" in text:
            speak("Opening your default browser")
            webbrowser.open("https://www.google.com")

        elif any(word in text for word in ["stop", "goodbye", "exit", "bye"]):
            speak("Goodbye, have a nice day!")
            break

        else:
            # Send unknown commands to AI
            ai_response = ask_ai(text)
            print("JIM:", ai_response)
            speak(ai_response)


if __name__ == "__main__":
    main()

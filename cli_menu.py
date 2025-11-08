import whisper
import os
import sys
from pathlib import Path

# Constants
TEMP_DIR = "temp_audio"
AUDIO_EXTENSIONS = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.webm', '.mp4'}
RECORDING_DURATION = 5
SAMPLE_RATE = 16000

# Load Whisper model
model = whisper.load_model("tiny")
Path(TEMP_DIR).mkdir(exist_ok=True)


def transcribe_with_whisper(file_path):
    """Transcribe audio file using Whisper model"""
    result = model.transcribe(file_path, fp16=False)
    return result["text"].strip()


def print_message(message, header=False):
    """Print formatted message"""
    if header:
        print(f"\n{'=' * 60}")
        print(message)
        print('=' * 60)
    else:
        print(f"\n{message}")


def transcribe_audio_file(file_path):
    """Module 1: Transcribe a single audio file"""
    try:
        if not os.path.exists(file_path):
            return f"Error: File '{file_path}' not found."
        
        print_message(f"Processing audio file: {file_path}")
        print("Transcribing... Please wait.")
        
        transcription = transcribe_with_whisper(file_path)
        return f"\nTranscription:\n{transcription}\n" if transcription else "No speech detected."
            
    except Exception as e:
        return f"Error during transcription: {str(e)}"


def record_audio(duration=RECORDING_DURATION):
    """Record audio from microphone and save to temporary file"""
    import sounddevice as sd
    import soundfile as sf
    import numpy as np
    
    print_message(f"Recording from microphone for {duration} seconds...")
    print("Speak now!")
    
    audio_data = sd.rec(int(duration * SAMPLE_RATE), 
                       samplerate=SAMPLE_RATE, 
                       channels=1, 
                       dtype=np.float32)
    sd.wait()
    print("Recording complete!")
    
    temp_file = os.path.join(TEMP_DIR, "recorded_audio.wav")
    sf.write(temp_file, audio_data, SAMPLE_RATE)
    return temp_file


def record_and_transcribe():
    """Module 2: Record audio from microphone and transcribe"""
    try:
        temp_file = record_audio()
        
        print("Transcribing...")
        transcription = transcribe_with_whisper(temp_file)
        
        os.remove(temp_file)
        
        print_message(f"Transcription:\n{transcription}" if transcription else "No speech detected.")
            
    except ImportError:
        print_message("Error: Required packages not installed.\nPlease install: pip install sounddevice soundfile")
    except Exception as e:
        print_message(f"Error during recording: {str(e)}")


def find_audio_files(directory_path):
    """Find all audio files in directory"""
    audio_files = []
    for ext in AUDIO_EXTENSIONS:
        audio_files.extend(Path(directory_path).glob(f"*{ext}"))
    return audio_files


def save_batch_results(results, directory_path):
    """Save batch transcription results to file"""
    output_file = os.path.join(directory_path, "transcriptions.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("BATCH TRANSCRIPTION RESULTS\n")
        f.write("=" * 60 + "\n\n")
        for filename, transcription in results:
            f.write(f"File: {filename}\n")
            f.write(f"Transcription: {transcription}\n")
            f.write("-" * 60 + "\n\n")
    print_message(f"Results saved to: {output_file}")


def batch_transcribe_directory(directory_path):
    """Module 3: Batch transcribe all audio files in a directory"""
    try:
        if not os.path.exists(directory_path):
            print_message(f"Error: Directory '{directory_path}' not found.")
            return
        
        audio_files = find_audio_files(directory_path)
        
        if not audio_files:
            print_message(f"No audio files found in '{directory_path}'")
            return
        
        print_message(f"Found {len(audio_files)} audio file(s)")
        print("=" * 60)
        
        results = []
        for i, audio_file in enumerate(audio_files, 1):
            print(f"\n[{i}/{len(audio_files)}] Processing: {audio_file.name}")
            print("Transcribing...")
            
            try:
                transcription = transcribe_with_whisper(str(audio_file))
                
                if transcription:
                    print(f"Transcription:\n{transcription}")
                    results.append((audio_file.name, transcription))
                else:
                    print("No speech detected.")
                    
            except Exception as e:
                print(f"Error: {str(e)}")
        
        if results:
            save_batch_results(results, directory_path)
            
    except Exception as e:
        print_message(f"Error during batch processing: {str(e)}")


def display_menu():
    """Display the main menu options"""
    print_message("ACCESSIBILITY & ASSISTIVE TECHNOLOGIES CLI", header=True)
    print("\nMenu Options:")
    menu_items = [
        "1. Transcribe Audio File",
        "2. Record from Microphone and Transcribe",
        "3. Batch Transcribe Directory",
        "4. View Information",
        "5. Exit"
    ]
    for item in menu_items:
        print(f"  {item}")
    print("\n" + "=" * 60)


def show_information():
    """Module 4: Display program information"""
    print_message("PROGRAM INFORMATION", header=True)
    info = [
        "\nAbout:",
        "This program provides voice-to-text conversion capabilities",
        "for accessibility and assistive learning.",
        "\nFeatures:",
        "Transcribe individual audio files",
        "Record and transcribe from microphone",
        "Batch process multiple audio files",
        f"Supports: {', '.join(sorted(AUDIO_EXTENSIONS))}",
        "\nTechnology:",
        "OpenAI Whisper (Tiny Model)",
        "Fast and accurate speech recognition"
    ]
    for line in info:
        print(line)


def get_user_input(prompt):
    """Get user input with prompt"""
    return input(f"\n{prompt}: ").strip()


def pause():
    """Pause and wait for user to continue"""
    input("\nPress Enter to continue...")


def handle_choice_1():
    """Handle transcribe audio file option"""
    file_path = get_user_input("Enter the path to the audio file")
    result = transcribe_audio_file(file_path)
    print(result)


def handle_choice_3():
    """Handle batch transcribe directory option"""
    directory_path = get_user_input("Enter the directory path")
    batch_transcribe_directory(directory_path)


def exit_program():
    """Exit the program gracefully"""
    print_message("Thank you for using Accessibility CLI!\nGoodbye!")
    sys.exit(0)


def main():
    """Main program loop"""
    print_message("Initializing Accessibility CLI...")
    
    menu_actions = {
        '1': handle_choice_1,
        '2': record_and_transcribe,
        '3': handle_choice_3,
        '4': show_information,
        '5': exit_program
    }
    
    while True:
        display_menu()
        
        try:
            choice = get_user_input("Enter your choice (1-5)")
            
            if choice in menu_actions:
                menu_actions[choice]()
            else:
                print_message("Invalid choice! Please enter a number between 1 and 5.")
            
            pause()
                
        except KeyboardInterrupt:
            print_message("\n\nOperation cancelled by user.\nGoodbye!")
            sys.exit(0)
        except Exception as e:
            print_message(f"An unexpected error occurred: {str(e)}")
            pause()


if __name__ == "__main__":
    main()

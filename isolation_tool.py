import os
import sys
import subprocess
import torch
import tkinter as tk
from tkinter import filedialog
import shutil

def install_dependencies():
    """Check and install missing dependencies if necessary."""
    try:
        import demucs
    except ImportError:
        print("Installing Demucs and dependencies...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "demucs", "torch", "torchaudio", "soundfile"])

def select_files():
    """Open a file dialog to select multiple audio files."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    root.attributes('-topmost', True)  # Force dialog to the front
    
    file_paths = filedialog.askopenfilenames(
        title="Select Songs to Separate (Multi-select allowed)",
        filetypes=[("Audio Files", "*.mp3 *.wav *.flac *.m4a *.ogg"), ("All Files", "*.*")]
    )
    root.destroy()
    return file_paths

def get_quality_mode():
    print("\nSelect Quality Mode:")
    print("1. Fast      (Good quality, 1 pass)      [Fastest]")
    print("2. Balanced  (Better quality, 2 passes)  [Recommended]")
    print("3. Ultra     (Best quality, 10 passes)   [Very Slow]")
    
    while True:
        choice = input("\nEnter choice (1/2/3): ").strip()
        if choice == "1":
            return "htdemucs", "0", "0.1", "Fast"
        elif choice == "2":
            return "htdemucs_ft", "2", "0.25", "Balanced"
        elif choice == "3":
            return "htdemucs_ft", "10", "0.5", "Ultra"
        print("Invalid choice. Please enter 1, 2, or 3.")

def main():
    print("---------------------------------------------------------")
    print("       Vocal Isolator for Rock/Metal (Demucs Powered)    ")
    print("---------------------------------------------------------")

    # Check for GPU
    if torch.cuda.is_available():
        print(f"SUCCESS: NVIDIA GPU detected: {torch.cuda.get_device_name(0)}")
        device = "cuda"
    else:
        print("WARNING: No NVIDIA GPU detected. Processing will be slow on CPU.")
        device = "cpu"

    # Select Quality
    model_name, shifts, overlap, mode_name = get_quality_mode()
    print(f"\nMode selected: {mode_name}")

    # Select files
    print("\nPlease select audio file(s) from the dialog...")
    input_files = select_files()
    
    if not input_files:
        print("No files selected. Exiting.")
        return

    # Output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "Separated_Tracks")
    os.makedirs(output_dir, exist_ok=True)
    
    total_files = len(input_files)
    print(f"\nQueue: {total_files} songs to process.")

    for index, input_file in enumerate(input_files, 1):
        print(f"\n[{index}/{total_files}] Processing: {os.path.basename(input_file)}")
        print("This may take a few minutes...")

        # Construct Demucs command
        cmd = [
            sys.executable, "-m", "demucs",
            "-n", model_name,
            "--two-stems", "vocals",
            "--shifts", shifts,
            "--overlap", overlap,
            "-d", device,
            "-o", output_dir,
            input_file
        ]

        try:
            subprocess.check_call(cmd)
            print(f"Demucs separation done for: {os.path.basename(input_file)}")
            
            # Post-processing: Vocal Cleanup
            print("  > Starting Vocal Cleanup (removing artifacts)...")
            song_name = os.path.splitext(os.path.basename(input_file))[0]
            # Path where demucs puts the files: output_dir/htdemucs_ft/song_name/vocals.wav
            vocals_path = os.path.join(output_dir, "htdemucs_ft", song_name, "vocals.wav")
            
            if os.path.exists(vocals_path):
                # Import here to avoid slow startup if not needed immediately
                import soundfile as sf
                import noisereduce as nr
                
                # Load audio
                data, rate = sf.read(vocals_path)
                
                # Perform noise reduction
                # Tweaked for Vocal Transparency:
                # prop_decrease=0.4: Only remove 40% of the detected noise to avoid "underwater" sound.
                # n_fft=2048: Higher frequency resolution.
                reduced_noise = nr.reduce_noise(y=data.T, sr=rate, prop_decrease=0.4, n_fft=2048, stationary=True)
                
                # Save cleaned file
                clean_path = os.path.join(output_dir, "htdemucs_ft", song_name, "vocals_cleaned.wav")
                sf.write(clean_path, reduced_noise.T, rate)
                print(f"  > Cleaned vocals saved to: vocals_cleaned.wav")
            else:
                print("  > WARNING: Could not find vocals.wav to clean.")
            
        except subprocess.CalledProcessError as e:
            print(f"\nERROR: Separation failed for {input_file}. Error code: {e.returncode}")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")

    print("\n" + "="*50)
    print("ALL DONE! Processing complete.")
    print(f"Your files are located in:\n{output_dir}")
    print("="*50 + "\n")
    
    # Open the output folder
    os.startfile(output_dir)

if __name__ == "__main__":
    main()
    input("Press Enter to exit...")

import sounddevice as sd

try:
    print("Querying audio devices...")
    devices = sd.query_devices()
    print("Audio devices found successfully.")

    if devices:
        print("\nAvailable Devices:")
        print(devices)
    else:
        print("No audio devices found!")

    print("\nTest complete. If you see a list of devices, your microphone library is working.")

except Exception as e:
    print(f"An error occurred: {e}")
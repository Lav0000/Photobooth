# PhotoboothLocalhost

A Python-based localhost photobooth application for Windows 11.

## Setup Requirements

1. Ensure you have Python installed.
2. Install the required dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## Running the Application

To run the application from source, execute:
```powershell
python photobooth/app.py
```

## Building the Executable

To build the standalone Windows executable, use the provided build script:
```powershell
.\build.ps1
```

The compiled application will be located in the `dist/` directory.

## Features

- Vietnamese Language UI
- 4, 6, and 8 slot frames
- 5 unique photo filters
- Automatic CyberSharing upload
- QR Code generation for easy download

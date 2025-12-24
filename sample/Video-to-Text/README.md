# Convert demo videos to user manual text
## Environment Variables

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key for accessing GPT models |

## Dependencies

- `autogen` - Base framework for agent-based automation
- `autogen-ext[video-surfer]` - Extension for video processing capabilities

## Setup Instructions

1. Create a Python virtual environment:
```bash
python -m venv .venv
```

2. Activate the virtual environment:
   - On Windows:
   ```bash
   .venv\Scripts\activate
   ```
   - On macOS/Linux:
   ```bash
   source .venv/bin/activate
   ```

3. Install required packages:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
   - Copy `sample.env` to `.env`
   - Add your OpenAI API key to the `.env` file

## Running the Script

1. Place your video file (named `video.mp4`) in the project directory

2. Run the script:
```bash
python video_to_text.py
```

The script will:
- Analyze the video content
- Generate a user manual based on the video content
- Display the output in the console

## Notes

- Video files (*.mp4) are excluded from version control
- Keep your `.env` file secure and never commit it to version control
- The application currently supports MP4 video format



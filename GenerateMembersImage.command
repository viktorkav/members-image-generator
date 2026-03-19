#!/bin/bash
# Double-click to generate members image

# Ensure we are in the script directory
cd "$(dirname "$0")"

echo "---------------------------------------------------"
echo "  MEMBERS IMAGE GENERATOR"
echo "---------------------------------------------------"

# Run the python script
# Run the python script using the local virtual environment
# This ensures pandas and pilmoji are available without system conflicts
./.venv/bin/python3 generate_image.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Success! Image saved to members_final.jpg"
    echo "Opening image..."
    open members_final.jpg
else
    echo ""
    echo "❌ Error generating image."
    echo "Check the error message above."
fi

echo ""
read -p "Press [Enter] to close this window..."

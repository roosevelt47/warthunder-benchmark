"""
Test if a screenshot template can be found on screen
Usage: python test_screenshot.py <template_name>
Example: python test_screenshot.py battles_button.png
"""

import pyautogui
import sys
import os
import time

TEMPLATES_FOLDER = "templates"
CONFIDENCE = 0.8
ANIMATION_DURATION = 0.5  # seconds for smooth mouse animation


def test_template(template_name):
    """Test if we can find a template on the current screen"""
    template_path = os.path.join(TEMPLATES_FOLDER, template_name)

    if not os.path.exists(template_path):
        print(f"❌ Template not found: {template_path}")
        print(f"\n📁 Available templates in {TEMPLATES_FOLDER}:")
        if os.path.exists(TEMPLATES_FOLDER):
            for file in os.listdir(TEMPLATES_FOLDER):
                if file.endswith('.png'):
                    print(f"   - {file}")
        return

    print(f"🔍 Searching for: {template_name}")
    print(f"📍 Confidence: {CONFIDENCE}")
    print(f"⏳ Scanning screen...")
    # Give user time to prepare screen
    try:
        location = pyautogui.locateCenterOnScreen(
            template_path,
            confidence=CONFIDENCE
        )

        if location:
            print(f"\n✅ FOUND at position: {location}")
            print(f"   X: {location.x}, Y: {location.y}")

            # Animate mouse to location
            print(f"\n👁️  Moving mouse to location (watch the animation)...")
            current_pos = pyautogui.position()

            # Smooth animation to the target
            pyautogui.moveTo(location.x, location.y,
                             duration=ANIMATION_DURATION)
            import time
            time.sleep(2)  # Hold position for 2 seconds

            # Animate back to original position
            pyautogui.moveTo(current_pos.x, current_pos.y,
                             duration=ANIMATION_DURATION)

            return True
        else:
            print(f"\n❌ NOT FOUND")
            print("\n💡 Tips:")
            print("   - Make sure the UI element is visible on screen")
            print("   - Try lowering confidence (currently 0.8)")
            print("   - Recapture the screenshot if game was updated")
            print("   - Make screenshot smaller (just the button/text)")
            return False

    except pyautogui.ImageNotFoundException:
        print(f"\n❌ NOT FOUND (ImageNotFoundException)")
        print("\n💡 Tips:")
        print("   - Make sure the UI element is visible on screen")
        print("   - Try lowering confidence (currently 0.8)")
        return False
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        return False


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🔬 TEMPLATE TESTER")
    print("="*60 + "\n")
    time.sleep(3)
    if len(sys.argv) < 2:
        print("Usage: python test_screenshot.py <template_name>")
        print("\nExample:")
        print("  python test_screenshot.py battles_button.png")
        print("\n📁 Available templates:")
        if os.path.exists(TEMPLATES_FOLDER):
            for file in os.listdir(TEMPLATES_FOLDER):
                if file.endswith('.png'):
                    print(f"   - {file}")
        else:
            print(f"   (No templates folder found)")
        sys.exit(1)

    template_name = sys.argv[1]
    test_template(template_name)

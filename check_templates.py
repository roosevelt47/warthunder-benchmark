"""
Check which templates exist and which are missing
"""

import os

TEMPLATES_FOLDER = "templates"

REQUIRED_TEMPLATES = {
    'battles_button.png': 'The "Battles" button on home screen',
    'benchmarks_menu.png': '"Benchmarks" option in dropdown',
    'tank_benchmark.png': 'Tank benchmark selection',
    'start_button.png': '"Start" button',
}

OPTIONAL_TEMPLATES = {
    'results_screen.png': 'Results screen (helps detect completion)',
    'results_region.png': 'FPS results area (better OCR)',
    'Okay_end_results.png': 'OK button to close results (enables consecutive runs)',
    'air_benchmark.png': 'Air benchmark (if you want to test it)',
    'naval_benchmark.png': 'Naval benchmark (if you want to test it)',
}


def check_templates():
    """Check which templates exist"""

    print("\n" + "="*60)
    print("📋 TEMPLATE CHECKLIST")
    print("="*60 + "\n")

    # Create folder if doesn't exist
    if not os.path.exists(TEMPLATES_FOLDER):
        os.makedirs(TEMPLATES_FOLDER)
        print(f"✅ Created {TEMPLATES_FOLDER}/ folder\n")

    # Check required
    print("🔴 REQUIRED Templates:")
    missing_required = []
    for template, description in REQUIRED_TEMPLATES.items():
        path = os.path.join(TEMPLATES_FOLDER, template)
        if os.path.exists(path):
            print(f"  ✅ {template:<25} - {description}")
        else:
            print(f"  ❌ {template:<25} - {description}")
            missing_required.append(template)

    # Check optional
    print("\n🟡 OPTIONAL Templates:")
    for template, description in OPTIONAL_TEMPLATES.items():
        path = os.path.join(TEMPLATES_FOLDER, template)
        if os.path.exists(path):
            print(f"  ✅ {template:<25} - {description}")
        else:
            print(f"  ⚪ {template:<25} - {description}")

    # List extra files
    print("\n📂 Other files in templates/:")
    all_files = [f for f in os.listdir(TEMPLATES_FOLDER) if os.path.isfile(
        os.path.join(TEMPLATES_FOLDER, f))]
    known = list(REQUIRED_TEMPLATES.keys()) + list(OPTIONAL_TEMPLATES.keys())
    extra = [f for f in all_files if f not in known]

    if extra:
        for f in extra:
            print(f"  📄 {f}")
    else:
        print("  (none)")

    # Summary
    print("\n" + "="*60)
    if missing_required:
        print(f"⚠️  Missing {len(missing_required)} required template(s):")
        for t in missing_required:
            print(f"   - {t}")
        print("\n❌ Cannot run automation until all required templates exist")
    else:
        print("✅ All required templates found!")
        print("🚀 Ready to run: python run_benchmark_simple.py")
    print("="*60 + "\n")


if __name__ == "__main__":
    check_templates()
